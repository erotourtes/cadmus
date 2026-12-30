"""Check Latin, Cyrillic, punctuation, digits and arrows with HarfBuzz and FontTools."""
import json
import re
import subprocess
import unicodedata
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont


def shape(font, path, text, enabled=True, *, decompose=False, language='und'):
    source = unicodedata.normalize('NFD', text) if decompose else text
    data = subprocess.check_output([
        'hb-shape', str(path), '--text=' + source, '--output-format=json',
        '--features=calt=' + str(int(enabled)), '--language=' + language, '--no-glyph-names',
    ])
    glyphs = json.loads(data)
    assert len(glyphs) == len(text) and all(g['ax'] == 600 for g in glyphs), text
    return [font.getGlyphName(g['g']) for g in glyphs]


def check_latin(font, path):
    cmap, glyf = font.getBestCmap(), font['glyf']
    # Latin-1 Supplement, Latin Extended-A/B, IPA, modifiers and Extended Additional.
    for start, end in ((0xA0, 0x300), (0x1E00, 0x1F00)):
        for code in range(start, end):
            assert code in cmap and font['hmtx'][cmap[code]][0] == 600, (path, hex(code))
        accents = ''.join(chr(i) for i in range(start, end)
                          if unicodedata.normalize('NFD', chr(i)) != chr(i))
        assert shape(font, path, accents) == shape(font, path, accents, decompose=True), path
    for code in range(0x300, 0x370):
        assert font['hmtx'][cmap[code]][0] == 0, (path, hex(code))

    sample = '«Grüße» ‹élève› „Straße“ ẞ São Łódź Øresund ő ę ĥ'
    assert shape(font, path, sample) == [cmap[ord(c)] for c in sample], path
    assert glyf[cmap[ord('f')]].yMax == glyf[cmap[ord('h')]].yMax == 805
    # The middle stroke of ß has a horizontal run along both edges.
    points, _, flags = glyf[cmap[ord('ß')]].getCoordinates(glyf)
    edges = [y for i, ((x, y), (u, v)) in enumerate(zip(points, points[1:]))
             if flags[i] & flags[i+1] & 1 and 330 < y < 440 and y == v and abs(x - u) >= 50]
    assert len(edges) == 2 and max(edges) - min(edges) >= 72, path
    for char in 'ĺḱǩĥȟḧḟ':
        base = unicodedata.normalize('NFD', char)[0]
        # Italic k includes a second contour inside its loop.
        contours = glyf[cmap[ord(base)]].numberOfContours
        coords, ends, _ = glyf[cmap[ord(char)]].getCoordinates(glyf)
        split = ends[contours - 1] + 1
        stem = max(y for _, y in coords[:split])
        accent = min(y for _, y in coords[split:])
        assert accent - stem >= 45, (path, char)


def check_cyrillic(font, path):
    cmap, glyf = font.getBestCmap(), font['glyf']
    letters = ''.join(chr(i) for i in range(0x0400, 0x0530) if chr(i).isalpha())
    for char in letters:
        name = cmap[ord(char)]
        assert font['hmtx'][name][0] == 600 and glyf[name].numberOfContours, (path, char)
    for code in range(0x0483, 0x0488):
        assert font['hmtx'][cmap[code]][0] == 0, (path, hex(code))

    for lang, word in [('uk', 'Слава Україні! Джміль ґанок Єдність Життя'), ('be', 'Воўк'),
                       ('bg', 'Щъркелът'), ('sr', 'Љубав ђурђевак'), ('mk', 'Ѓорѓи враќа'),
                       ('ru', 'Ещё Йод')]:
        names = shape(font, path, word, language=lang)
        assert names == shape(font, path, word, language=lang, decompose=True), (path, word)

    # Check that locl survived subsetting, including the barred Serbian italics.
    sample = 'бгдпт'
    default = shape(font, path, sample, language='ru')
    bulgarian = shape(font, path, sample, language='bg')
    assert bulgarian[2] != default[2], path
    for lang in ('sr', 'mk'):
        local = shape(font, path, sample, language=lang)
        assert local[0] != default[0], (path, lang)
        if font['head'].macStyle & 2:
            assert all(a != b for a, b in zip(local, default)), (path, lang)

    for char, digit in [('б', '6'), ('З', '3')]:
        letter = glyf[cmap[ord(char)]]
        assert letter.getCoordinates(glyf)[0] != glyf[cmap[ord(digit)]].getCoordinates(glyf)[0]
    for char in 'ФфЫы':
        assert glyf[cmap[ord(char)]].numberOfContours == 3, (path, char)
    for char in 'Дд':
        letter = glyf[cmap[ord(char)]]
        assert letter.numberOfContours == 2, (path, char)
        cursive = char == 'д' and bool(font['head'].macStyle & 2)
        assert (letter.yMin > -10 if cursive else -150 < letter.yMin < -100), (path, char)
    for char in 'Жж':
        letter = glyf[cmap[ord(char)]]
        assert letter.numberOfContours == 1 and letter.yMin == 0, (path, char)


