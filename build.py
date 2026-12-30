"""Build Cadmus from the Iosevka 33.3.1 weight collections."""
import argparse
import tomllib
from math import hypot
from pathlib import Path

from fontTools.otlLib.builder import (
    ChainContextSubstBuilder, ChainContextualRule, SingleSubstBuilder,
)
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from cyrillic import cyrillic
from latin import latin
from letterforms import box, letterforms, soften
from ligatures import programming_ligatures
from punctuation import punctuation
from reading import refine_letters
from symbols import equalities, symbols

ROOT = Path(__file__).resolve().parent
VERSION = tomllib.loads((ROOT / 'pyproject.toml').read_text())['project']['version']
SOURCE = Path.home() / ".local/share/fonts/PkgTTC-Iosevka-33.3.1"
FAMILY = "Cadmus"
WEIGHTS = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}
# Term Extended uses a 600-unit pitch with single-cell symbols and code ligatures.
FACES = {False: 4, True: 15}


def slant(pen, italic):
    # Match the source brackets' 160-unit shift across 966 units of height.
    k = 160 / 966 if italic else 0
    return TransformPen(pen, (1, 0, k, 1, -340 * k, 0))


def at_sign(weight, italic):
    """Fit a single-storey bowl and open return in a single cell."""
    path = TTGlyphPen(None)
    p = slant(path, italic)
    # Align with d so automatic underline skipping clears the whole return.
    top, bottom = 805, -3
    if italic:
        # Center the slant on the raised outline to keep both shoulders in-cell.
        shift = round((340 - (top + bottom) / 2) * 160 / 966)
        p = TransformPen(p, (1, 0, 0, 1, shift, 0))
    level = (weight - 400) // 100
    # Allow for three vertical strokes and the narrow gap between the bowls.
    stem = 74 + 8 * level
    bar = 72 + 8 * level
    left = 37 - level * 3 + (17 if italic else 0)
    right = 600 - left
    inner = right - stem
    bowl = 224 - 2 * level
    high, low = 591 + 3 * level, 198 - 3 * level
    tail = 403 + 2 * level
    outer = 172
    turn = 128

    # Outer stroke with the same quadratic shoulders as o and q.
    p.moveTo((tail - bar/2, bottom))
    p.lineTo((left + outer, bottom))
    p.qCurveTo((left, bottom), (left, bottom + outer))
    p.lineTo((left, top - outer))
    p.qCurveTo((left, top), (left + outer, top))
    p.lineTo((right - outer, top))
    p.qCurveTo((right, top), (right, top - outer))
    p.lineTo((right, low + stem/2))

    # Repeat the rounded foot of a and its small notch at the stem.
    p.qCurveTo((right, low), (right - stem/2, low))
    p.qCurveTo((inner + 10, low), (inner + 5, low + 20))
    p.qCurveTo((inner - 21, low), (right - turn, low))
    p.lineTo((bowl + turn, low))
    p.qCurveTo((bowl, low), (bowl, low + turn))
    p.lineTo((bowl, high - turn))
    p.qCurveTo((bowl, high), (bowl + turn, high))
    p.lineTo((right - turn, high))
    p.qCurveTo((inner - 22, high), (inner, high - 24))

    p.lineTo((inner, top - outer))
    p.qCurveTo((inner, top - bar), (right - outer, top - bar))
    p.lineTo((left + outer, top - bar))
    p.qCurveTo((left + stem, top - bar), (left + stem, top - outer))
    p.lineTo((left + stem, bottom + outer))
    p.qCurveTo((left + stem, bottom + bar), (left + outer, bottom + bar))
    p.lineTo((tail - bar/2, bottom + bar))
    p.qCurveTo((tail, bottom + bar), (tail, bottom + bar/2))
    p.qCurveTo((tail, bottom), (tail - bar/2, bottom))
    p.closePath()

    box(p, bowl + stem, low + bar, inner, high - bar, 74 - 6 * level, True)
    return path.glyph()


