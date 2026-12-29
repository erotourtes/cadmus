"""Cadmus's square bowls, long ascenders and rounded stroke ends."""
from copy import deepcopy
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


def numerals(begin, stem, bar, level):
    """Draw lining figures with flat shoulders and softly cut terminals."""
    forms = {}
    x = 78 - 4 * level
    z = 600 - x
    l, r = x + stem, z - stem
    high, low = 740, -3
    corner = 16 + 2 * level

    def end(p, edge, center, direction):
        """Finish a horizontal stroke, travelling left (-1) or right (+1)."""
        start = edge - direction * corner
        h = direction * bar / 2
        p.lineTo((start, center + h))
        p.qCurveTo((edge, center + h), (edge, center + h - direction * corner))
        p.lineTo((edge, center - h + direction * corner))
        p.qCurveTo((edge, center - h), (start, center - h))

    # Two. A straight descending diagonal runs into the baseline in a curve.
    # Keep both edges parallel and the quadratic joins tangent to the diagonal.
    def diagonal(px, upper=False):
        y = 370 + (px - (z - 84)) * 5/7
        return px, y + (bar * 1.2 if upper else 0)

    path, p = begin()
    p.moveTo((x, 568))
    p.qCurveTo((x, high), (x + 174, high))
    p.lineTo((z - 174, high))
    p.qCurveTo((z, high), (z, 568))
    p.lineTo((z, 514))
    p.qCurveTo((z, 430), (z - 84, 370))
    p.lineTo(diagonal(l + 62))
    p.qCurveTo(diagonal(l + 5), (l, bar))
    end(p, z - 12, bar/2, 1)
    p.lineTo((x + 34, 0))
    p.qCurveTo((x, 0), (x, 36))
    p.qCurveTo(diagonal(x, True), diagonal(x + 88, True))
    p.lineTo(diagonal(r - 52, True))
    p.qCurveTo(diagonal(r, True), (r, 521))
    p.lineTo((r, 568))
    p.qCurveTo((r, high - bar), (z - 174, high - bar))
    p.lineTo((x + 174, high - bar))
    p.qCurveTo((l, high - bar), (l, 568))
    p.qCurveTo((l, 568 - corner), (l - corner, 568 - corner))
    p.lineTo((x + corner, 568 - corner))
    p.qCurveTo((x, 568 - corner), (x, 568))
    p.closePath()
    forms['two'] = path.glyph()

    # Three. The shorter middle bar leaves the two openings generous.
    path, p = begin()
    mid = 388
    p.moveTo((z - 174, high))
    p.qCurveTo((z, high), (z, 568))
    p.lineTo((z, 529))
    p.qCurveTo((z, 431), (z - 61, mid))
    p.qCurveTo((z, mid - 42), (z, 244))
    p.lineTo((z, 169))
    p.qCurveTo((z, low), (z - 174, low))
    end(p, x + 12, low + bar/2, -1)
    p.lineTo((z - 174, low + bar))
    p.qCurveTo((r, low + bar), (r, 169))
    p.lineTo((r, 244))
    p.qCurveTo((r, mid - bar/2), (z - 174, mid - bar/2))
    end(p, 213, mid, -1)
    p.lineTo((z - 174, mid + bar/2))
    p.qCurveTo((r, mid + bar/2), (r, 529))
    p.lineTo((r, 568))
    p.qCurveTo((r, high - bar), (z - 174, high - bar))
    end(p, x + 12, high - bar/2, -1)
    p.closePath()
    forms['three'] = path.glyph()

    # Five. Keep the upper stem straight and the lower turn open.
    path, p = begin()
    p.moveTo((x + 54, 735))
    end(p, z - 17, 735 - bar/2, 1)
    p.lineTo((l + 16, 735 - bar))
    p.lineTo((l + 16, 420))
    p.qCurveTo((l + 53, 444), (x + 190, 444))
    p.lineTo((z - 174, 444))
    p.qCurveTo((z, 444), (z, 272))
    p.lineTo((z, 169))
    p.qCurveTo((z, low), (z - 174, low))
    end(p, x + 6, low + bar/2, -1)
    p.lineTo((z - 174, low + bar))
    p.qCurveTo((r, low + bar), (r, 169))
    p.lineTo((r, 272))
    p.qCurveTo((r, 444 - bar), (z - 174, 444 - bar))
    p.lineTo((x + 190, 444 - bar))
    p.qCurveTo((l + 52, 444 - bar), (l + 14, 412 - bar))
    p.qCurveTo((l + 2, 402 - bar), (l - 12, 402 - bar))
    p.lineTo((x + 36, 402 - bar))
    p.qCurveTo((x + 16, 402 - bar), (x + 16, 422 - bar))
    p.lineTo((x + 16, 697))
    p.qCurveTo((x + 16, 735), (x + 54, 735))
    p.closePath()
    forms['five'] = path.glyph()

    # Six and nine share a bowl and a flat-ended return. Rotate before slanting.
    for name in ('six', 'nine'):
        path, p = begin()
        if name == 'nine':
            p = TransformPen(p, (-1, 0, 0, -1, 600, high + low))
        p.moveTo((x + 174, low))
        p.qCurveTo((x, low), (x, 169))
        p.lineTo((x, 536))
        p.qCurveTo((x, high), (x + 198, high))
        end(p, z - 42, high - bar/2, 1)
        p.lineTo((x + 198, high - bar))
        p.qCurveTo((l, high - bar), (l, 536))
        p.lineTo((l, 412))
        p.qCurveTo((l + 30, 442), (x + 174, 442))
        p.lineTo((z - 174, 442))
        p.qCurveTo((z, 442), (z, 270))
        p.lineTo((z, 169))
        p.qCurveTo((z, low), (z - 174, low))
        p.closePath()
        box(p, l, low + bar, r, 442 - bar, 175 - stem, True)
        forms[name] = path.glyph()

    # Eight. Give the lower loop a little more width and height.
    path, p = begin()
    a, b = x - 11, z + 11
    left, right = x + 10, z - 10
    mid = 386
    waist = 77 + level * 2
    p.moveTo((a + 167, low))
    p.qCurveTo((a, low), (a, 164))
    p.lineTo((a, 243))
    p.qCurveTo((a, 340), (a + waist, mid))
    p.qCurveTo((left, 428), (left, 515))
    p.lineTo((left, 577))
    p.qCurveTo((left, high), (left + 163, high))
    p.lineTo((right - 163, high))
    p.qCurveTo((right, high), (right, 577))
    p.lineTo((right, 515))
    p.qCurveTo((right, 428), (b - waist, mid))
    p.qCurveTo((b, 340), (b, 243))
    p.lineTo((b, 164))
    p.qCurveTo((b, low), (b - 167, low))
    p.closePath()
    box(p, left + stem, mid + bar/2, right - stem, high - bar, 174 - stem, True)
    box(p, a + stem, low + bar, b - stem, mid - bar/2, 181 - stem, True)
    forms['eight'] = path.glyph()
    return forms


