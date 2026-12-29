"""Validate the static assets and run the ligature checks on Cadmus WOFF2s."""
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from fontTools.ttLib import TTFont

from build import FAMILY, ROOT
from build_webfonts import DOCS, STYLES
from check_arrows import check


def verify(tmp):
    css = (DOCS / 'fonts.css').read_text()
    html = (DOCS / 'index.html').read_text()
    characters = set()
    for name in ('languages', 'cyrillic'):
        assert f'data-sample="{name}"' in html
        sample = html.split(f'<template id="{name}">')[1].split('</template>')[0]
        content = ElementTree.fromstring('<sample>' + sample + '</sample>')
        characters.update(''.join(content.itertext()).replace('\n', ''))
    for asset in ('fonts.css', 'style.css', 'compare.js'):
        assert asset in html and (DOCS / asset).is_file()
    for family in (FAMILY, 'Iosevka', 'JetBrainsMono', 'Hack'):
        assert f'--face: {family}' in html
        for style in STYLES:
            asset = f'assets/{family}-{style}.woff2'
            assert asset in css, asset
            with TTFont(DOCS / asset) as font:
                assert font.flavor == 'woff2'
                name = font['name'].getBestFamilyName()
                assert name.replace(' ', '') == family, (asset, name)
                assert font['OS/2'].usWeightClass == (700 if 'Bold' in style else 400)
                assert bool(font['head'].macStyle & 2) == ('Italic' in style)
                cmap = font.getBestCmap()
                assert all(n in cmap for n in range(32, 127))
                missing = {c for c in characters if ord(c) not in cmap}
                assert not missing, (asset, missing)
                if family == FAMILY:
                    # Decode first so hb-shape does not need built-in WOFF2 support.
                    path = tmp / f'{family}-{style}.ttf'
                    font.flavor = None
                    font.save(path)
                    # The web subsets omit PostScript glyph names.
                    check(path, desktop=False)
    for license_name in ('Hack.md', 'JetBrainsMono.txt', 'Iosevka-Cadmus.md'):
        assert (DOCS / 'licenses' / license_name).is_file()
    assert (DOCS / 'licenses/Iosevka-Cadmus.md').read_bytes() == (ROOT / 'LICENSE.md').read_bytes()


if __name__ == '__main__':
    with TemporaryDirectory() as directory:
        verify(Path(directory))
    print('All four families and 16 comparison faces passed.')