def bracket(corners, right, italic):
    """Keep the original terminals, adding a shallow bend at the spine."""
    path = TTGlyphPen(None)
    p = slant(path, italic)
    if right:  # rotate by 180 degrees about the center of the cell
        p = TransformPen(p, (-1, 0, 0, -1, 600, 680))
    (x, b), (_, t), (end, _), (_, hi), (inside, _), (_, lo) = corners[:6]
    radius = inside - x + 24
    p.moveTo((end, b))
    p.lineTo((x + radius, b))
    p.qCurveTo((x, b), (x, b + radius))
    p.lineTo((x, t - radius))
    p.qCurveTo((x, t), (x + radius, t))
    p.lineTo((end, t))
    p.lineTo((end, hi))
    p.lineTo((inside + 29, hi))
    p.qCurveTo((inside, hi), (inside, hi - 29))
    p.lineTo((inside, lo + 29))
    p.qCurveTo((inside, lo), (inside + 29, lo))
    p.lineTo((end, lo))
    p.closePath()
    return path.glyph()


def comparisons(glyf, weight, italic):
    """Redraw the default <= and >= pairs around the two-cell midpoint."""
    # Iosevka 33.3.1 uses different internal names in the italic collections.
    first = 23773 if italic else 23747
    less_bar = f'.g{first + 6}.join-l'
    # Other variants share the horizontal bar. Detach them before tilting it.
    for alias in (f'.g{first + 2}', f'.g{first + 3}.join-l'):
        assert glyf[alias].getComponentNames(glyf) == [less_bar]
        glyf[alias] = glyf[less_bar]

    def polygon(points, origin, mirror):
        path = TTGlyphPen(None)
        p = slant(TransformPen(path, (1, 0, 0, 1, origin, 0)), italic)
        if mirror:
            points = [(-x, y) for x, y in reversed(points)]
        p.moveTo(points[0])
        for pt in points[1:]:
            p.lineTo(pt)
        p.closePath()
        return path.glyph()

    # The angle sits on the first cell and the parallel bar on the second.
    # Both are centered over the boundary, leaving 295 units on either side.
    stroke = 80 + (weight - 400) // 10
    half_tip = stroke // 2 + 5
    angle = [(-305, 150), (-305, 150 + stroke), (225, 425),
             (-305, 700 - stroke), (-305, 700), (305, 425 + half_tip),
             (305, 425 - half_tip)]
    bar = [(-305, -75), (-305, -75 + stroke),
           (305, 155 + stroke), (305, 155)]
    return {
        f'.g{first}.join-r': polygon(angle, 600, True),
        f'.g{first + 1}.join-r': polygon(angle, 600, False),
        less_bar: polygon(bar, 0, True),
        f'.g{first + 7}': polygon(bar, 0, False),
    }


