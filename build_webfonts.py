"""Generate the comparison page's Cadmus and standard Iosevka web fonts."""
import argparse
import shutil
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

from build import FAMILY, ROOT, SOURCE

DOCS = ROOT / 'docs'
STYLES = ('Regular', 'Bold', 'Italic', 'BoldItalic')
# Keep extended Latin, Greek, Cyrillic, punctuation and mathematical operators.
RANGES = ('U+0020-052F,U+1C80-1C8F,U+1E00-1EFF,U+2000-206F,U+20A0-20CF,'
          'U+2116,U+2190-22FF,U+27F5-27FA,U+2C60-2C7F,U+2DE0-2DFF,'
          'U+A640-A69F,U+A720-A7FF,U+1E030-1E08F')


def write_subset(font, name, style):
    opts = subset.Options()
    opts.hinting = False
    opts.layout_features = ['calt', 'ccmp', 'locl', 'liga', 'rlig', 'clig',
                            'mark', 'mkmk', 'kern']
    sub = subset.Subsetter(options=opts)
    sub.populate(unicodes=subset.parse_unicodes(RANGES))
    sub.subset(font)
    font.flavor = 'woff2'
    path = DOCS / 'assets' / f'{name}-{style}.woff2'
    font.save(path)
    print(path.name, flush=True)


def build(source):
    (DOCS / 'assets').mkdir(parents=True, exist_ok=True)
    (DOCS / 'licenses').mkdir(exist_ok=True)
    shutil.copyfile(ROOT / 'LICENSE.md', DOCS / 'licenses' / 'Iosevka-Cadmus.md')
    for style in STYLES:
        weight = 'Bold' if 'Bold' in style else 'Regular'
        # Show the original width, not the extended Term cut used for Cadmus.
        index = 7 if 'Italic' in style else 0
        with TTFont(source / f'Iosevka-{weight}.ttc', fontNumber=index,
                    recalcTimestamp=False) as font:
            assert font['name'].getDebugName(16) == 'Iosevka'
            assert font['name'].getDebugName(5).split(';')[0] == 'Version 33.3.1'
            write_subset(font, 'Iosevka', style)
        with TTFont(ROOT / 'fonts' / f'{FAMILY}-{style}.ttf', recalcTimestamp=False) as font:
            write_subset(font, FAMILY, style)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=SOURCE)
    build(parser.parse_args().source)
