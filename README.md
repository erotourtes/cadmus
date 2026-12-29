# Latch Mono

A programming font derived from [Iosevka Term Extended 33.3.1](https://github.com/be5invis/Iosevka/releases/tag/v33.3.1). The eight TrueType files cover Regular, Medium, SemiBold and Bold, each with a matching italic.

Open [preview.html](preview.html) in a browser to try the fonts before installing. Keep it alongside the `fonts` directory. Click **Edit sample** to paste your own code. The preview runs locally.

## Install on Linux

Run these commands from the directory containing this file.

```sh
install -d "$HOME/.local/share/fonts/LatchMono"
install -m 644 fonts/LatchMono-*.ttf "$HOME/.local/share/fonts/LatchMono/"
fc-cache -f "$HOME/.local/share/fonts/LatchMono"
```

Restart your editor and choose **Latch Mono**. Start with Regular at 16 px and a 24 px line height. Try Medium for a darker stroke. The family has its own name and can coexist with Iosevka.

For VS Code, merge these entries into your settings.

```json
{
  "editor.fontFamily": "'Latch Mono', monospace",
  "editor.fontSize": 16,
  "editor.lineHeight": 24,
  "editor.fontLigatures": true
}
```

Set `editor.fontLigatures` to `false` for separate operator characters. In other applications the programming ligatures use OpenType contextual alternates (`calt`).

## Design

Version 1.4 applies the compact arrowhead from the JetBrains Mono-inspired `=>` to short, long, reversed and two-way code arrows. Single, double and wavy shafts keep their distinct meanings. The common horizontal Unicode arrows `← → ↔ ⇐ ⇒ ⇔` and their long forms share the same angle and flat terminals. Comparisons and bit shifts keep their own shapes.

Version 1.1 gives `<=` and `>=` narrower ligatures with sloping lower bars inspired by JetBrains Mono. Both keep their original two-cell advance. Standalone `≤` and `≥` and the unligated characters are unchanged.

The custom `@` uses a squared outline, an open tail and a single-storey bowl. The stroke grows more slowly than the other letters across weights to preserve the inner opening. Both square brackets have curved corners and flat terminals. The dotted zero, footed one, open four, hooked lowercase L and several other letters use Iosevka's alternate outlines by default. Printable ASCII advances 600 units in a 1000-unit em. The source's combining marks, wide symbols and OpenType features are retained.

## Rebuild

The finished TTFs need no build tools. To regenerate them, extract the upstream `PkgTTC-Iosevka-33.3.1` release with `Iosevka-Regular.ttc`, `Iosevka-Medium.ttc`, `Iosevka-SemiBold.ttc` and `Iosevka-Bold.ttc` in the same folder. The script uses the face indices and glyph names from that version.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install fonttools==4.56.0
.venv/bin/python build.py --source "$HOME/.local/share/fonts/PkgTTC-Iosevka-33.3.1"
```

Use `--weight Regular` for just the Regular and Italic pair. Use `--output` to write the fonts to another directory.

To check all eight styles after building, run `.venv/bin/python check_arrows.py` with HarfBuzz's `hb-shape` on your path. The checks cover arrowheads, cell widths, comparison and shift operators, and rendering with contextual alternates disabled.

## License

Iosevka is copyright 2015–2025 Renzhi Li (Belleve Invis). Latch Mono is a modified family distributed under the [SIL Open Font License 1.1](LICENSE.md). Include the license when redistributing the fonts.