def arrows(font, weight, italic):
    """Use one chevron for all lengths of Iosevka's horizontal code arrows."""
    level = (weight - 400) // 100
    half = (35, 40, 43, 46)[level]
    inset = (88, 85, 83, 81)[level]
    tip = 600 - inset
    thickness = round(2 * half * 1.28)
    inner = tip - thickness
    bar_offset = 97  # Distance from the arrow axis to each double shaft.
    slope = 0.8  # Horizontal travel per vertical unit of the chevron.

    # These are the internal names of the 33.3.1 arrow components. Other
    # glyphs in the same range construct equality tests and bit shifts.
    def part(number, join=''):
        return f'.g{number + (26 if italic else 0)}' + ('.join-' + join if join else '')

    def contour(p, points, tips=(), stem=half):
        """Round only the outer apex, keeping the inside corner and ends flat."""
        p.moveTo(points[0])
        for i, point in enumerate(points[1:], 1):
            if point not in tips:
                p.lineTo(point)
                continue
            # Two tangent quadratics, mirrored for a left-facing head.
            x, y = point
            direction = 1 if points[i-1][1] > y else -1
            radius = direction * stem * 1.35
            norm = hypot(1, slope)
            dy = radius * slope / norm
            dx = radius * (norm - 1)
            control = dy - dx / slope
            p.lineTo((x - slope * dy, y + dy))
            p.qCurveTo((x - dx, y + control), (x - dx, y - control),
                       (x - slope * dy, y - dy))
        p.closePath()

    def chevron(left, shift=0):
        path = TTGlyphPen(None)
        p = slant(path, italic)
        points = [(inner - 236, 45), (inner, 340), (inner - 236, 635),
                  (tip - 236, 635), (tip, 340), (tip - 236, 45)]
        if left:
            points = [(600 - x, y) for x, y in reversed(points)]
        apex = (inset if left else tip) + shift
        contour(p, [(x + shift, y) for x, y in points], [(apex, 340)])
        return path.glyph()

    # Straight and wavy arrows share single heads. The double-line heads
    # also have shifted composites for repeated tips such as ==>>.
    glyphs = {
        part(26817): chevron(False), part(26833): chevron(True),
        part(26824, 'r'): chevron(False, 160), part(26840, 'l'): chevron(True, -160),
        part(26811): chevron(False), part(26808): chevron(True),
    }

    # Shaft coordinates are relative to the cell being drawn. Follow the
    # slope inside each arrowhead and overlap adjacent pieces by 16 units.
    def bars(start, stop, shift):
        def span(y):
            reach = inner + 16 - abs(y - 340) * slope
            x = -reach if start is None else start
            z = 600 + reach + shift if stop is None else stop
            return x, z

        path = TTGlyphPen(None)
        p = slant(path, italic)
        for center in (340 - bar_offset, 340 + bar_offset):
            lo, hi = center - half, center + half
            a, b = span(lo)
            c, d = span(hi)
            contour(p, [(a, lo), (c, hi), (d, hi), (b, lo)])
        return path.glyph()

    # None denotes an end that meets a chevron. Preserve the specialized
    # bearings for extensions, two-way arrows and a vertical bar at the tail.
    for number, join, start, stop in (
        (25963, 'r', inset, None), (25987, 'r', inset, 600 + inset + 16),
        (26063, 'l', None, tip), (26315, 'l', -inset - 16, tip),
        (26071, 'm', None, None), (26091, 'm', None, 608),
        (26287, 'm', -8, None), (26343, 'm', -inset - 16, 608),
        (26179, 'm', -184, None), (26203, 'm', -184, 600 + inset + 16),
        (26079, 'm', None, 784), (26331, 'm', -inset - 16, 784),
        (25967, 'r', inset, None), (26183, 'm', -184, None),
        (26291, 'm', -8, None),
    ):
        # The first tip in =>> is displaced towards the second tip.
        shift = 160 if number in (25967, 26183, 26291) else 0
        glyphs[part(number, join)] = bars(start, stop, shift)

    # In ->> and <<- the outer character is still a plain comparison sign.
    # Substitute it only next to an arrow, leaving >>, <<, >= and <= alone.
    gsub = font['GSUB'].table
    lookups = gsub.LookupList.Lookup
    swap = SingleSubstBuilder(font, None)
    swap.mapping = {'greater': part(26817), 'less': part(26833)}
    swap.lookup_index = len(lookups)
    lookups.append(swap.build())
    context = ChainContextSubstBuilder(font, None)
    right = [part(26817), part(26824, 'r'), part(26813, 'l'), part(26812, 'm')]
    left = [part(26833), part(26840, 'l'), part(26810, 'r'), part(26809, 'm')]
    # Tail chevrons in >=>, <-< and their longer forms.
    right_tails = [part(n, 'r') for n in (25567, 25571, 25591, 25963, 25967, 25987, 26760, 26761, 26763)]
    left_tails = [part(n, 'l') for n in (25667, 25703, 25919, 26063, 26315, 26746, 26754, 26770)]
    context.rules = [
        ChainContextualRule([right], [['greater']], [], [[swap]]),
        ChainContextualRule([], [['less']], [left], [[swap]]),
        ChainContextualRule([], [['greater']], [right_tails], [[swap]]),
        ChainContextualRule([left_tails], [['less']], [], [[swap]]),
    ]
    lookups.append(context.build())
    gsub.LookupList.LookupCount = len(lookups)
    calt = next(r.Feature for r in gsub.FeatureList.FeatureRecord if r.FeatureTag == 'calt')
    calt.LookupListIndex.append(len(lookups) - 1)
    calt.LookupCount = len(calt.LookupListIndex)

    # Fit the same angle and flat terminals into the one- and two-cell
    # Unicode arrows, keeping the sidebearings clear even in italic.
    cmap = font.getBestCmap()
    for symbols, width in [('←→↔⇐⇒⇔', 600), ('⟵⟶⟷⟸⟹⟺', 1200)]:
        compact = width == 600
        height = 210 if compact else 295
        depth = height * slope
        edge = 12 if compact else inset
        stem = round(half * 0.80) if compact else half
        gap = 66 if compact else bar_offset
        def side(headed, outer):
            if not headed:
                return [(edge, -outer), (edge, outer)]
            base = edge + depth
            root = base + round(stem * 2.56)
            join = root - (height - outer) * slope
            return [(join, -outer), (root, -height), (base, -height),
                    (edge, 0), (base, height), (root, height), (join, outer)]

        for i, char in enumerate(symbols):
            double = i >= 3
            outer = gap + stem if double else stem
            left_head, right_head = i % 3 != 1, i % 3 != 0
            path = TTGlyphPen(None)
            p = TransformPen(slant(path, italic), (1, 0, 0, 1, 0, 340))
            coords = side(left_head, outer) + [(width-x, -y) for x, y in side(right_head, outer)]
            if double:
                # The white space runs out through the tail on one-way arrows.
                inside = edge + round(stem * 2.56)
                h = gap - stem
                bend = inside + h * slope
                if left_head and right_head:
                    contour(p, [(inside, 0), (bend, -h), (width-bend, -h),
                                (width-inside, 0), (width-bend, h), (bend, h)])
                else:
                    slot = [(width-edge, h), (bend, h), (inside, 0),
                            (bend, -h), (width-edge, -h)]
                    if right_head:
                        slot = [(width-x, -y) for x, y in slot]
                    tail = -1 if left_head else 1
                    coords[tail:tail] = slot
            contour(p, coords, [(edge, 0), (width - edge, 0)], stem)
            glyphs[cmap[ord(char)]] = path.glyph()
    return glyphs