def check_punctuation(font, path):
    cmap, glyf = font.getBestCmap(), font['glyf']

    def contours(name):
        coords, ends, _ = glyf[name].getCoordinates(glyf)
        return [list(coords[start+1:end+1]) for start, end in zip([-1] + list(ends), ends)]

    def parts(char):
        return contours(cmap[ord(char)])

    dot, = parts('.')
    assert parts('?')[0] == parts('!')[0] == parts(':')[1] == dot
    assert parts(':')[0] == parts(';')[0]
    assert parts(';')[1] == parts(',')[0] and min(y for x, y in parts(',')[0]) < 0
    for char in '[]{}()':
        glyph = glyf[cmap[ord(char)]]
        assert abs(glyph.yMax - 823) <= 3 and abs(glyph.yMin + 143) <= 3, (path, char)

    # Contextual substitutions can move punctuation but must keep its shape.
    sample = '?? ?. ?: !! :: ;; ... * ** *= /* */ % %= %%'
    assert shape(font, path, sample, False) == [cmap[ord(c)] for c in sample]
    for char, name in zip(sample, shape(font, path, sample)):
        if char in ' =/':
            continue
        expected, actual = parts(char), contours(name)
        assert list(map(len, expected)) == list(map(len, actual)), (path, name)
        offsets = [(u - x, v - y) for a, b in zip(expected, actual)
                   for (x, y), (u, v) in zip(a, b)]
        dx, dy = zip(*offsets)
        # Slanting the raised asterisk before rounding can shift x by one unit.
        tolerance = 1 if char == '*' and font['head'].macStyle & 2 else 0
        assert max(dx) - min(dx) <= tolerance and min(dy) == max(dy), (path, name)
    star = glyf[cmap[ord('*')]]
    assert star.yMin + star.yMax == 680 and star.numberOfContours == 1

    for char in 'ij':
        tittle = parts(char)[-1]
        assert len(tittle) == len(dot) and min(y for _, y in tittle) > 520
    assert len(parts('&')) == 3 and len(parts('$')) == 1
    percent = parts('%')
    assert len(percent) == 5  # Two loops with counters and a single slash.
    slash_y = [y for _, y in percent[-1]]
    assert (min(slash_y), max(slash_y)) == (0, 736)
    dollar = glyf[cmap[ord('$')]]
    assert dollar.yMax > 800 and dollar.yMin < -90
    assert glyf[cmap[ord('~')]].yMin + glyf[cmap[ord('~')]].yMax == 680
    assert contours(shape(font, path, '~=')[0]) == parts('~')

    for operator, bars in [('==', 2), ('===', 3), ('!=', 2), ('!==', 3)]:
        names = shape(font, path, operator)
        for char, name in zip(operator, names):
            if char == '=':
                assert [len(loop) for loop in contours(name)] == [12] * bars, (path, name)
        if operator.startswith('!'):
            slash, lines = glyf[names[0]], glyf[names[1]]
            assert slash.xMin + slash.xMax == len(operator) * 600
            assert slash.yMin + slash.yMax == 680
            assert 160 <= slash.yMax - lines.yMax <= 200

    for length in (1, 2, 3, 4, 5, 8, 32):
        word = '!' + '=' * length
        plain = [cmap[ord(c)] for c in word]
        assert shape(font, path, word, False) == plain
        if length >= 3:
            assert shape(font, path, word) == plain, (path, word)

    for char in '=-_+#':
        base = cmap[ord(char)]
        for length in (1, 2, 3, 4, 5, 8, 32):
            word = char * length
            names = shape(font, path, word)
            assert shape(font, path, word, False) == [base] * length
            if char == '#' or length not in (2, 3):
                assert names == [base] * length, (path, word, names)
                continue
            # Only equality bars overlap. The other runs keep a narrow gap.
            for a, b in zip(names, names[1:]):
                gap = 600 + glyf[b].xMin - glyf[a].xMax
                if char == '=':
                    assert gap < 0, (path, word, gap)
                else:
                    assert 0 < gap < 600 + glyf[base].xMin - glyf[base].xMax
                    assert (glyf[a].yMin, glyf[a].yMax) == (glyf[base].yMin, glyf[base].yMax)

    sample = 'i++ +++ ### := ::= =: =:= ||> <|| |> <| </> <a/> </span>'
    assert shape(font, path, sample, False) == [cmap[ord(c)] for c in sample], path

    def centers(loops):
        # Twice the centre height so half-unit rounding is explicit.
        return sorted(min(y for _, y in loop) + max(y for _, y in loop) for loop in loops)

    levels = centers(parts('='))
    for word in (':=', '::=', '=:', '=:='):
        for name in shape(font, path, word):
            actual = centers(contours(name))
            assert all(abs(a - b) <= 1 for a, b in zip(actual, levels, strict=True)), (path, word)

    for word in ('<|', '|>', '<|>', '||>', '<||'):
        for char, name in zip(word, shape(font, path, word)):
            if char == '|':
                flags = glyf[name].getCoordinates(glyf)[2]
                assert name != cmap[ord('|')] and sum(not (flag & 1) for flag in flags) == 4, (path, word)

    # Check clearance along the slant, where a simple bounding box can overlap.
    slope = 160/966 if font['head'].macStyle & 2 else 0

    def span(name):
        xs = [x - (y - 340) * slope for x, y in contours(name)[0]]
        return min(xs), max(xs)

    left, slash, right = shape(font, path, '</>')
    assert slash == cmap[ord('/')]
    assert span(left)[1] < 600 + span(slash)[0] and span(slash)[1] < 600 + span(right)[0], path

    sample = 'snake_case __init__ a___b x____y'
    names = shape(font, path, sample)
    for run in re.finditer('_+', sample):
        assert names[run.start():run.end()] == shape(font, path, run.group()), (path, sample)

    assert parts('0')[:2] == parts('O')
    assert len(parts('0')[-1]) == len(dot)
    assert glyf[cmap[ord('Q')]].yMin < -100
    assert len({tuple(parts(c)[0]) for c in '$5Ss'}) == 4
    assert parts('G')[0][-7:] == parts('d')[0][-7:]
    # Keep the short foot and the straight quote's stroke width, even in italics.
    def foot_edge(char):
        return max(x for x, y in parts(char)[0] if y < 100)

    assert 50 <= foot_edge('a') - foot_edge('d') <= 75, path
    small_a = parts('a')
    assert len(small_a) == 3 and len(parts('o')) == 2, path
    mark = small_a[-1]
    assert (min(y for x, y in mark), max(y for x, y in mark)) == (176, 360), path
    quote, = parts("'")
    for (x, y), (u, v) in zip(mark, quote, strict=True):
        assert abs((u - x) - (v - y) * slope - 17) <= 1, path
    for char in 'àáäåа':  # Includes Cyrillic small a.
        assert parts(char)[:len(small_a)] == small_a, (path, char)
    assert glyf[cmap[ord('m')]].yMax == glyf[cmap[ord('n')]].yMax
    # B and P have a long, uninterrupted left stem. The two loops of 8
    # have a break in the silhouette on both sides at the waist.
    for char in 'BP8':
        points = parts(char)[0]
        longest = max(abs(a[1] - b[1]) for a, b in zip(points, points[1:] + points[:1]))
        assert (longest > 600) == (char != '8'), (path, char)
    sample = 'Ga 8BPR nm 0x8B 0xB8'
    assert shape(font, path, sample) == [cmap[ord(c)] for c in sample], path


