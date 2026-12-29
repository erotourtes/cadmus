"""Cadmus's square bowls, long ascenders and rounded stroke ends."""
from math import hypot

from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen


def box(p, x, y, right, top, radius, counter=False):
    """A squared curve with horizontal and vertical tangents."""
    if counter:
        p = ReverseContourPen(p)
    r = min(radius, (right - x) / 2, (top - y) / 2)
    p.moveTo((x + r, y))
    p.qCurveTo((x, y), (x, y + r))
    p.lineTo((x, top - r))
    p.qCurveTo((x, top), (x + r, top))
    p.lineTo((right - r, top))
    p.qCurveTo((right, top), (right, top - r))
    p.lineTo((right, y + r))
    p.qCurveTo((right, y), (right - r, y))
    p.closePath()


def soften(glyph, radius):
    """Round convex corners between lines, retaining existing curved segments."""
    if glyph.numberOfContours < 1:
        return glyph
    path = TTGlyphPen(None)
    first = 0
    for end in glyph.endPtsOfContours:
        points = glyph.coordinates[first:end+1]
        on = [bool(f & 1) for f in glyph.flags[first:end+1]]
        first = end + 1
        if not any(on):
            return glyph
        # Rotate to an explicit point before emitting the quadratic segments.
        start = on.index(True)
        points = points[start:] + points[:start]
        on = on[start:] + on[:start]
        nodes = []
        for i, (x, y) in enumerate(points):
            j = (i + 1) % len(points)
            if on[i-1] and on[i] and on[j]:
                dx, dy = points[i-1][0] - x, points[i-1][1] - y
                ex, ey = points[j][0] - x, points[j][1] - y
                a, b = hypot(dx, dy), hypot(ex, ey)
                if dx * ey - dy * ex > .42 * a * b:
                    r = min(radius, a * .48, b * .48)
                    if r >= 3:
                        nodes.extend([((x + dx*r/a, y + dy*r/a), True),
                                      ((x, y), False),
                                      ((x + ex*r/b, y + ey*r/b), True)])
                        continue
            nodes.append(((x, y), on[i]))
        path.moveTo(nodes[0][0])
        controls = []
        for pt, explicit in nodes[1:]:
            if not explicit:
                controls.append(pt)
            elif controls:
                path.qCurveTo(*controls, pt)
                controls.clear()
            else:
                path.lineTo(pt)
        if controls:
            path.qCurveTo(*controls, nodes[0][0])
        path.closePath()
    return path.glyph()


