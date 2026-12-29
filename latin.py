"""Cadmus Latin extensions and shared accent components."""
from copy import deepcopy
from math import hypot

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

from letterforms import box, soften
from symbols import tilde


def sharp_s(p, level, capital):
    # Keep both ends of the lower bowl clear of the stem, even in Bold.
    stem = (76, 88, 98, 108)[level]
    bar = (72, 81, 89, 96)[level]
    x = 89 - 3 * level
    l = x + stem
    right = 523 + 3 * level
    inside = right - stem
    top = 735 if capital else 805
    mid = 361 if capital else 386
    end = l + 82 - 3 * level
    joint = right - 130 - 1.12 * stem if capital else end
    radius = bar/2 if capital else bar/3
    shoulder = 210 if capital else 228
    p.moveTo((x, stem/2))
    p.lineTo((x, top - 179))
    p.qCurveTo((x, top), (x + 176, top))
    if capital:
        # The capital has a flat roof and a diagonal return.
        p.lineTo((right - 36, top))
        p.qCurveTo((right, top), (right, top - 36))
        p.lineTo((right, top - bar))
        p.lineTo((right - 130, mid + bar/2))
        p.qCurveTo((right, 362), (right, shoulder))
    else:
        p.lineTo((right - 202, top))
        p.qCurveTo((right - 29, top), (right - 29, top - 179))
        p.lineTo((right - 29, 530))
        p.qCurveTo((right - 29, mid + 37), (right - 106, mid + 4))
        p.qCurveTo((right, mid - 32), (right, shoulder))
    p.lineTo((right, 177))
    p.qCurveTo((right, 0), (right - 178, 0))
    p.lineTo((end + bar/2, 0))
    p.qCurveTo((end, 0), (end, bar/2))
    p.qCurveTo((end, bar), (end + bar/2, bar))
    p.lineTo((right - 178, bar))
    p.qCurveTo((inside, bar), (inside, 177))
    p.lineTo((inside, shoulder))
    turn = 175 if capital else 167
    p.qCurveTo((inside, mid - bar/2), (right - turn, mid - bar/2))
    p.lineTo((joint + radius, mid - bar/2))
    p.qCurveTo((joint, mid - bar/2), (joint, mid - bar/2 + radius))
    if capital:
        p.lineTo((joint, mid + bar/2))
        p.lineTo((right - stem, top - bar))
    else:
        # A horizontal return on both sides keeps the middle stroke level.
        p.lineTo((joint, mid + bar/2 - radius))
        p.qCurveTo((joint, mid + bar/2), (joint + radius, mid + bar/2))
        p.lineTo((right - 184, mid + bar/2))
        p.qCurveTo((inside - 29, mid + bar/2), (inside - 29, 530))
        p.lineTo((inside - 29, top - 179))
        p.qCurveTo((inside - 29, top - bar), (right - 202, top - bar))
    p.lineTo((x + 176, top - bar))
    p.qCurveTo((l, top - bar), (l, top - 179))
    p.lineTo((l, stem/2))
    p.qCurveTo((l, 0), (x + stem/2, 0))
    p.qCurveTo((x, 0), (x, stem/2))
    p.closePath()


def latin(font, letters, weight, italic, slant):
    level = (weight - 400) // 100
    glyf = font['glyf']
    cmap = font.getBestCmap()
    forms = {}

    def begin():
        path = TTGlyphPen(None)
        return path, slant(path, italic)

    for char in 'ßẞ':
        path, p = begin()
        sharp_s(p, level, char == 'ẞ')
        forms[cmap[ord(char)]] = path.glyph()

    # Precomposed vowels and zero-width combining marks share these outlines.
    # Preserve the source offsets for capitals and stacked accents.
    path, p = begin()
    dots = glyf['dieresis']
    size = dots.yMax - dots.yMin
    for cx in (185, 415):
        box(p, cx - size/2, dots.yMin, cx + size/2, dots.yMax, size/4)
    forms['dieresis'] = path.glyph()

    for name in ('uni02CA', 'uni02CB', 'hungarumlaut', 'circumflex', 'caron',
                 'uni02C9', 'breve', 'acute', 'cedilla'):
        forms[name] = soften(glyf[name], 22 + 3 * level)

    path, p = begin()
    tilde(TransformPen(p, (.86, 0, 0, .76, 42, 417)), level)
    forms['tilde'] = path.glyph()

    # Make the ring visibly hollow at small sizes.
    path, p = begin()
    half = 94 + 3 * level
    for radius, counter in ((half, False), (half - 56 - 4 * level, True)):
        box(p, 300 - radius, 670 - radius, 300 + radius, 670 + radius,
            radius * .82, counter)
    forms['ring'] = path.glyph()

    # The source placed these accents over 735-unit stems. Shorten only the
    # accented stems to leave the same clearance as on the capitals.
    for char in 'ĺḱǩĥȟḧ':
        name = cmap[ord(char)]
        path = TTGlyphPen(None)
        for part in glyf[name].components:
            base = part.glyphName
            if base in ('l', 'h', 'k'):
                glyph = deepcopy(letters[base])
                for i, (x, y) in enumerate(glyph.coordinates):
                    if y > 600:
                        glyph.coordinates[i] = x - (12 if italic else 0), y - 70
            else:
                glyph = forms[base]
            glyph.draw(TransformPen(path, (1, 0, 0, 1, part.x, part.y)), glyf)
        forms[name] = path.glyph()

    # Add a stroke to the actual Cadmus base, retaining its contours and pitch.
    for char, base, cx, cy, dx, dy in (
        ('ł', 'l', 277, 386, 175, 96), ('Ł', 'L', 205, 368, 165, 92),
        ('ø', 'o', 300, 260, 196, 285), ('Ø', 'O', 300, 368, 195, 392),
    ):
        path, p = begin()
        letters[base].draw(path, glyf)
        length = hypot(dx, dy)
        c, s = dx/length, dy/length
        stroke = TransformPen(p, (c, s, -s, c, cx, cy))
        half = 33 + 4 * level
        box(stroke, -length, -half, length, half, 19 + 2 * level)
        glyph = path.glyph()
        glyph.flags[0] |= 0x40  # OVERLAP_SIMPLE at the crossing.
        forms[cmap[ord(char)]] = glyph

    # The source draws ę as one outline, so it otherwise misses the custom e.
    path = TTGlyphPen(None)
    letters['e'].draw(path, glyf)
    glyf['ogonek'].draw(TransformPen(path, (1, 0, 0, 1, 78, 13)), glyf)
    glyph = path.glyph()
    glyph.flags[0] |= 0x40
    forms[cmap[ord('ę')]] = glyph

    for char in 'ÆæŒœÞþÐðđħ':
        name = cmap[ord(char)]
        forms[name] = soften(glyf[name], 30 + 3 * level)
    return forms