def operator_runs(font, weight, italic):
    """Apply run lengths after Iosevka has selected arrows and comparisons."""
    level = (weight - 400) // 100
    inset = (88, 85, 83, 81)[level]
    radius = 26 + 3 * level
    glyf = font['glyf']
    metrics = font['hmtx']
    gsub = font['GSUB'].table
    lookups = gsub.LookupList.Lookup
    context = ChainContextSubstBuilder(font, None)

    def install(name, path):
        glyph = path.glyph()
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        metrics[name] = (600, glyph.xMin)
        return name

    def bars(name, x, z, centers, stroke):
        path = TTGlyphPen(None)
        p = slant(path, italic)
        for y in centers:
            box(p, x, y - stroke/2, z, y + stroke/2, radius)
        return install(name, path)

    def short_run(base):
        glyph = glyf[base]
        center = (glyph.yMin + glyph.yMax) / 2
        width = glyph.yMax - glyph.yMin
        gap = 40 - level
        return (
            bars(base + '.runL', inset, 600 - gap, [center], width),
            bars(base + '.runM', gap, 600 - gap, [center], width),
            bars(base + '.runR', gap, 600 - inset, [center], width),
        )

    dash_l, dash_m, dash_r = short_run('hyphen')
    under_l, under_m, under_r = short_run('underscore')

    # Overlap the three parts just enough to hide the interior rounded ends.
    stroke = (68, 76, 82, 88)[level]
    centers = (340 - 205, 340, 340 + 205)

    def triple(name, x, z):
        return bars(name, x, z, centers, stroke)

    # Kitty uses Iosevka's join suffixes to render overlapping cells together.
    # The first glyph joins to the right, the last to the left.
    eq_l = triple('equal.triple.join-r', inset, 600 + radius)
    eq_m = triple('equal.triple.join-m', -radius, 600 + radius)
    eq_r = triple('equal.triple.join-l', -radius, 600 - inset)
    neq = triple('equal.tripleNot.join-m', inset - 600, 600 + radius)

    # Keep the slash centered over the joined bars, with the same projection
    # above and below them for != and !==. The slash occupies the first cell.
    def strike(name, center, reach):
        path = TTGlyphPen(None)
        p = TransformPen(slant(path, italic), (1, 0, .4, 1, center, 340))
        half = 39 + 5 * level
        box(p, -half, -reach, half, reach, radius)
        return install(name, path)

    double_slash = strike('equal.doubleSlash', 600, 316 + 5 * level)
    triple_slash = strike('equal.tripleSlash.join-r', 900, 418 + 5 * level)

    # Refresh the glyph IDs cached before the new outlines were added.
    font.setGlyphOrder(glyf.glyphOrder)

    def part(number, join):
        return f'.g{number + (26 if italic else 0)}.join-{join}'

    def rule(before, after, prefix=()):
        # Keep each character in its original 600-unit cell for cursor movement.
        swaps = []
        for source, target in zip(before, after, strict=True):
            if source == target:
                swaps.append([])
                continue
            swap = SingleSubstBuilder(font, None)
            swap.mapping = {source: target}
            swap.lookup_index = len(lookups)
            lookups.append(swap.build())
            swaps.append([swap])
        context.rules.append(ChainContextualRule(
            [[n] for n in prefix], [[n] for n in before], [], swaps))

    # Version 33.3.1 shapes four and longer runs as L M M R, followed
    # by any number of extensions. Restore the separate base glyphs.
    for base, first, triple_parts in (
        ('equal', 25982, [eq_l, eq_m, eq_r]),
        ('hyphen', 25586, [dash_l, dash_m, dash_r]),
    ):
        left = part(first, 'r')
        middle = part(first + 324, 'm')
        right = part(first + 296, 'l')
        extension = part(first + 332, 'l')
        rule([left, middle, middle, right], [base] * 4)
        rule([extension], [base], prefix=[base])
        rule([left, middle, right], triple_parts)

    rule(['hyphen', 'hyphen'], [dash_l, dash_r])

    # Iosevka joins three or more underscores as L M... R. Match the exact
    # triple first, then separate every segment left over from longer runs.
    rule(['underscore'] * 2, [under_l, under_r])
    joined = [part(n, 'l') for n in (26871, 26872, 26873)]
    rule(joined, [under_l, under_m, under_r])
    for segment in joined:
        rule([segment], ['underscore'])

    # The source uses distinct strike glyphs for each run length. Restore
    # the literal four-character prefix so the extension rule above can
    # separate every further '='. Arrow glyphs have their own sequences.
    offset = 26 if italic else 0
    end = part(26278, 'l')
    not_equal = part(26018, 'm')
    rule([f'.g{26929 + offset}'], [double_slash])
    rule([f'.g{26970 + offset}', not_equal, end], [triple_slash, neq, eq_r])
    rule([f'.g{27011 + offset}', not_equal, part(26306, 'm'), end],
         ['exclam', 'equal', 'equal', 'equal'])

    def finish_context():
        lookups.append(context.build())
        gsub.LookupList.LookupCount = len(lookups)
        calt = next(r.Feature for r in gsub.FeatureList.FeatureRecord if r.FeatureTag == 'calt')
        calt.LookupListIndex.append(len(lookups) - 1)
        calt.LookupCount = len(calt.LookupListIndex)

    finish_context()
    # Match the final operator forms, including the expanded equality runs.
    context = ChainContextSubstBuilder(font, None)
    programming_ligatures(font, weight, italic, slant, rule)
    font.setGlyphOrder(glyf.glyphOrder)
    finish_context()