def check_kitty_joins(font, path):
    # Kitty groups Iosevka-style ligatures by their glyph name suffixes.
    # Independent cells can clip or rescale the overhanging bars.
    for word in ('==', '===', '!==', ':=', '=:', '::='):
        names = shape(font, path, word)
        joins = 'rml' if len(word) == 3 else 'rl'
        assert all(name.endswith('.join-' + direction)
                   for name, direction in zip(names, joins, strict=True)), (path, word, names)


def check_metrics(font, path):
    os2, hhea = font['OS/2'], font['hhea']
    assert os2.sTypoAscender - os2.sTypoDescender + os2.sTypoLineGap == 1300, path
    assert hhea.ascent - hhea.descent + hhea.lineGap == 1300, path
    cmap, glyf = font.getBestCmap(), font['glyf']
    assert glyf[cmap[ord('x')]].yMax == os2.sxHeight == 536, path
    assert all(font['hmtx'][cmap[c]][0] == 600 for c in range(32, 127)), path
    # Browsers may place the underline closer to the baseline than the font
    # suggests. Keep @ level with d and check the actual curves in italics.
    bounds = BoundsPen(None)
    glyf[cmap[ord('@')]].draw(bounds, glyf)
    left, bottom, right, top = bounds.bounds
    d = glyf[cmap[ord('d')]]
    assert (bottom, top) == (d.yMin, d.yMax) and 0 <= left < right <= 600, path
    period = glyf[cmap[ord('.')]]
    assert period.yMax - period.yMin == 142 + (os2.usWeightClass - 400) // 10, path
    if os2.usWeightClass == 400 and not font['head'].macStyle & 2:
        stem = [x for x, y in glyf[cmap[ord('H')]].coordinates if x < 300]
        assert max(stem) - min(stem) == 89, path


