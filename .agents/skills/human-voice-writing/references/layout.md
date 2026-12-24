# Layout: alignment, direction, numbers and figures in Word and PowerPoint

Read this before building or editing any .docx or .pptx. The rules go by the role of each piece of text, so they hold for an article, a thesis, a proposal or slides, in Persian or English.

## Which rule wins

1. What the user asks for in this task
2. The template or author guide of the journal or university
3. What the file already does consistently
4. The defaults below

When a venue differs, write its wishes in a small profile file for that project. Do not edit this skill for one venue:

```json
{"fa": {"caption": "start", "title": "center"}, "first_line_indent": 0, "reference_hanging_cm": 1.0}
```

Values: `start` (right in Persian, left in English), `center`, `justify`, `end`. Roles: title, heading, body, caption, note, reference, footnote, cell, slide_title, slide_body.

## Defaults

| Text | Persian | English |
|---|---|---|
| Title of the work, chapter title | centred, no indent | centred, no indent |
| Headings | right | left |
| Body | justified, the same first-line indent everywhere | same |
| Table and figure captions | centred | left |
| Notes and source lines | right | left |
| References | right-to-left, justified, hanging | left-to-right, left, hanging |
| Footnotes | Persian ones right, Latin equivalents left | left |
| Table header, numbers, short entries | centred | centred |
| Row labels, long text in cells | right | left |
| Whole table and figure | centred on the page | same |

Persian tables run right to left: the first column is on the right.

**APA 7.** Strict student or manuscript APA asks for body text aligned left, not justified, half-inch first-line and hanging indents (1.27 cm), double spacing, level 1 headings centred and bold, level 2 and 3 at the margin, table number in bold with the title in italics on the next line, both at the left above the table, and "Note." under it. Use it with `{"en": {"body": "start"}, "first_line_indent": 1.27}` when the venue wants strict APA. A Persian venue that says "APA" nearly always means citations and references; page layout then follows its own guide.

**Footnotes.** Real Word footnotes, never typed numbers. In Persian text the first mention of a foreign name or term has its Latin form in a footnote, set left-to-right. The mark comes after the word and before the full stop in Persian.

## Persian traps in Word

- In a right-to-left paragraph Word reads alignment mirrored: `w:jc="left"` puts text on the right and `right` puts it on the left. In python-docx use `LEFT` for Persian headings and notes, never `RIGHT`. PowerPoint does not mirror: there `algn="r"` is the right.
- Direction has two levels. `w:bidi` on the paragraph is not enough; each run needs `w:rtl`, and Latin pieces must not have it. A bracket, full stop or comma left in a Latin run flips or jumps to the wrong side. Example of right marking: Persian `(` | Latin `Hair et al., 2019` | Persian `)`.
- Do not repair brackets by typing them backwards or by adding spaces. It looks right on one machine and breaks on the next.
- Never line text up with spaces, tabs or empty paragraphs. Use indents and spacing.

## Numbers

| | Persian text and tables | English text and tables |
|---|---|---|
| Decimal | ۰٫۴۵ (U+066B) | 0.45 |
| Thousands | ۱٬۲۳۴ (U+066C) | 1,234 |
| Negative | minus on the left: −۰٫۱۲ | −0.12 |

- One table uses one digit style. Years and symbols inside a Latin citation keep Latin digits: (Hair, 2019), p = 0.016.
- ۰/۴۵ becomes ۰٫۴۵. A slash with another whole part (۳/۲۱) may be a fraction or a date; the tool reports it and you decide from the source.
- A minus or < before a Persian number is held in place by an invisible mark. Do not strip these marks (`--strip-bidi` of the cleaner would).
- Numbers in a cell stay whole. Never split one number over two runs.

## Slides

Slide 1: title and subtitle centred. Other slide titles: all the same. Long text over a wide box is justified; short points start at the right in Persian. Text centred inside a card or diagram stays centred. Boxes that belong together share an exact edge. Set the Persian font for `a:cs` as well as `a:latin`.

## Figures

Blur has three causes: too few pixels for the printed size, Word shrinking pictures on save, and enlarging a small picture. Handle all three:

1. Draw at the final width (15 to 16 cm for a page, about 8 cm for one column) with text of at least 8 pt, so nothing is scaled in Word.
2. Embed the vector version with a 600 dpi PNG behind it for old Office versions. The vector stays sharp at any zoom and in the PDF.
3. Never use JPEG, a screenshot, or `dpi=100` output for a chart or diagram. A photo or scan needs 300 ppi at its printed size. Enlarging pixels adds no detail: ask for the original or redraw.
4. Deliver the editable SVG (live text) as a separate file too.

```bash
python scripts/figure_hq.py make  fig.svg --width-cm 15 --out figures/
python scripts/figure_hq.py embed paper.docx --out paper2.docx "figures/fig.png=figures/fig.embed.svg"
```

`make` needs Chromium and poppler. Where they are missing, for matplotlib save twice with `svg.fonttype` set to `none` (editable) and `path` (to embed), plus a PNG at `dpi=600`. PDF from Word: "Standard", not "Minimum size".

## Run on every Word or PowerPoint file before delivery

```bash
python scripts/layout_check.py file.docx --marks --fix file_final.docx [--profile venue.json]
```

It repairs what is safe and lists what needs a decision. It stops if any word or value would change, and a second run on its own output finds nothing to do. Use `--keep heading,caption` to leave a role alone. On a file the user did not ask to restyle, run it without `--fix` and report. Leave out `--marks` if the digits must stay as typed.

Then convert to PDF, look at every page as an image and check: both edges of the text, headings on the right side, brackets and full stops next to Latin words, minus signs and decimals in tables, footnotes, figures at 200% zoom. LibreOffice and Word can place mixed text differently, so say that the check was made in LibreOffice when Word was not available.