def customize(font, weight, italic, corners):
    # Align the bottom of the underline with the descent, clear of underscores.
    post = font['post']
    post.underlinePosition = font['hhea'].descent + post.underlineThickness
    glyf = font['glyf']
    metrics = font['hmtx']
    variants = {
        'one': 'one.cv01-3', 'four': 'four.cv04-7',
        'l': 'l.cv47-10', 't': 't.cv54-8',
    }
    if not italic:
        variants.update(f='f.cv41-12', g='g.cv42-8', y='y.cv59-4')
    for base, alt in variants.items():
        assert metrics[alt][0] == metrics[base][0] == 600
        glyf[base] = glyf[alt]
        metrics[base] = metrics[alt]
    letters = letterforms(font, weight, italic, slant)
    metrics['f.short'] = metrics['f']
    replacements = {
        **cyrillic(font, weight, italic, slant),
        **letters,
        **latin(font, letters, weight, italic, slant),
        **punctuation(weight, italic, slant),
        **symbols(font, weight, italic, slant),
        **equalities(font, weight, italic, slant),
        'at': at_sign(weight, italic),
        'bracketleft': soften(bracket(corners, False, italic), 37),
        'bracketright': soften(bracket(corners, True, italic), 37),
        **comparisons(glyf, weight, italic),
        **arrows(font, weight, italic),
    }
    refine_letters(font, replacements, weight, italic)
    for name, glyph in replacements.items():
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        metrics[name] = (metrics[name][0], glyph.xMin)
    operator_runs(font, weight, italic)
    # Recompute bearings for dependent composites such as accented letters.
    changed = set(variants) | set(replacements)
    composites = {}
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.isComposite():
            # Preserve the component heights the original offsets assume.
            for component in glyph.components:
                if component.glyphName == 'asterisk':
                    component.glyphName = 'asterisk.VSAB-1'
                elif component.glyphName == 'f':
                    component.glyphName = 'f.short'
                elif name == 'uni0403' and component.glyphName == 'uni0393':
                    # Macedonian Ѓ uses the new Cyrillic Г under the acute.
                    component.glyphName = 'uni0413'
            composites[name] = glyph.getComponentNames(glyf)
        elif glyph.numberOfContours > 0 and glyph.flags[0] & 0x40:
            # A repeated first point flag in the TTC duplicates OVERLAP_SIMPLE.
            # OpenType Sanitizer permits that flag only on the first point.
            for i in range(1, len(glyph.flags)):
                if not glyph.flags[i] & 0x40:
                    break
                glyph.flags[i] &= ~0x40
    while changed:
        changed = {n for n, parts in composites.items() if changed.intersection(parts)}
        for name in changed:
            glyph = glyf[name]
            # Composite hint programs can reference the old point numbering.
            glyph.removeHinting()
            glyph.recalcBounds(glyf)
            metrics[name] = (metrics[name][0], glyph.xMin)


