"""Markup, pipe, plus and assignment forms for Iosevka Term 33.3.1."""
from copy import deepcopy

from fontTools.pens.ttGlyphPen import TTGlyphPen

from letterforms import box


def programming_ligatures(font, weight, italic, slant, rule):
    level = (weight - 400) // 100
    glyf = font['glyf']

    def store(name, glyph):
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        font['hmtx'][name] = (600, glyph.xMin)
        return name

    def part(number, join=''):
        suffix = '.join-' + join if join else ''
        return f'.g{number + (26 if italic else 0)}{suffix}'

    # Keep the flat cuts of < and >. Extend only the arm near the slash
    # and leave a visible gap in </, /> and JSX closing fragments.
    for left, base, number, join in [(True, 'less', 27215, 'r'), (False, 'greater', 27216, 'l')]:
        angle = deepcopy(glyf[base])
        dx = (115 - 5 * level) * (1 if left else -1)
        dy = -round(dx * .615)
        if italic:
            dx += round(dy * 160/966)
        for i, (x, y) in enumerate(angle.coordinates):
            if (left and y < 150) or (not left and y > 530):
                angle.coordinates[i] = (x + dx, y + dy)
        store(part(number, join), angle)

    # Round the pipe ends. Rotate the angle about the centre of its cell
    # so both directions keep the same gap and contour winding.
    path = TTGlyphPen(None)
    half = 40 + 5 * level
    box(slant(path, italic), 300 - half, -36, 300 + half, 716, half)
    store(part(27209), path.glyph())
    tip = 139 - 2 * level
    reach = 789 - half
    thick = 69 + 7 * level
    outer = half + (reach - half - tip) * .57
    inner = (reach - tip - thick) * .57
    points = [(reach - half, -outer), (tip, -half), (tip, half), (reach - half, outer),
              (reach, inner), (tip + thick, 0), (reach, -inner)]
    for number, join, sign in [(27208, 'r', 1), (27210, 'l', -1)]:
        path = TTGlyphPen(None)
        p = slant(path, italic)
        for i, (u, v) in enumerate(points):
            (p.lineTo if i else p.moveTo)((300 + sign * (u - 300), 340 + sign * v))
        p.closePath()
        store(part(number, join), path.glyph())

    # Extend only the inner arms of ++ and +++ by the same amount as --.
    def plus(name, left, right):
        glyph = deepcopy(glyf['plus'])
        dx = (88, 85, 83, 81)[level] - (40 - level)
        for i, (x, y) in enumerate(glyph.coordinates):
            if left and x < 170:
                glyph.coordinates[i] = (x - dx, y)
            elif right and x > 430:
                glyph.coordinates[i] = (x + dx, y)
        return store(name, glyph)

    pl = plus('plus.runL', False, True)
    pm = plus('plus.runM', True, True)
    pr = plus('plus.runR', True, False)
    rule(['plus', 'plus'], [pl, pr])
    rule([part(27221, 'r'), part(25514, 'm'), part(27222, 'l')], [pl, pm, pr])
    rule([part(25190, 'r'), part(25514, 'm'), part(25514, 'm'), part(25486, 'l')], ['plus'] * 4)
    rule([part(25522, 'l')], ['plus'])
    # Restore separate hashes in Markdown heading runs of any length.
    rule(['.g18990.join-r' if italic else '.g18974.join-r'], ['numbersign'])

    # Align the dot centres to the two equals strokes. Leave enough room
    # between dots in bold without changing ordinary colons or ::.
    ys = [y for _, y in glyf['equal'].coordinates if y > 340]
    dist = (min(ys) + max(ys))/2 - 340
    stroke = max(ys) - min(ys)
    dot = 108 + 7 * level

    def marks(name, x, z, height, radius):
        path = TTGlyphPen(None)
        p = slant(path, italic)
        for center in (340 - dist, 340 + dist):
            box(p, x, center - height/2, z, center + height/2, radius)
        return store(name, path.glyph())

    def dots(name, x):
        return marks(name, x - dot/2, x + dot/2, dot, dot/4)

    def bars(name, x, z):
        return marks(name, x, z, stroke, 26 + 3 * level)

    colon = '.g18048' if italic else '.g18032'
    colons = ['.g19042', '.g19118'] if italic else ['.g19024', '.g19096']
    rule(['equal', colon, 'equal'], ['equal', dots('colon.between', 300), 'equal'])
    # Mark the bars that reach into a neighboring cell as part of the same
    # ligature so Kitty doesn't shrink them to fit an individual cell.
    rule([colon, 'equal'], [dots('colon.assign.join-r', 254), bars('equal.assign.join-l', -146, 400)])
    rule(['equal', colon], [bars('equal.reverseAssign.join-r', 200, 746),
                            dots('colon.reverseAssign.join-l', 346)])
    rule(colons + ['equal'], [dots('colon.define.join-r', 310), dots('colon.define.join-m', 74),
                              bars('equal.define.join-l', -315, 345)])
