"""Cadmus punctuation and paired delimiters."""
from math import cos, pi, sin, sqrt

from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

from letterforms import box
from reading import X_HEIGHT


def asterisk(p, level, center):
    """Six tapered arms drawn as one outline to keep the center light."""
    half = 36 + 4 * level
    neck = 28 + 3 * level
    radius = 235 + 3 * level
    corner = 17 + 2 * level
    for i in range(6):
        angle = pi * i / 3
        c, s = cos(angle), sin(angle)
        arm = TransformPen(p, (c, -s, s, c, 300, center))
        notch = (-neck, neck * sqrt(3))
        if i == 0:
            arm.moveTo(notch)
        else:
            arm.lineTo(notch)
        arm.lineTo((-half, radius - corner))
        arm.qCurveTo((-half, radius), (-half + corner, radius))
        arm.lineTo((half - corner, radius))
        arm.qCurveTo((half, radius), (half, radius - corner))
    p.closePath()


def punctuation(weight, italic, slant):
    level = (weight - 400) // 100
    stem = 74 + 10 * level
    bar = 70 + 8 * level
    # Give code punctuation more presence. Quotes and division signs
    # keep their smaller dots to preserve the space between strokes.
    small_dot = 126 + 10 * level
    dot = 142 + 10 * level
    corner = 16 + 2 * level
    forms = {}

    def begin(mirror=False, inverted=False):
        path = TTGlyphPen(None)
        p = slant(path, italic)
        if inverted:
            p = TransformPen(p, (-1, 0, 0, -1, 600, X_HEIGHT))
        if mirror:
            p = ReverseContourPen(TransformPen(p, (-1, 0, 0, 1, 600, 0)))
        return path, p

    def stop(p, y=0, size=dot):
        box(p, 300 - size/2, y, 300 + size/2, y + size, size/4)

    def comma(p, size=dot):
        x, z = 300 - size/2, 300 + size/2
        r = size/4
        p.moveTo((x + r, 0))
        p.qCurveTo((x, 0), (x, r))
        p.lineTo((x, size - r))
        p.qCurveTo((x, size), (x + r, size))
        p.lineTo((z - r, size))
        p.qCurveTo((z, size), (z, size - r))
        p.lineTo((z, 30))
        p.qCurveTo((z, -66), (252, -193))
        p.lineTo((200 - level * 4, -152))
        p.qCurveTo((276, -55), (z - stem, 0))
        p.closePath()

    for name in ('period', 'comma', 'colon', 'semicolon'):
        path, p = begin()
        if name in ('colon', 'semicolon'):
            stop(p, X_HEIGHT - dot)
        if name in ('comma', 'semicolon'):
            comma(p)
        else:
            stop(p)
        forms[name] = path.glyph()

    # Curly quotes inherit the square head of the comma. The double forms
    # already reference these components in the source font.
    for name, transform in (
        ('quotesinglbase', (1, 0, 0, 1, 0, 0)),
        ('uni02BC', (1, 0, 0, 1, 0, 780 - small_dot)),
        ('uni02BB', (-1, 0, 0, -1, 600, 460 + small_dot)),
    ):
        path, p = begin()
        comma(TransformPen(p, transform), small_dot)
        forms[name] = path.glyph()

    # Fit one or two parallel chevrons in the same character cell.
    for right in (False, True):
        suffix = 'right' if right else 'left'
        for prefix, centers in (('guilsingl', (300,)), ('guillemot', (190, 410))):
            path, p = begin(mirror=right)
            for center in centers:
                tip = center - 127
                inset = 85 + 10 * level
                p.moveTo((tip + 10, 359))
                p.lineTo((center + 46, 570))
                p.qCurveTo((center + 56, 583), (center + 72, 583))
                p.lineTo((center + inset + 29, 583))
                p.qCurveTo((center + inset + 55, 583), (center + inset + 40, 562))
                p.lineTo((tip + inset, 340))
                p.lineTo((center + inset + 40, 118))
                p.qCurveTo((center + inset + 55, 97), (center + inset + 29, 97))
                p.lineTo((center + 72, 97))
                p.qCurveTo((center + 56, 97), (center + 46, 110))
                p.lineTo((tip + 10, 321))
                p.qCurveTo((tip - 5, 340), (tip + 10, 359))
                p.closePath()
            forms[prefix + suffix] = path.glyph()

    # Match the upright stroke and the gap above the dot in both marks.
    l, r = 300 - stem/2, 300 + stem/2
    base = 236 + 6 * level
    x = 99 - 4 * level
    z = 600 - x
    a, b = x + stem, z - stem

    def diagonal(px, upper=False):
        y = 393 + (px - (z - 75)) * 2/3
        return px, y + (bar * 1.2 if upper else 0)

    for inverted in (False, True):
        suffix = 'down' if inverted else ''
        path, p = begin(inverted=inverted)
        stop(p)
        box(p, l, base, r, 735, corner)
        forms['exclam' + suffix] = path.glyph()

        path, p = begin(inverted=inverted)
        stop(p)
        p.moveTo((x, 548))
        p.lineTo((x, 598))
        p.qCurveTo((x, 740), (x + 144, 740))
        p.lineTo((z - 144, 740))
        p.qCurveTo((z, 740), (z, 598))
        p.lineTo((z, 528))
        p.qCurveTo((z, 443), (z - 75, 393))
        p.lineTo(diagonal(r + 40))
        p.qCurveTo(diagonal(r), (r, 280))
        p.lineTo((r, base + corner))
        p.qCurveTo((r, base), (r - corner, base))
        p.lineTo((l + corner, base))
        p.qCurveTo((l, base), (l, base + corner))
        p.lineTo((l, 285))
        p.qCurveTo(diagonal(l, True), diagonal(l + 72, True))
        p.lineTo(diagonal(b - 40, True))
        p.qCurveTo(diagonal(b, True), (b, 524))
        p.lineTo((b, 598))
        p.qCurveTo((b, 740 - bar), (z - 144, 740 - bar))
        p.lineTo((x + 144, 740 - bar))
        p.qCurveTo((a, 740 - bar), (a, 598))
        p.lineTo((a, 548))
        p.qCurveTo((a, 548 - corner), (a - corner, 548 - corner))
        p.lineTo((x + corner, 548 - corner))
        p.qCurveTo((x, 548 - corner), (x, 548))
        p.closePath()
        forms['question' + suffix] = path.glyph()

    # The source's comment delimiters and low asterisk are positioned
    # relative to the raised alternate. The default sits on the math axis.
    for name, center in (('asterisk', 340), ('asterisk.VSAB-1', 501)):
        path, p = begin()
        asterisk(p, level, center)
        forms[name] = path.glyph()

    path, p = begin()
    stop(p, 340 - dot/2)
    forms['periodcentered'] = path.glyph()

    path, p = begin()
    size = dot - 20
    for center in (100, 300, 500):
        box(p, center - size/2, 0, center + size/2, size, size/4)
    forms['ellipsis.NWID'] = path.glyph()

    path, p = begin()
    stop(p, 65, small_dot)
    stop(p, 615 - small_dot, small_dot)
    box(p, 88, 340 - bar/2, 512, 340 + bar/2, bar/2)
    forms['divide'] = path.glyph()

    # Double quotes reuse the single quote in the source font.
    path, p = begin()
    box(p, l - 5, 452, r + 5, 772, corner + 5)
    forms['quotesingle'] = path.glyph()

    # The brackets, braces and parentheses all span the same vertical range.
    for right in (False, True):
        suffix = 'right' if right else 'left'
        path, p = begin(right)
        x = 232 - 5 * level
        inside = x + stem
        end = 475 + level * 3
        tip = 98 - level * 3
        p.moveTo((end - corner, -143))
        p.lineTo((x + 142, -143))
        p.qCurveTo((x, -143), (x, 0))
        p.lineTo((x, 192))
        p.qCurveTo((x, 340 - bar/2), (tip + 28, 340 - bar/2))
        p.qCurveTo((tip, 340 - bar/2), (tip, 340))
        p.qCurveTo((tip, 340 + bar/2), (tip + 28, 340 + bar/2))
        p.qCurveTo((x, 340 + bar/2), (x, 488))
        p.lineTo((x, 680))
        p.qCurveTo((x, 823), (x + 142, 823))
        p.lineTo((end - corner, 823))
        p.qCurveTo((end, 823), (end, 823 - corner))
        p.lineTo((end, 823 - bar + corner))
        p.qCurveTo((end, 823 - bar), (end - corner, 823 - bar))
        p.lineTo((x + 142, 823 - bar))
        p.qCurveTo((inside, 823 - bar), (inside, 680))
        p.lineTo((inside, 488))
        p.qCurveTo((inside, 388), (inside - 78, 340))
        p.qCurveTo((inside, 292), (inside, 192))
        p.lineTo((inside, 0))
        p.qCurveTo((inside, -143 + bar), (x + 142, -143 + bar))
        p.lineTo((end - corner, -143 + bar))
        p.qCurveTo((end, -143 + bar), (end, -143 + bar - corner))
        p.lineTo((end, -143 + corner))
        p.qCurveTo((end, -143), (end - corner, -143))
        p.closePath()
        forms['brace' + suffix] = path.glyph()

        path, p = begin(right)
        x = 154 - level * 5
        p.moveTo((451, -143))
        p.qCurveTo((x, -100), (x, 227))
        p.lineTo((x, 453))
        p.qCurveTo((x, 780), (451, 823))
        p.qCurveTo((467, 826), (470, 810))
        p.lineTo((475, 823 - bar + 18))
        p.qCurveTo((477, 823 - bar + 2), (461, 823 - bar))
        p.qCurveTo((x + stem, 711), (x + stem, 453))
        p.lineTo((x + stem, 227))
        p.qCurveTo((x + stem, -31), (461, -143 + bar))
        p.qCurveTo((477, -143 + bar - 2), (475, -143 + bar - 18))
        p.lineTo((470, -130))
        p.qCurveTo((467, -146), (451, -143))
        p.closePath()
        forms['paren' + suffix] = path.glyph()
    return forms
