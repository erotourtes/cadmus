# Cadmus

A programming font derived from [Iosevka Term Extended 33.3.1](https://github.com/be5invis/Iosevka/releases/tag/v33.3.1). The eight TrueType files cover Regular, Medium, SemiBold and Bold, each with a matching italic.

Open [docs/index.html](docs/index.html) in a browser to compare Cadmus with Iosevka, JetBrains Mono and Hack. Select **Custom** to paste your own code. The size, style and ligature controls apply to all four samples. The page works offline, and your text stays in the browser.

Each heading estimates how many single-width characters fit across the full browser viewport. Hover over the count or focus it to see the cell width and the capacity of that comparison pane. The estimate excludes editor gutters and sidebars. Select **Alphabet** for a close look at `a d o c`, or **Numbers** to compare digits with similar letters and see them in timestamps, addresses and numeric literals.

The [docs](docs/) folder is a standalone static site. Serve it directly or [publish it with GitHub Pages](#github-pages). The comparison uses the original width of Iosevka. Cadmus and Iosevka use web subsets for the sample text, Latin, Greek, Cyrillic and selected symbols. Characters outside the available glyphs use browser fallback.

## Install on Linux

Extract the desktop package or build the fonts first. Run these commands from the directory containing this file.

```sh
install -d "$HOME/.local/share/fonts/Cadmus"
install -m 644 fonts/Cadmus-*.ttf "$HOME/.local/share/fonts/Cadmus/"
fc-cache -f "$HOME/.local/share/fonts/Cadmus"
```

Restart your editor and choose **Cadmus**. Start with Regular at 16 px and a 24 px line height. Try Medium for a darker stroke. The family has its own name and can coexist with Iosevka.

For VS Code, merge these entries into your settings.

```json
{
  "editor.fontFamily": "'Cadmus', monospace",
  "editor.fontSize": 16,
  "editor.lineHeight": 24,
  "editor.fontLigatures": true
}
```

Set `editor.fontLigatures` to `false` for separate operator characters. In other applications the programming ligatures use OpenType contextual alternates (`calt`).

## Design

Version 1.991 aligns the dots in `:=`, `::=`, `=:` and `=:=` with the equals strokes. The inner arms of `++` and `+++` use the narrow gaps of `--` and `---`. Longer runs and repeated hashes stay separate. Pipe operators such as `|>` have rounded bar ends, and `</>` leaves space on either side of the slash. Try **Operators** with ligatures on and off.

Version 1.99 gives the single-storey `a` a short outward foot to distinguish it from `o` at small sizes. Accented forms and Cyrillic `а` share the change. Select **Alphabet** to compare `boat` with `boot` and `coat` with `coot`.

Version 1.98 gives `Дд` a sweeping left leg and shorter feet, keeps the handwritten loop of italic `д` and curves the arms of `Жж` into the centre stem. Select **Cyrillic** to see the Ukrainian alphabet and code sample alongside sentences in Ukrainian, Belarusian, Bulgarian, Serbian, Macedonian and Russian.

Version 1.97 brings Cadmus's softly squared curves to Cyrillic. The upturned stroke on `б` and rounded ends of `З` distinguish them from `6` and `3`. Try Italic to see the language-specific letterforms in context.

Version 1.96 gives `ß` a level middle stroke with softly squared corners. The hook of `f` now reaches the height of `h` and `l`, while `ḟ` keeps a shorter hook to leave room for the dot.

Version 1.95 redraws `ß` and `ẞ`, gives umlauts the squared dots of `i`, and pairs `« »` and `‹ ›` with Cadmus's angular operators. The strokes in `Łł` and `Øø` follow the Cadmus base letters. Accents on tall stems such as `ĺ` and `ĥ` have extra clearance. Select **Languages** for samples in 13 languages or try your own text under **Custom**.

The Cadmus web fonts now include more Latin letters, phonetic symbols, modifier letters and currency signs from the desktop family. Precomposed accents such as `é` and their equivalent base letters with combining marks occupy one cell.

Version 1.94 gives `G` the short, rounded foot of `a` and `m` the rounded entry of `n`. The straight stems and flatter curves of `B` and `P` help distinguish them from the original undotted `8`. Compare `Ga`, `8BPR` and `nm` in **Alphabet**.

Version 1.93 gives `%` two smaller loops and a continuous slash. With ligatures enabled, `__` and `___` use the same narrow gaps as `--` and `---`. A single underscore and runs of four or more keep their usual spacing. See **Operators** for `__init__` and **Numbers** for percentages.

Version 1.92 gives `!=` and `!==` a rounded slash sized to the two or three bars it crosses. Starting at `!===`, the exclamation mark and each equals sign appear separately. The `@` now shares the curved sides of `q` and `p` and the rounded foot of `a`.

Version 1.91 gives `Q` a short descending tail, `0` a softly squared dot and `S` and `s` flatter curves with open ends. Compare `0OQ` and `$5Ss` in **Alphabet**. With ligatures enabled, `==` has two long bars, `===` has three and `!==` adds a slash to the three bars. The dashes in `--` and `---` lengthen toward each other. Runs of four or more equals signs or hyphens display as separate characters. Arrows retain their continuous lines. Select **Operators** to compare the runs.

Version 1.9 gives `i` and `j` softly squared dots, reshapes the bowls of `&`, and centers `~` on the same axis as `=`. The bars of `==`, `===`, `!=` and `!==` now join smoothly. The two short vertical strokes of `$` extend into its curves to distinguish it from `S` at small sizes. Compare `$50`, `S50` and `550` in **Numbers**.

Version 1.8 gives `?` a squared top and a short diagonal bend. The punctuation in `?!.,:;` shares a softly squared dot. The six-spoke `*` sits on the same axis as `+` and `=`, with separate positioning in `/*` and `*/`. Braces and parentheses follow the height of the square brackets. Select **Operators** in the comparison to see the new shapes in code.

Version 1.7 rounds the outer tips of code arrows and brings the two bars of `=>`, `==>` and `<=>` closer together. The same treatment applies to left-facing arrows, extended arrows and the horizontal Unicode arrows listed below. The diagonal ends stay flat. Comparisons such as `>` and `>=` retain their shapes.

Version 1.6 gives `2` a straight diagonal, `3` flat horizontal strokes and `5` a squared lower curve. The new `6` and `9` share a rounded rectangular bowl, and `8` has a slightly larger lower loop. The footed `1`, open `4` and `7` have flatter stroke ends. The dotted `0` and the 600-unit pitch are unchanged.

Version 1.5 introduces a single-storey `a`, square bowls with rounded corners, and taller stems on `b d h k l`. The capitals, digits, brackets and punctuation have softer stroke ends. The cell width, `@`, comparisons and arrows retain their 1.4 designs.

Version 1.4 applies the compact arrowhead from the JetBrains Mono-inspired `=>` to short, long, reversed and two-way code arrows. Single, double and wavy shafts keep their distinct meanings. The common horizontal Unicode arrows `← → ↔ ⇐ ⇒ ⇔` and their long forms share the same angle and flat terminals. Comparisons and bit shifts keep their own shapes.

Version 1.1 gives `<=` and `>=` narrower ligatures with sloping lower bars inspired by JetBrains Mono. Both keep their original two-cell advance. Standalone `≤` and `≥` and the unligated characters are unchanged.

The custom `@` uses a squared outline, an open tail and a single-storey bowl. The stroke grows more slowly than the other letters across weights to preserve the inner opening. Both square brackets have curved corners and flat terminals. The dotted zero, footed one, open four, hooked lowercase L and several other letters use Iosevka's alternate outlines by default. Printable ASCII advances 600 units in a 1000-unit em. The source's combining marks, wide symbols and OpenType features are retained.

## GitHub Actions

[Build Cadmus](.github/workflows/build.yml) runs on pushes, pull requests and manual dispatch. It verifies the upstream archive's SHA-256 digest, builds the desktop and web fonts, and runs both test scripts. The run produces two downloadable artifacts.

- `Cadmus.zip` contains the eight installable fonts, license, instructions and offline comparison.
- `cadmus-comparison` contains just the static site for hosting.

## GitHub Pages

In the repository's [Settings → Pages](https://github.com/erotourtes/cadmus/settings/pages), set **Build and deployment → Source** to **GitHub Actions**. Push to `main` or run **Actions → Build Cadmus → Run workflow** on `main` to publish the comparison at [erotourtes.github.io/cadmus/](https://erotourtes.github.io/cadmus/).

After the build and tests pass, the deploy job publishes only the generated `docs/` folder. Only this job has Pages and identity token write permissions. Pull requests and other branches run the build without deploying.

## Rebuild

Extract [PkgTTC-Iosevka-33.3.1.zip](https://github.com/be5invis/Iosevka/releases/download/v33.3.1/PkgTTC-Iosevka-33.3.1.zip) with `Iosevka-Regular.ttc`, `Iosevka-Medium.ttc`, `Iosevka-SemiBold.ttc` and `Iosevka-Bold.ttc` in the same folder. The script uses the face indices and glyph names from that version. Set `source_dir` below to that folder. Tests require HarfBuzz's `hb-shape` on your path.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
source_dir="$HOME/.local/share/fonts/PkgTTC-Iosevka-33.3.1"
.venv/bin/python build.py --source "$source_dir"
.venv/bin/python check_arrows.py
.venv/bin/python build_webfonts.py --source "$source_dir"
.venv/bin/python check_site.py
```

Use `--weight Regular` for just the Regular and Italic pair. Use `--output` to write the fonts to another directory.

The checks cover the eight desktop fonts, all sixteen website faces, and Cadmus's accented letters, punctuation, arrowheads, cell widths, comparison and shift operators and rendering with contextual alternates disabled. They compare precomposed and decomposed Latin and Cyrillic text, verify localized Bulgarian, Serbian and Macedonian forms and check coverage of the Languages and Cyrillic samples in all four families. Commit the regenerated WOFF2s after changing the design so the static comparison stays current.

## License

Iosevka is copyright 2015–2025 Renzhi Li (Belleve Invis). Cadmus is a modified family distributed under the [SIL Open Font License 1.1](LICENSE.md). Include the license when redistributing the fonts.

The comparison ships with unmodified WOFF2 files from [JetBrains Mono 2.304](https://github.com/JetBrains/JetBrainsMono/tree/v2.304/fonts/webfonts) and [Hack 3.003](https://github.com/source-foundry/Hack/tree/v3.003/build/web/fonts). Keep the [font licenses](docs/licenses/) with the site.
