# Building Cadmus

For prebuilt fonts, see the [installation instructions](INSTALL.md). Run the commands below from the root of a Cadmus source checkout.

## Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) to manage Python and the build dependencies.
- HarfBuzz's `hb-shape` on your path. On Ubuntu, install `libharfbuzz-bin`.
- [PkgTTC-Iosevka-33.3.1.zip](https://github.com/be5invis/Iosevka/releases/download/v33.3.1/PkgTTC-Iosevka-33.3.1.zip). The build uses face indices and internal glyph names specific to this version.

Extract `Iosevka-Regular.ttc`, `Iosevka-Medium.ttc`, `Iosevka-SemiBold.ttc` and `Iosevka-Bold.ttc` into one directory. Set `source_dir` to that directory.

## Build and test

The first `uv run` finds or installs Python 3.12 from `.python-version`, creates `.venv` and installs the dependencies in `uv.lock`. The same commands run in GitHub Actions.

```sh
source_dir="$HOME/.local/share/fonts/PkgTTC-Iosevka-33.3.1"
uv run --locked build.py --source "$source_dir"
uv run --locked check_arrows.py
uv run --locked build_webfonts.py --source "$source_dir"
uv run --locked check_site.py
```

When changing dependencies, update `pyproject.toml`, run `uv lock` and commit both files. The `--locked` flag prevents builds from silently changing the lockfile.

The desktop build writes eight TrueType files to `fonts/`. For a quick preview, add `--weight Regular` to the `build.py` command to build just Regular and Italic. Use `--output` to change the destination. The full checks expect all eight styles in `fonts/`.

The tests check character widths, accented letters, localized Cyrillic forms, punctuation, arrows and operators, including rendering with ligatures disabled. The site checks cover all sixteen web faces and verify that the **Languages** and **Cyrillic** samples have glyphs in each family.

## Preview the comparison

Open `docs/index.html` locally. The entire site lives in `docs/`. After changing the design, regenerate and commit the WOFF2 files in `docs/assets/` so the offline comparison stays current.

Cadmus and Iosevka use web subsets covering Latin, Greek, Cyrillic and selected symbols. Other characters may use browser fallback. The comparison uses Iosevka's original width. It also includes unmodified web fonts from [JetBrains Mono 2.304](https://github.com/JetBrains/JetBrainsMono/tree/v2.304/fonts/webfonts) and [Hack 3.003](https://github.com/source-foundry/Hack/tree/v3.003/build/web/fonts). Keep [their licenses](docs/licenses/) with the site and include the [Cadmus license](LICENSE.md) when redistributing the font.

## README specimen

After changing the glyphs in the specimen, rebuild the web fonts and open `scripts/specimen.html` in Chromium. Capture the 960 × 296 px viewport at a device pixel ratio of 2. Save the 1920 × 592 px screenshot as `docs/assets/cadmus-specimen.png`.

## GitHub Actions and Pages

The **Build Cadmus** workflow in `.github/workflows/build.yml` runs on pushes, pull requests and manual dispatch. It verifies the upstream archive's SHA-256 digest, builds the fonts and runs both test scripts.

| Artifact | Contents |
| --- | --- |
| `Cadmus.zip` | Eight installable fonts, license, guides and offline comparison |
| `cadmus-comparison` | Standalone static site |

The deployment job publishes `docs/` to [GitHub Pages](https://erotourtes.github.io/cadmus/) after a successful push or manual run on `main`. Pull requests and other branches only build and test. Only the deployment job has Pages and identity token write permissions.

To set up Pages in a fork, open **Settings → Pages** and choose **GitHub Actions** as the deployment source.