def letterforms(font, weight, italic, slant):
    level = (weight - 400) // 100
    stem = (76, 88, 98, 108)[level]
    bar = (72, 81, 89, 96)[level]
    x = 91 - level * 4
    z = 600 - x
    l, r = x + stem, z - stem
    high, low = 523, -3
    asc = 805
    forms = {}

    def begin(mirror=False, flip=False):
        path = TTGlyphPen(None)
        p = slant(path, italic)
        if mirror:
            p = ReverseContourPen(TransformPen(p, (-1, 0, 0, 1, 600, 0)))
        if flip:
            p = ReverseContourPen(TransformPen(p, (1, 0, 0, -1, 0, 520)))
        return path, p

    def cap(p, a, b, y, direction):
        # Semicircle joining two vertical stems at their common extremum.
        mid, h = (a + b) / 2, abs(b - a) / 2
        p.qCurveTo((a, y + direction * h), (mid, y + direction * h))
        p.qCurveTo((b, y + direction * h), (b, y))

    def bowl(letter):
        path, p = begin(mirror=letter in 'bp')
        p.moveTo((x + 161, low))
        p.qCurveTo((x, low), (x, 165))
        p.lineTo((x, 355))
        p.qCurveTo((x, high), (x + 161, high))
        if letter == 'a':
            p.lineTo((z - bar/2, high))
            p.qCurveTo((z, high), (z, high - bar/2))
        else:
            p.lineTo((z - 164, high))
            if letter in 'bd':
                p.qCurveTo((r - 29, high), (r, high - 30))
                p.lineTo((r, asc - stem/2))
                cap(p, r, z, asc - stem/2, 1)
            else:
                p.qCurveTo((r - 23, high), (r + 6, high - 24))
                p.qCurveTo((r + 12, high), (z - stem/2, high))
                p.qCurveTo((z, high), (z, high - stem/2))
        if letter == 'g':
            p.lineTo((z, -54))
            p.qCurveTo((z, -215), (z - 159, -215))
            p.lineTo((x + 73, -215))
            p.qCurveTo((x + 36, -215), (x + 36, -215 + bar/2))
            p.qCurveTo((x + 36, -215 + bar), (x + 73, -215 + bar))
            p.lineTo((z - 170, -215 + bar))
            p.qCurveTo((r, -215 + bar), (r, -44))
        elif letter in 'pq':
            p.lineTo((z, -215 + stem/2))
            cap(p, z, r, -215 + stem/2, -1)
        if letter in 'abd':
            p.lineTo((z, low + stem/2))
            p.qCurveTo((z, low), (z - stem/2, low))
            p.qCurveTo((r + 12, low), (r + 6, low + 22))
            p.qCurveTo((r - 23, low), (z - 164, low))
        else:
            p.lineTo((r, low + 31))
            p.qCurveTo((r - 29, low), (z - 164, low))
        p.closePath()
        box(p, l, low + bar, r, high - bar, 97 - level * 6, True)
        return path.glyph()

    for letter in 'abdpqg':
        forms[letter] = bowl(letter)

    for letter in ('o', 'O', 'zero'):
        path, p = begin()
        top = high if letter == 'o' else 740
        radius = 180 if letter == 'o' else 184
        box(p, x, low, z, top, radius)
        box(p, l, low + bar, r, top - bar, radius - stem + 5, True)
        if letter == 'zero':
            dot = 58 + 3 * level
            box(p, 300-dot, 368-dot, 300+dot, 368+dot, dot)
        forms[letter] = path.glyph()

    for letter in 'cCe':
        path, p = begin()
        top = 740 if letter == 'C' else high
        reach = 184 if letter == 'C' else 137
        p.moveTo((x + 160, low))
        p.qCurveTo((x, low), (x, 165))
        p.lineTo((x, top - 168))
        p.qCurveTo((x, top), (x + 160, top))
        p.lineTo((z - 160, top))
        if letter == 'e':
            p.qCurveTo((z, top), (z, top - 162))
            p.lineTo((z, 226 + bar/2))
            p.qCurveTo((z, 226), (z - bar/2, 226))
            p.lineTo((l, 226))
        else:
            p.qCurveTo((z - 5, top), (z, top - reach))
            cap(p, z, r, top - reach, -1)
            p.qCurveTo((r - 4, top - bar), (z - 165, top - bar))
            p.lineTo((x + 165, top - bar))
            p.qCurveTo((l, top - bar), (l, top - 168))
        p.lineTo((l, 165))
        p.qCurveTo((l, low + bar), (x + 165, low + bar))
        p.lineTo((z - 165, low + bar))
        end = 112 if letter == 'e' else reach
        p.qCurveTo((r - 9, low + bar), (r, end))
        cap(p, r, z, end, 1)
        p.qCurveTo((z - 6, low), (z - 160, low))
        p.closePath()
        if letter == 'e':
            p.moveTo((l, 226 + bar - 4))
            p.lineTo((r, 226 + bar - 4))
            p.lineTo((r, 355))
            p.qCurveTo((r, top - bar), (z - 165, top - bar))
            p.lineTo((x + 165, top - bar))
            p.qCurveTo((l, top - bar), (l, 355))
            p.closePath()
        forms[letter] = path.glyph()

    for letter in 'hnur':
        path, p = begin(mirror=letter == 'u', flip=letter == 'u')
        if letter == 'h':
            p.moveTo((x, asc - stem/2))
            cap(p, x, l, asc - stem/2, 1)
            p.lineTo((l, high - 30))
            p.qCurveTo((l + 29, high), (x + 164, high))
        else:
            p.moveTo((x, high - stem/2))
            p.qCurveTo((x, high), (x + stem/2, high))
            p.qCurveTo((l - 12, high), (l - 6, high - 26))
            p.qCurveTo((l + 23, high), (x + 164, high))
        if letter == 'r':
            p.lineTo((z - bar/2, high))
            p.qCurveTo((z, high), (z, high - bar/2))
            p.qCurveTo((z, high - bar), (z - bar/2, high - bar))
        else:
            p.lineTo((z - 164, high))
            p.qCurveTo((z, high), (z, 355))
            p.lineTo((z, stem/2))
            cap(p, z, r, stem/2, -1)
            p.lineTo((r, 355))
            p.qCurveTo((r, high-bar), (z - 164, high-bar))
        p.lineTo((x + 164, high-bar))
        p.qCurveTo((l, high-bar), (l, 355))
        p.lineTo((l, stem/2))
        cap(p, l, x, stem/2, -1)
        p.closePath()
        forms[letter] = path.glyph()

    # Retain the existing silhouettes and soften the exposed stroke ends.
    cmap = font.getBestCmap()
    names = [cmap[ord(c)] for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZfklmstvwxyz123456789!#$%&()*+,-/:;=?\\^_{|}']
    for name in names + ['dotlessi', 'uni0237']:
        if name not in forms:
            forms[name] = soften(font['glyf'][name], stem/2)
    for name in ('k', 'l'):
        # Match the tall stems of b, d and h without moving the arms or foot.
        coords = forms[name].coordinates
        for i, (px, py) in enumerate(coords):
            if py > 600:
                coords[i] = px + (12 if italic else 0), py + asc - 735
    return forms