def check(path, *, desktop=True):
    with TTFont(path) as font:
        check_metrics(font, path)
        if desktop:
            assert font['name'].getBestFamilyName() == 'Cadmus', path
            assert font['name'].getDebugName(6) == path.stem, path
            check_kitty_joins(font, path)
        post = font['post']
        assert (post.underlinePosition, post.underlineThickness) == (-165, 50), path
        assert post.underlinePosition - post.underlineThickness == font['hhea'].descent, path
        assert (font['OS/2'].yStrikeoutPosition, font['OS/2'].yStrikeoutSize) == (265, 51), path
        check_latin(font, path)
        check_cyrillic(font, path)
        check_punctuation(font, path)
        glyf = font['glyf']
        cmap = font.getBestCmap()

        def outline(name):
            return tuple(glyf[name].getCoordinates(glyf)[0])

        digits = '0123456789'
        names = [cmap[ord(c)] for c in digits]
        assert shape(font, path, digits) == shape(font, path, digits, False) == names
        for name, contours in zip(names, (3, 1, 1, 1, 1, 1, 2, 1, 3, 2)):
            glyph = glyf[name]
            assert glyph.numberOfContours == contours, (path, name)
            assert -3 <= glyph.yMin <= 0 and 735 <= glyph.yMax <= 740, (path, name)
            assert font['hmtx'][name] == (600, glyph.xMin), (path, name)

        def curve_controls(name):
            flags = glyf[name].getCoordinates(glyf)[2]
            return sum(not (flag & 1) for flag in flags)

        right_name = shape(font, path, '=>')[-1]
        left_name = shape(font, path, '<-')[0]
        right, left = outline(right_name), outline(left_name)
        assert curve_controls(right_name) == curve_controls(left_name) == 2
        assert len(left) == len(right) == 9 and left != right
        assert outline(cmap[ord('>')]) != right
        assert outline(cmap[ord('<')]) != left
        cases = {}
        for bar in '-=~':
            for n in range(1, 9):
                shaft = bar * n
                cases[shaft + '>'] = {-1: right}
                cases['<' + shaft + '>'] = {0: left, -1: right}
                cases['|' + shaft + '>'] = {-1: right}
                cases[shaft + '>>'] = {-1: right}
                cases['>' + shaft + '>'] = {0: right, -1: right}
                if shaft != '=':  # <= is a comparison
                    cases['<' + shaft] = {0: left}
                    if bar != '=':  # << followed by equals signs stays a shift
                        cases['<<' + shaft] = {0: left}
                    cases['<' + shaft + '<'] = {0: left, -1: left}

        text = ' '.join(cases)
        shaped = shape(font, path, text)
        index = 0
        for word, expected in cases.items():
            names = shaped[index:index + len(word)]
            for pos, head in expected.items():
                assert outline(names[pos]) == head, (path, word, names)
            for char, name in zip(word, names):
                if char == '=':
                    # Check each segment, including extensions and double tips.
                    levels = sorted({y for _, y in outline(name)})
                    assert len(levels) == 4, (path, word, levels)
                    centers = (sum(levels[:2]) / 2, sum(levels[2:]) / 2)
                    assert centers == (243, 437), (path, word, centers)
            index += len(word) + 1
        assert shape(font, path, text, False) == [cmap[ord(c)] for c in text]
        for name in shape(font, path, '<= >= << >> == === <<= >>= <<=='):
            assert outline(name) not in (left, right)
        for c in '←→↔⇐⇒⇔⟵⟶⟷⟸⟹⟺':
            glyph = glyf[cmap[ord(c)]]
            assert curve_controls(cmap[ord(c)]) == (4 if c in '↔⇔⟷⟺' else 2)
            assert glyph.numberOfContours == (2 if c in '⇔⟺' else 1) and glyph.yMin > 0
        print(f'{path.name} passed Latin, Cyrillic, punctuation, digits and {len(cases)} arrow cases')


if __name__ == '__main__':
    files = sorted((Path(__file__).parent / 'fonts').glob('Cadmus-*.ttf'))
    assert len(files) == 8
    for file in files:
        check(file)
