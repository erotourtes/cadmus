"""Adjust letter weight, x-height and vertical metrics after drawing the base forms."""
from copy import deepcopy
from math import hypot

X_HEIGHT = 536
LIFT = X_HEIGHT - 520


def expand(points):
    """Offset a TrueType contour three units towards the unpainted side."""
    # The source winds outer contours clockwise and counters anticlockwise.
    # Average adjacent edge normals, limiting the displacement at acute joins.
    normals = []
    for (x, y), (u, v) in zip(points[-1:] + points[:-1], points):
        length = hypot(u - x, v - y) or 1
        normals.append(((y - v) / length, (u - x) / length))
    for (a, b), (c, d) in zip(normals, normals[1:] + normals[:1]):
        scale = 3 / max(0.8, 1 + a*c + b*d)
        yield round((a + c) * scale), round((b + d) * scale)


def adjust(glyph, lower, regular, italic):
    # The lower band is shared by G and d. Preserve that foot, the baseline
    # and cap/ascender heights. Lift the shoulder without stretching the ends.
    start = 0
    for end in glyph.endPtsOfContours:
        points = list(glyph.coordinates[start:end + 1])
        offsets = expand(points) if regular else [(0, 0)] * len(points)
        for i, ((x, y), (dx, dy)) in enumerate(zip(points, offsets), start):
            lift = round(LIFT * max(0, min(1, (y - 100)/320, (700 - y)/165))) if lower else 0
            if regular:
                if -10 <= y <= 60 or -235 <= y <= -205:
                    dy += 3
                elif abs(y - 735) <= 12 or abs(y - 805) <= 12 or (lower and abs(y - 520) <= 12):
                    dy -= 3
            glyph.coordinates[i] = x + dx + (round(lift * 160/966) if italic else 0), y + dy + lift
        start = end + 1
    glyph.removeHinting()


def mark_small_a(glyph, quote, italic):
    """Center a shortened straight quote in the finished bowl of a."""
    # Move the two ends independently to keep the quote's width and radii.
    # The bowl center is 17 units left of the cell center to allow for the foot.
    bottom, top = X_HEIGHT // 2 - 92, X_HEIGHT // 2 + 92
    slope = 160 / 966 if italic else 0
    low = min(y for x, y in quote.coordinates)
    high = max(y for x, y in quote.coordinates)
    for x, y in quote.coordinates:
        dy = bottom - low if y < (low + high) / 2 else top - high
        glyph.coordinates.append((x - 17 + round(slope * dy), y + dy))
    glyph.flags.extend(quote.flags)
    glyph.endPtsOfContours.append(len(glyph.coordinates) - 1)
    glyph.numberOfContours += 1


def refine_letters(font, forms, weight, italic):
    os2, hhea = font['OS/2'], font['hhea']
    os2.sxHeight = X_HEIGHT
    # Add 50 units of leading across both sets of line metrics. Keep the
    # hhea descent fixed because it also anchors the Cadmus underline.
    os2.sTypoAscender += 25
    os2.sTypoDescender -= 25
    os2.usWinAscent += 25
    os2.usWinDescent += 25
    hhea.ascent += 25
    hhea.lineGap += 25

    cmap, glyf = font.getBestCmap(), font['glyf']
    # Latin, Greek, Cyrillic and decimal digits. Shared components also
    # cover precomposed vowels and Cyrillic letters based on Latin forms.
    letters = {
        name: chr(cp).islower() for cp, name in cmap.items()
        if (cp <= 0x52F or 0x1E00 <= cp <= 0x1EFF)
        and (chr(cp).isalpha() or 48 <= cp <= 57)
    }
    # Both bowls of sharp s belong to the full ascender, including its waist.
    letters[cmap[ord('ß')]] = False
    letters['f.short'] = True
    for lookup in font['GSUB'].table.LookupList.Lookup[:2]:
        for sub in lookup.SubTable:
            for src, dst in sub.ExtSubTable.mapping.items():
                if src.startswith('uni04') and src in letters:
                    letters[dst] = letters[src]

    for name, lower in letters.items():
        glyph = forms.get(name) or glyf[name]
        if glyph.isComposite():
            # Lift accents above short letters along with the new shoulder.
            # Accents over capitals and full ascenders retain their offsets.
            if lower and len(glyph.components) > 1:
                parts = glyph.components
                if any(500 <= glyf[p.glyphName].yMax + p.y <= 530 for p in parts):
                    for part in parts:
                        if glyf[part.glyphName].yMin + part.y >= 555:
                            part.y += LIFT
                            if italic:
                                part.x += round(LIFT * 160/966)
            continue
        if glyph.numberOfContours and (lower or weight == 400):
            forms[name] = deepcopy(glyph)
            adjust(forms[name], lower, weight == 400, italic)

    mark_small_a(forms['a'], forms['quotesingle'], italic)
