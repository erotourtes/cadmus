# Install Cadmus

1. Sign in to GitHub and open [Build Cadmus](https://github.com/erotourtes/cadmus/actions/workflows/build.yml?query=branch%3Amain).
2. Select the latest successful run on `main` and download **Cadmus.zip** under **Artifacts**.
3. Extract the ZIP and install the eight `.ttf` files in `fonts/` with your system font manager.
4. Restart your editor and select **Cadmus**.

You can also [try Cadmus online](https://erotourtes.github.io/cadmus/) or open `docs/index.html` in the extracted folder to compare fonts offline.

## Linux

To install the fonts for your account from the command line, run these commands in the extracted folder.

```sh
install -d "$HOME/.local/share/fonts/Cadmus"
install -m 644 fonts/Cadmus-*.ttf "$HOME/.local/share/fonts/Cadmus/"
fc-cache -f "$HOME/.local/share/fonts/Cadmus"
```

## Visual Studio Code

Try Regular at 16 px with a 24 px line height. Merge these settings into `settings.json`.

```json
{
  "editor.fontFamily": "'Cadmus', monospace",
  "editor.fontSize": 16,
  "editor.lineHeight": 24,
  "editor.fontLigatures": true
}
```

Set `editor.fontLigatures` to `false` for separate characters. In other editors, look for OpenType contextual alternates (`calt`).
