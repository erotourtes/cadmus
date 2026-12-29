# Cadmus

Cadmus is a monospaced programming font based on [Iosevka Term Extended](https://github.com/be5invis/Iosevka/releases/tag/v33.3.1). It combines softly squared letterforms, a dotted zero and optional code ligatures. Regular, Medium, SemiBold and Bold each have a matching italic.

**[Try Cadmus in your browser](https://erotourtes.github.io/cadmus/)** alongside Iosevka, JetBrains Mono and Hack. Select **Custom** to paste your own code. Your text stays in the browser.

[Design guide](DESIGN.md) · [Build and test](BUILDING.md)

## Install

Sign in to GitHub and open [Build Cadmus](https://github.com/erotourtes/cadmus/actions/workflows/build.yml?query=branch%3Amain). Select the latest successful run on `main` and download `Cadmus.zip` under **Artifacts**.

Extract the ZIP and install the eight `.ttf` files in `fonts/`. Restart your editor and select **Cadmus**. To compare fonts offline, open `docs/index.html` from the extracted folder.

<details>
<summary>Linux installation commands</summary>

Run these from the extracted folder.

```sh
install -d "$HOME/.local/share/fonts/Cadmus"
install -m 644 fonts/Cadmus-*.ttf "$HOME/.local/share/fonts/Cadmus/"
fc-cache -f "$HOME/.local/share/fonts/Cadmus"
```

</details>

## Editor settings

Try Regular at 16 px with a 24 px line height. For VS Code, merge these settings into `settings.json`.

```json
{
  "editor.fontFamily": "'Cadmus', monospace",
  "editor.fontSize": 16,
  "editor.lineHeight": 24,
  "editor.fontLigatures": true
}
```

Set `editor.fontLigatures` to `false` for separate characters. In other editors, look for OpenType contextual alternates (`calt`).

## License

Cadmus is distributed under the [SIL Open Font License 1.1](LICENSE.md). Iosevka © 2015–2025 Renzhi Li (Belleve Invis). Include the license when redistributing the fonts. Keep the [font licenses](docs/licenses/) with the comparison site.
