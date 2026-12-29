"""Cyrillic bowls and terminals for Cadmus's 600-unit cell."""
from fontTools.pens.ttGlyphPen import TTGlyphPen

from letterforms import box, soften


def cyrillic(font, weight, italic, slant):
    level = (weight - 400) // 100
    stem = (76, 88, 98, 108)[level]
    bar = (72, 81, 89, 96)[level]
    narrow = stem - 2 - 2 * level
    thin = bar - 4 - 2 * level
    radius = 30 + 3 * level
    cmap, glyf = font.getBestCmap(), font['glyf']
    forms = {}

    def begin():
        path = TTGlyphPen(None)
        return path, slant(path, italic)

    def put(char, path, corner=None):
        glyph = path.glyph()
        forms[cmap[ord(char)]] = soften(glyph, corner) if corner else glyph

    # Give б a rising flag so it stays distinct from the flat top of 6.
    path, p = begin()
    x = 91 - 4 * level
    z = 600 - x
    l, r = x + stem, z - stem
    p.moveTo((x + 161, -3))
    p.qCurveTo((x, -3), (x, 165))
    p.lineTo((x, 476))
    p.qCurveTo((x, 681), (x + 188, 710))
    p.qCurveTo((395, 728), (z - 47, 793))
    p.qCurveTo((z - 21, 817), (z - 21, 781))
    p.lineTo((z - 21, 796 - bar))
    p.qCurveTo((z - 21, 774 - bar), (z - 37, 760 - bar))
    p.qCurveTo((405, 729 - bar), (x + 204, 710 - bar))
    p.qCurveTo((l, 686 - bar), (l, 484))
    p.lineTo((l, 472))
    p.qCurveTo((l + 33, 508), (x + 170, 508))
    p.lineTo((z - 161, 508))
    p.qCurveTo((z, 508), (z, 346))
    p.lineTo((z, 165))
    p.qCurveTo((z, -3), (z - 161, -3))
    p.closePath()
    box(p, l, bar - 3, r, 508 - bar, 97 - 6 * level, True)
    put('б', path)

    def counter(p, left, bottom, right, top, turn):
        """A bowl with a flat join to a vertical stem."""
        turn = min(turn, (top - bottom)/2)
        p.moveTo((left, bottom))
        p.lineTo((right - turn, bottom))
        p.qCurveTo((right, bottom), (right, bottom + turn))
        p.lineTo((right, top - turn))
        p.qCurveTo((right, top), (right - turn, top))
        p.lineTo((left, top))
        p.closePath()

    # The left leg of Л sweeps outward into a rounded terminal.
    for char, top in (('Л', 735), ('л', 520)):
        path, p = begin()
        a = 125 - 3 * level
        p.moveTo((a, top - radius))
        p.qCurveTo((a, top), (a + radius, top))
        p.lineTo((z - radius, top))
        p.qCurveTo((z, top), (z, top - radius))
        p.lineTo((z, stem/2))
        p.qCurveTo((z, 0), (z - stem/2, 0))
        p.qCurveTo((r, 0), (r, stem/2))
        p.lineTo((r, top - bar))
        p.lineTo((a + stem, top - bar))
        p.lineTo((a + stem, 274))
        p.qCurveTo((a + stem, 0), (42 + bar/2, 0))
        p.qCurveTo((42, 0), (42, bar/2))
        p.qCurveTo((42, bar - 4), (42 + bar/2, bar))
        p.qCurveTo((a, bar + 5), (a, 274))
        p.closePath()
        put(char, path)

    # Д has a sweeping left leg like Л. Keep the two short feet outside
    # the counter, so the baseline stays clear even at text sizes.
    for char, top in (('Д', 735), ('д', 520)):
        path, p = begin()
        if char == 'д' and italic:
            # The cursive д turns back into its bowl from the right.
            p.moveTo((x + 161, -3))
            p.qCurveTo((x, -3), (x, 165))
            p.lineTo((x, 342))
            p.qCurveTo((x, 504), (x + 161, 504))
            p.lineTo((r - 111, 504))
            p.qCurveTo((r - 56, 504), (r - 5, 444 - 5 * level))
            p.qCurveTo((r - 40, 692 - bar), (162, 735 - bar))
            p.qCurveTo((162 - bar/2, 742 - bar), (162 - bar/2, 735 - bar/2))
            p.qCurveTo((162 - bar/2, 735), (162, 735))
            p.qCurveTo((z, 735), (z, 378))
            p.lineTo((z, 165))
            p.qCurveTo((z, -3), (z - 161, -3))
            p.closePath()
            box(p, l, bar - 3, r, 504 - bar, 97 - 6 * level, True)
            put(char, path)
            continue

        a, b = 167 - 4 * level, 483 + 4 * level
        edge = 48 - 3 * level
        foot = -131 + narrow/2
        shoulder = 58 + 3 * level
        sweep = 352 if char == 'Д' else 274
        p.moveTo((edge, foot))
        p.lineTo((edge, bar - radius))
        p.qCurveTo((edge, bar), (edge + radius, bar))
        p.lineTo((edge + 41, bar))
        p.qCurveTo((a, bar + 54), (a, sweep))
        p.lineTo((a, top - shoulder))
        p.qCurveTo((a, top), (a + shoulder, top))
        p.lineTo((b - shoulder, top))
        p.qCurveTo((b, top), (b, top - shoulder))
        p.lineTo((b, bar))
        p.lineTo((600 - edge - radius, bar))
        p.qCurveTo((600 - edge, bar), (600 - edge, bar - radius))
        p.lineTo((600 - edge, foot))
        p.qCurveTo((600 - edge, -131), (600 - edge - narrow/2, -131))
        p.qCurveTo((600 - edge - narrow, -131), (600 - edge - narrow, foot))
        p.lineTo((600 - edge - narrow, 0))
        p.lineTo((edge + narrow, 0))
        p.lineTo((edge + narrow, foot))
        p.qCurveTo((edge + narrow, -131), (edge + narrow/2, -131))
        p.qCurveTo((edge, -131), (edge, foot))
        p.closePath()
        p.moveTo((a + 11 + 5 * level, bar))
        p.lineTo((b - stem, bar))
        p.lineTo((b - stem, top - bar))
        p.lineTo((a + stem, top - bar))
        p.lineTo((a + stem, sweep))
        p.qCurveTo((a + stem, bar + 77), (a + 11 + 5 * level, bar))
        p.closePath()
        put(char, path)

    # Join the arms of Ж with a continuous turn at the waist. Rotate
    # the left half around the centre to draw the right half.
    for char, top in (('Ж', 735), ('ж', 520)):
        path, p = begin()
        mid = top / 2
        side = 300 - narrow/2
        tip = 44 - level * 4
        width = narrow + (5 if char == 'ж' else 2)
        bend = 93 if char == 'Ж' else 85
        outer, inner = 123 - level * 4, 198 + 3 * level
        waist = 172 - level * 4
        # Continue each diagonal into its curve along the same tangent.
        slope = (outer - tip) / (mid - 78)
        rise = (inner - tip - width) / (mid - bend)
        join = inner + rise * (bend - thin/2)
        p.moveTo((side, narrow/2))
        for sign in (1, -1):
            def pt(u, v):
                return (300 + sign * (u - 300), mid + sign * v)

            p.lineTo(pt(side, -thin/2))
            p.qCurveTo(pt(join, -thin/2), pt(inner, -bend))
            p.lineTo(pt(tip + width + 34 * rise, 34 - mid))
            p.qCurveTo(pt(tip + width, -mid), pt(tip + width/2, -mid))
            p.qCurveTo(pt(tip, -mid), pt(tip + slope * 36, 36 - mid))
            p.lineTo(pt(outer, -78))
            p.qCurveTo(pt(outer + slope * 60, -18), pt(waist, 0))
            p.qCurveTo(pt(outer + slope * 60, 18), pt(outer, 78))
            p.lineTo(pt(tip + slope * 36, mid - 36))
            p.qCurveTo(pt(tip, mid), pt(tip + width/2, mid))
            p.qCurveTo(pt(tip + width, mid), pt(tip + width + 34 * rise, mid - 34))
            p.lineTo(pt(inner, bend))
            p.qCurveTo(pt(join, thin/2), pt(side, thin/2))
            p.lineTo(pt(side, mid - narrow/2))
            p.qCurveTo(pt(side, mid), pt(300, mid))
            p.qCurveTo(pt(600 - side, mid), pt(600 - side, mid - narrow/2))
        p.closePath()
        put(char, path)

    # Fit the two counters of upright в into the x-height. Its italic
    # counterpart keeps the source's continuous, handwritten loop.
    if not italic:
        path, p = begin()
        mid = 271
        p.moveTo((x, radius))
        p.lineTo((x, 520 - radius))
        p.qCurveTo((x, 520), (x + radius, 520))
        p.lineTo((z - 153, 520))
        p.qCurveTo((z - 16, 520), (z - 16, 394))
        p.qCurveTo((z - 16, 311), (z - 82, mid + 4))
        p.qCurveTo((z + 10, 248), (z + 10, 142))
        p.qCurveTo((z + 10, 0), (z - 136, 0))
        p.lineTo((x + radius, 0))
        p.qCurveTo((x, 0), (x, radius))
        p.closePath()
        counter(p, l, mid + thin/2, r - 16, 520 - thin, 65)
        counter(p, l, thin, r + 10, mid - thin/2, 75)
        put('в', path)

    # Б and the hard and soft signs share a lower bowl. Leave room for
    # the extra stem of ы by narrowing both strokes and the counter.
    for char in 'БЬьЪъЫы':
        path, p = begin()
        top = 735 if char.isupper() else 520
        hard, paired = char in 'Ъъ', char in 'Ыы'
        a = (147 if hard else 65 if paired else 88) - 3 * level
        b = (378 if paired else 520) + 3 * level
        width, stroke = (narrow, thin) if paired else (stem, bar)
        height = 416 if char.isupper() else 316 + 5 * level
        turn = min(171 if char.isupper() else 141, (b - a - width) * .70)
        p.moveTo((a, radius))
        if hard:
            p.lineTo((a, top - stroke))
            p.lineTo((32, top - stroke))
            p.lineTo((32, top))
        else:
            p.lineTo((a, top))
        if char == 'Б':
            p.lineTo((b - 20, top))
            p.lineTo((b - 20, top - stroke))
            p.lineTo((a + width, top - stroke))
        else:
            p.lineTo((a + width, top))
        p.lineTo((a + width, height))
        p.lineTo((b - turn, height))
        p.qCurveTo((b, height), (b, height - turn))
        p.lineTo((b, turn))
        p.qCurveTo((b, 0), (b - turn, 0))
        p.lineTo((a + radius, 0))
        p.qCurveTo((a, 0), (a, radius))
        p.closePath()
        counter(p, a + width, stroke, b - width, height - stroke, turn - width + 15)
        if paired:
            box(p, 600 - a - width, 0, 600 - a, top, radius)
        put(char, path, stem/2)

    # Ю needs a narrow bowl alongside the full-height left stroke.
    for char, top, axis in (('Ю', 740, 365), ('ю', 523, 260)):
        path, p = begin()
        a, b = 65 - 3 * level, 536 + 3 * level
        left = 227 - 2 * level
        turn = 140
        p.moveTo((a, 0))
        p.lineTo((a, top - (5 if char == 'Ю' else 3)))
        p.lineTo((a + narrow, top - (5 if char == 'Ю' else 3)))
        p.lineTo((a + narrow, axis + thin/2))
        p.lineTo((left, axis + thin/2))
        p.lineTo((left, top - turn))
        p.qCurveTo((left, top), (left + turn, top))
        p.lineTo((b - turn, top))
        p.qCurveTo((b, top), (b, top - turn))
        p.lineTo((b, turn - 3))
        p.qCurveTo((b, -3), (b - turn, -3))
        p.lineTo((left + turn, -3))
        p.qCurveTo((left, -3), (left, turn - 3))
        p.lineTo((left, axis - thin/2))
        p.lineTo((a + narrow, axis - thin/2))
        p.lineTo((a + narrow, 0))
        p.closePath()
        box(p, left + narrow, thin - 3, b - narrow, top - thin, turn - narrow + 9, True)
        put(char, path, narrow/2)

    # The two sides of ф share a center stem, with a longer descender
    # on the lowercase form. Keep the two counters equal in every weight.
    for char, low, top, bottom, high in (('Ф', 92, 643, 0, 735), ('ф', -3, 523, -215, 805)):
        path, p = begin()
        a, b = 57 - 3 * level, 543 + 3 * level
        left, right = 300 - narrow/2, 300 + narrow/2
        p.moveTo((left, bottom))
        p.lineTo((left, low))
        p.lineTo((a + 164, low))
        p.qCurveTo((a, low), (a, low + 165))
        p.lineTo((a, top - 165))
        p.qCurveTo((a, top), (a + 164, top))
        p.lineTo((left, top))
        p.lineTo((left, high))
        p.lineTo((right, high))
        p.lineTo((right, top))
        p.lineTo((b - 164, top))
        p.qCurveTo((b, top), (b, top - 165))
        p.lineTo((b, low + 165))
        p.qCurveTo((b, low), (b - 164, low))
        p.lineTo((right, low))
        p.lineTo((right, bottom))
        p.closePath()
        p.moveTo((a + narrow, low + 165))
        p.qCurveTo((a + narrow, low + thin), (a + 165 + narrow - thin, low + thin))
        p.lineTo((left, low + thin))
        p.lineTo((left, top - thin))
        p.lineTo((a + 165 + narrow - thin, top - thin))
        p.qCurveTo((a + narrow, top - thin), (a + narrow, top - 165))
        p.closePath()
        counter(p, right, low + thin, b - narrow, top - thin, 165 - thin)
        put(char, path, narrow/2)

    # Keep the open, curved terminals of З and з distinct from the flat
    # horizontal ends of the numeral three.
    for char, top, mid, turn in (('З', 740, 388, 174), ('з', 523, 272, 126)):
        path, p = begin()
        a = 87 - 3 * level
        b = 600 - a
        stroke = thin if char == 'з' else bar
        tip = 146 if char == 'З' else 104
        p.moveTo((a + 14, top - tip))
        p.qCurveTo((a + 25, top), (a + turn, top))
        p.lineTo((b - turn - 19, top))
        p.qCurveTo((b - 19, top), (b - 19, top - turn))
        p.lineTo((b - 19, mid + turn - 16))
        p.qCurveTo((b - 19, mid + 37), (b - 93, mid + 4))
        p.qCurveTo((b, mid - 24), (b, mid - turn))
        p.lineTo((b, turn - 3))
        p.qCurveTo((b, -3), (b - turn, -3))
        p.lineTo((a + turn, -3))
        p.qCurveTo((a + 12, -3), (a, tip - 3))
        p.qCurveTo((a, tip - 3 + stroke/2), (a + stem/2, tip - 3 + stroke/2))
        p.qCurveTo((a + stem, tip - 3 + stroke/2), (a + stem, tip - 3))
        p.qCurveTo((a + stem + 4, stroke - 3), (a + turn, stroke - 3))
        p.lineTo((b - turn, stroke - 3))
        p.qCurveTo((b - stem, stroke - 3), (b - stem, turn - 3))
        p.lineTo((b - stem, mid - turn))
        p.qCurveTo((b - stem, mid - stroke/2), (b - turn, mid - stroke/2))
        p.lineTo((239, mid - stroke/2))
        p.lineTo((239, mid + stroke/2))
        p.lineTo((b - turn - 19, mid + stroke/2))
        p.qCurveTo((b - stem - 19, mid + stroke/2), (b - stem - 19, mid + turn - 16))
        p.lineTo((b - stem - 19, top - turn))
        p.qCurveTo((b - stem - 19, top - stroke), (b - turn - 19, top - stroke))
        p.lineTo((a + turn, top - stroke))
        p.qCurveTo((a + stem + 17, top - stroke), (a + stem + 14, top - tip))
        p.qCurveTo((a + stem + 14, top - tip - stroke/2),
                   (a + stem/2 + 14, top - tip - stroke/2))
        p.qCurveTo((a + 14, top - tip - stroke/2), (a + 14, top - tip))
        p.closePath()
        put(char, path, radius)

    def finish(name):
        # Round Cyrillic terminals without editing the shared Greek or IPA
        # glyphs that Iosevka uses for some shapes. Retain accent composites.
        if name in forms:
            return
        glyph = glyf[name]
        if glyph.isComposite():
            if len(glyph.components) != 1:
                return
            part = glyph.components[0]
            if part.glyphName not in ('uni0393', 'uni03A0', 'uni029C', 'uni039B',
                                      'uni01A8', 'uni026F', 'uni03D0', 'uni03B4'):
                return
            assert part.x == part.y == 0 and not hasattr(part, 'transform')
            glyph = glyf[part.glyphName]
        forms[name] = soften(glyph, stem/2)

    for code in range(0x0400, 0x0530):
        if chr(code).isalpha() and code in cmap:
            finish(cmap[code])

    # The first two locl lookups in Iosevka 33.3.1 provide Serbian/Macedonian
    # and Bulgarian alternates. Keep their language-specific silhouettes.
    for lookup in font['GSUB'].table.LookupList.Lookup[:2]:
        for sub in lookup.SubTable:
            for source, target in sub.ExtSubTable.mapping.items():
                if source.startswith('uni04'):
                    finish(target)

    # These phonetic letters and symbols reuse Cyrillic outlines in the
    # source. Keep their original shapes independently of the new Cyrillic.
    for char in 'ᴙᴛᴦᶍ℈ⱨⱱꞫꭠ':
        name = cmap[ord(char)]
        if glyf[name].isComposite():
            part, = glyf[name].components
            assert part.x == part.y == 0 and not hasattr(part, 'transform')
            forms[name] = glyf[part.glyphName]
    return forms