def letterforms(font, weight, italic, slant):
    cmap = font.getBestCmap()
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

    def short_foot(p):
        p.lineTo((z, low + stem/2))
        p.qCurveTo((z, low), (z - stem/2, low))
        p.qCurveTo((r + 12, low), (r + 6, low + 22))
        p.qCurveTo((r - 23, low), (z - 164, low))

    def bowl(letter, x, z):
        l, r = x + stem, z - stem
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
        if letter == 'a':
            # Turn the stem outward so the foot survives at editor sizes.
            end = z + 80 - level * 2
            p.lineTo((z, 119))
            p.qCurveTo((z, low + bar), (end - bar/2, low + bar))
            p.qCurveTo((end, low + bar), (end, low + bar/2))
            p.qCurveTo((end, low), (end - bar/2, low))
            p.qCurveTo((r + 36, low), (r + 12, 57))
            p.qCurveTo((r - 27, low), (r - 101, low))
        elif letter in 'bd':
            short_foot(p)
        else:
            p.lineTo((r, low + 31))
            p.qCurveTo((r - 29, low), (z - 164, low))
        p.closePath()
        box(p, l, low + bar, r, high - bar, 97 - level * 6, True)
        return path.glyph()

    # Shift the bowl slightly left to fit the foot in the same 600-unit cell.
    forms['a'] = bowl('a', x - 13, z - 22)
    for letter in 'bdpqg':
        forms[letter] = bowl(letter, x, z)

    for letter in ('o', 'O', 'zero'):
        path, p = begin()
        top = high if letter == 'o' else 740
        radius = 180 if letter == 'o' else 184
        box(p, x, low, z, top, radius)
        box(p, l, low + bar, r, top - bar, radius - stem + 5, True)
        if letter == 'zero':
            dot = 58 + 3 * level
            box(p, 300-dot, 368-dot, 300+dot, 368+dot, dot/2)
        forms[letter] = path.glyph()

    # Q uses the same bowl as O, with a descending stroke that starts
    # outside the counter. Split the lower-right quadratic at the join.
    path, p = begin()
    radius = 184
    t = .68
    qx = z - radius*t*t
    qy = low + radius*(1-t)**2
    tail = qx + 101
    foot = tail - stem*1.2
    p.moveTo((x + radius, low))
    p.qCurveTo((x, low), (x, low + radius))
    p.lineTo((x, 740 - radius))
    p.qCurveTo((x, 740), (x + radius, 740))
    p.lineTo((z - radius, 740))
    p.qCurveTo((z, 740), (z, 740 - radius))
    p.lineTo((z, low + radius))
    p.qCurveTo((z, low + radius*(1-t)), (qx, qy))
    p.lineTo((tail - 14, -116))
    p.qCurveTo((tail, -138), (tail - 22, -138))
    p.lineTo((foot + 20, -138))
    p.qCurveTo((foot, -138), (foot - 12, -120))
    p.lineTo((foot - 89, low))
    p.closePath()
    box(p, l, low + bar, r, 740 - bar, radius - stem + 5, True)
    forms['Q'] = path.glyph()

    # Build both halves of the S from the same stroke, rotating the second
    # half about the letter's center before applying the italic slant.
    for letter, top in (('S', 740), ('s', high)):
        path, p = begin()
        mid = (top + low) / 2
        outer = x if letter == 'S' else x + 10
        inner = outer + stem
        turn = 173 if letter == 'S' else 141
        pitch = .32 if letter == 'S' else .18
        arm = 87 if letter == 'S' else 75
        rise = bar * hypot(1, pitch) / 2
        end = top - turn + (7 if letter == 'S' else 25)
        for half in range(2):
            pen = TransformPen(p, (-1, 0, 0, -1, 600, 2*mid)) if half else p
            start = (300 - arm, mid + arm*pitch - rise)
            if not half:
                pen.moveTo(start)
            else:
                pen.lineTo(start)
            pen.qCurveTo((outer, mid + (300-outer)*pitch - rise), (outer, top - turn))
            pen.qCurveTo((outer, top), (outer + turn, top))
            pen.lineTo((600 - outer - turn, top))
            pen.qCurveTo((600 - outer, top), (600 - outer, end))
            cap(pen, 600 - outer, 600 - inner, end, -1)
            pen.qCurveTo((600 - inner, top - bar), (600 - outer - turn, top - bar))
            pen.lineTo((outer + turn, top - bar))
            pen.qCurveTo((inner, top - bar), (inner, top - turn))
            pen.qCurveTo((inner, mid + (300-inner)*pitch + rise),
                         (300 - 56, mid + 56*pitch + rise))
        p.closePath()
        forms[letter] = path.glyph()

    for letter in 'cCGeЭэЄє':
        path, p = begin(mirror=letter in 'Ээ')
        top = 740 if letter.isupper() else high
        reach = 180 if letter == 'G' else (184 if letter.isupper() else 137)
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
        if letter in 'ЭэЄє':
            # Mirror the complete bowl and middle bar before slanting.
            axis = (top + low)/2
            end = 381
            p.lineTo((l, axis + bar/2))
            p.lineTo((end - bar/2, axis + bar/2))
            p.qCurveTo((end, axis + bar/2), (end, axis))
            p.qCurveTo((end, axis - bar/2), (end - bar/2, axis - bar/2))
            p.lineTo((l, axis - bar/2))
        p.lineTo((l, 165))
        p.qCurveTo((l, low + bar), (x + 165, low + bar))
        p.lineTo((z - 165, low + bar))
        if letter == 'G':
            # Turn up into the crossbar and finish with the foot of d.
            end, cross = 282, 402
            p.qCurveTo((r, low + bar), (r, 165))
            p.lineTo((r, cross - bar))
            p.lineTo((end + bar/2, cross - bar))
            p.qCurveTo((end, cross - bar), (end, cross - bar/2))
            p.qCurveTo((end, cross), (end + bar/2, cross))
            p.lineTo((z - bar/2, cross))
            p.qCurveTo((z, cross), (z, cross - bar/2))
            short_foot(p)
        else:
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
        forms[cmap[ord(letter)]] = path.glyph()

    def capital_bowl(letter):
        path, p = begin()
        double = letter == 'B'
        left = (88 if double else 105) - 3 * level
        inner = left + stem
        right = 522 + 3 * level
        # A smaller upper bowl and straight left wall distinguish B from 8.
        upper_right = right - 34 if double else right
        mid = 398 if double else 336
        lower, upper = mid - bar/2, mid + bar/2
        turn, height = (180, 168) if double else (186, 191)
        edge = 27 if double else stem/2
        p.moveTo((left, edge))
        p.lineTo((left, 708))
        p.qCurveTo((left, 735), (left + 27, 735))
        p.lineTo((upper_right - turn, 735))
        p.qCurveTo((upper_right, 735), (upper_right, 735 - height))
        if double:
            p.lineTo((upper_right, 562))
            p.qCurveTo((upper_right, mid + 37), (right - 121, mid + 4))
            p.qCurveTo((right, mid - 30), (right, 196))
            p.lineTo((right, height + 8))
            p.qCurveTo((right, 0), (right - turn - 10, 0))
            p.lineTo((left + edge, 0))
            p.qCurveTo((left, 0), (left, edge))
        else:
            p.lineTo((right, lower + height))
            p.qCurveTo((right, lower), (right - turn, lower))
            p.lineTo((inner, lower))
            p.lineTo((inner, edge))
            cap(p, inner, left, edge, -1)
        p.closePath()

        def counter(y, top, far, radius, rise):
            rise = min(rise, (top - y)/2)
            p.moveTo((inner, y))
            p.lineTo((far - radius, y))
            p.qCurveTo((far, y), (far, y + rise))
            p.lineTo((far, top - rise))
            p.qCurveTo((far, top), (far - radius, top))
            p.lineTo((inner, top))
            p.closePath()

        counter(upper, 735 - bar, upper_right - stem, turn - stem + 8, height - bar + 10)
        if double:
            counter(bar, lower, right - stem, turn - stem + 35, height - bar + 22)
        return path.glyph()

    for letter in 'BP':
        forms[letter] = capital_bowl(letter)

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

    # Give m the rounded entry of n and slightly lighter stems for the two arches.
    path, p = begin()
    left = 65 - 4 * level
    right = 600 - left
    width = stem - 2 - 2 * level
    inner_left, inner_right = left + width, right - width
    center_left, center_right = 300 - width/2, 300 + width/2
    shoulder = high - 133
    arch = high - bar + 3 + level
    p.moveTo((left, high - width/2))
    p.qCurveTo((left, high), (left + width/2, high))
    p.qCurveTo((inner_left - 12, high), (inner_left - 6, high - 22))
    p.qCurveTo((inner_left + 20, high), (inner_left + 55, high))
    p.lineTo((center_left - 33, high))
    p.qCurveTo((center_left + 32, high), (316 + 3 * level, high - 45))
    p.qCurveTo((center_right + 12, high), (center_right + 53, high))
    p.lineTo((inner_right - 33, high))
    p.qCurveTo((right, high), (right, shoulder))
    for outer, inner, tip in ((right, inner_right, center_right),
                              (center_right, center_left, inner_left)):
        p.lineTo((outer, width/2))
        cap(p, outer, inner, width/2, -1)
        p.lineTo((inner, shoulder))
        radius = (inner - tip) * .4
        p.qCurveTo((inner, arch), (inner - radius, arch))
        p.lineTo((tip + radius, arch))
        p.qCurveTo((tip, arch), (tip, shoulder))
    p.lineTo((inner_left, width/2))
    cap(p, inner_left, left, width/2, -1)
    p.closePath()
    forms['m'] = path.glyph()

    forms.update(numerals(begin, stem, bar, level))
    # Retain the existing silhouettes, matching the flatter ends of the digits.
    for digit in '147':
        name = cmap[ord(digit)]
        forms[name] = soften(font['glyf'][name], stem/4)

    names = [cmap[ord(c)] for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZfklmstvwxyz#$&+-/=\\^_`|']
    for name in names + ['dotlessi', 'uni0237']:
        if name not in forms:
            forms[name] = soften(font['glyf'][name], stem/2)
    # Keep the original f under accents and inside derived symbols.
    forms['f.short'] = deepcopy(forms['f'])
    for name in ('f', 'k', 'l'):
        # Lift the entire hook of f, keeping its crossbar at the x-height.
        cutoff = 520 if name == 'f' else 600
        coords = forms[name].coordinates
        for i, (px, py) in enumerate(coords):
            if py > cutoff:
                coords[i] = px + (12 if italic else 0), py + asc - 735
    return forms
