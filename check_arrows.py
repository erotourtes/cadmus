"""Check digits and arrow ligatures with HarfBuzz and FontTools after building."""
import json
import subprocess
from pathlib import Path

from fontTools.ttLib import TTFont


def shape(font, path, text, enabled=True):
    data = subprocess.check_output([
        'hb-shape', str(path), '--text=' + text, '--output-format=json',
        '--features=calt=' + str(int(enabled)), '--no-glyph-names',
    ])
    glyphs = json.loads(data)
    assert len(glyphs) == len(text) and all(g['ax'] == 600 for g in glyphs), text
    return [font.getGlyphName(g['g']) for g in glyphs]


def check(path):
    with TTFont(path) as font:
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
        print(f'{path.name} passed digit checks and {len(cases)} arrow cases')


if __name__ == '__main__':
    files = sorted((Path(__file__).parent / 'fonts').glob('Cadmus-*.ttf'))
    assert len(files) == 8
    for file in files:
        check(file)
