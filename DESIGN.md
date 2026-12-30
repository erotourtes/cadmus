# Cadmus design guide

Cadmus uses softly squared curves, open counters and short, rounded stroke endings. At editor sizes, look for the small details that distinguish letters with the same basic shape.

Use the [live comparison](https://erotourtes.github.io/cadmus/) or open `docs/index.html` offline. Start at 16 px, then try a smaller size, Bold and Italic. **Custom** lets you compare the same code in all four families.

## Spacing

Printable ASCII occupies 600 units in a 1,000-unit em. At 16 px, each cell is 9.6 px wide. Operators keep one cell per character when ligatures are enabled. Combining marks take no additional space, so `é` and an `e` with a combining acute accent occupy the same width.

The character count above each sample estimates how many cells fit across the full browser window, excluding editor gutters and sidebars from the calculation. Hover over the count or focus it to see the cell width and the capacity of that pane.

The lowercase `x` is 536 units tall. The default line height is 1.30 em in applications that use the font’s line metrics. At 16 px that works out to about 21 px per line. Editors can override this setting.

Use **U** and **S** to toggle underline and strikethrough independently on any sample. Try `dev_name@git.example` in **Operators** to compare how the line passes beneath `_`, `@` and `g`. Cadmus places the top of the underline 165 units below the baseline. The 50-unit stroke clears both `_` and `@` and ends level with the bottom of `g`. The comparison page requests the font’s underline position and thickness. Applications that place the line closer to the baseline may leave a gap under `@`.

## Letters and numbers

The **Alphabet** and **Numbers** samples put similar shapes next to one another.

| Compare | What to look for |
| --- | --- |
| `boat boot`, `coat coot`, `paq`, `a0o` | The single-storey `a` shares its bowl with `p` and `q`. A short outward foot and a vertical stroke inside the bowl distinguish `a` from `o`. The stroke keeps the width and rounded corners of the straight apostrophe. |
| `0OQ`, `1Il` | A softly squared dot marks zero. The tail of `Q` drops below the baseline. The foot of `1` and the hook of `l` distinguish the vertical strokes. |
| `8BPR` | The lower loop of `8` is slightly larger. The straight left stems of `B`, `P` and `R` keep their bowls distinct from the digit. |
| `$5Ss` | Short vertical strokes enter the curves of `$`. The flat top of `5` and the open ends of `S` give each a different silhouette. |
| `Gd`, `nm`, `fh` | `G` and `d` share a compact foot. The entry of `m` follows `n`, and the hook of `f` reaches the height of `h`. |

## Accents and Cyrillic

**Languages** shows accented Latin letters in context. Umlaut dots follow the dot on `i`. The middle stroke of `ß` stays level through the turn. Tall letters leave extra room for accents, including the shorter hook on `ḟ`. The strokes in `Łł` and `Øø` follow the base letters.

**Cyrillic** starts with the Ukrainian alphabet and includes Ukrainian, Belarusian, Bulgarian, Serbian, Macedonian and Russian text. Compare `б6` and `З3` at small sizes. The upturn on `б` and the rounded ends of `З` distinguish them from the digits. Cyrillic `а` shares the foot and inner stroke of Latin `a`. The short feet of `Дд` and curved joins of `Жж` leave room around the central strokes.

Switch to Italic to see the loop of `д`. Language tags in the samples activate localized Bulgarian, Serbian and Macedonian forms where available.

## Punctuation and operators

The dots in `?!.,:;` share the softly squared corners of the dot on `i`. They are slightly larger to make punctuation easier to spot in expressions such as `data?.cost ?? 1.05`. The six-spoke asterisk sits on the same axis as `+` and `=` and shifts vertically in `/*` and `*/`. Braces and parentheses follow the height of the square brackets. The open tail of `@` leaves space inside its bowl, even in Bold. The slash in `%` stays continuous.

In **Operators**, toggle **Ligatures** to compare the original characters with their contextual forms.

| Sample | With ligatures enabled |
| --- | --- |
| `->`, `-->`, `=>`, `==>`, `<=>`, `~>` | Straight, double and wavy shafts share a compact arrowhead with a rounded outer tip and flat ends. Horizontal Unicode arrows use the same angle. |
| `<`, `>`, `<=`, `>=`, `<<`, `>>` | Comparisons and shifts keep angular tips. The sloping lower bar in `<=` and `>=` follows the angle above it. |
| `=`, `==`, `===`, `!=`, `!==` | Two equals signs make two long bars, three make three bars. The slash in each inequality is centered over the bars. Four or more equals signs and `!===` stay separate. |
| `--`, `+++`, `__init__`, `###` | Pairs and triples of hyphens, plus signs and underscores have narrow gaps. Longer runs and repeated hashes retain their normal spacing. |
| `:=`, `::=`, `=:`, `=:=` | Each dot lines up with one of the equals strokes. |
| `\|>`, `<\|`, `</>` | Pipe ends are rounded, with space between the bar and angle. Tag delimiters leave a gap on each side of the slash. |

See the [build guide](BUILDING.md) for instructions on testing changes to the fonts.