def rename(font, style, italic):
    sub = 'Italic' if italic else 'Regular'
    legacy = FAMILY
    if style == 'Bold':
        sub = 'Bold Italic' if italic else 'Bold'
    elif style != 'Regular':
        legacy += ' ' + style
    face = sub if legacy == FAMILY else style + (' Italic' if italic else '')
    full = FAMILY + ' ' + face
    ps = FAMILY + '-' + face.replace(' ', '')
    names = {
        1: legacy, 2: sub, 3: VERSION + ';' + ps, 4: full, 5: 'Version ' + VERSION,
        6: ps, 10: 'A monospace family for code, derived from Iosevka Term Extended 33.3.1 by Renzhi Li.',
        16: FAMILY, 17: face, 21: FAMILY, 22: face,
    }
    table = font['name']
    for record in table.names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding())
    font['head'].fontRevision = float(VERSION)
    font['head'].macStyle &= ~64  # normal width within this family
    font['OS/2'].usWidthClass = 5
    return ps


def build(source, output, style):
    file = source / f'Iosevka-{style}.ttc'
    for italic, index in FACES.items():
        with TTFont(file, fontNumber=index, recalcTimestamp=False) as font:
            assert font['name'].getDebugName(5) == 'Version 33.3.1'
            assert font['name'].getDebugName(16) == 'Iosevka Term'
            assert font['OS/2'].usWeightClass == WEIGHTS[style]
            if not italic:
                corners = font['glyf']['bracketleft'].getCoordinates(font['glyf'])[0]
            customize(font, WEIGHTS[style], italic, corners)
            path = output / (rename(font, style, italic) + '.ttf')
            font.save(path)
            print(path, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--output', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--weight', choices=WEIGHTS, action='append')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for style in args.weight or WEIGHTS:
        build(args.source, args.output, style)
