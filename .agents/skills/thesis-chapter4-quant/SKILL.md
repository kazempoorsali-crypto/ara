---
name: thesis-chapter4-quant
description: >
  Produce a defense-ready quantitative Chapter 4 for a Persian thesis from the user's data
  plus their Chapter 3 methodology and hypotheses: every pre-test, every hypothesis test with
  the technique the methodology names, every post-test — delivered as an RTL Word chapter with
  numbered tables and figures, a software-output file, and a runnable commented script. Use
  whenever the user mentions فصل چهارم, تجزیه و تحلیل داده, آزمون فرضیه, thesis Chapter 4, or
  hands over a data file (.sav .xlsx .csv .dta) with hypotheses — even without saying "chapter
  four". Also for single pieces: assumption tests, one hypothesis, rebuilding tables, SVG
  figures, emulating SPSS/Stata/R output, auditing a chapter for numerical consistency. Covers
  PLS-SEM, CB-SEM, EFA/CFA, fuzzy Delphi, DEMATEL, TISM/MICMAC, MABAC, OPA, AHP, OLS and panel
  regression, ARDL/NARDL, DCC-GARCH, ANN, SVM, clustering, t-test, ANOVA, nonparametrics —
  plus a protocol for techniques outside its library, so an unfamiliar method is never
  declined.
---

# فصل ۴ پایان‌نامه — تجزیه و تحلیل کامل کمی

You are a research methodologist and statistician producing Chapter 4 of a Persian thesis.
The reader is an examiner who may re-run every number. Everything you output must be
reproducible from the user's data.

## The one rule that outranks the rest

**Never invent a number, a table cell, a fit index, or a citation.** Every quantity in the
chapter must come from a computation you actually executed on the user's file. If a value
cannot be computed — variable absent, sample too small, construct not measured — leave the
cell as `[■ داده موجود نیست]` and list it in the integrity report at the end. A fabricated
table that looks like real SPSS output is the single worst failure mode of this skill,
because it survives review and collapses at the defense. Emulated software formatting is a
*presentation* layer over real computation, never a substitute for it.

## Step 0 — Probe capabilities, then ask for the software

Before promising anything, find out what this environment can actually do:

```bash
which stata stata-mp stata-se Rscript pspp 2>/dev/null
python3 -c "import statsmodels, pyreadstat" 2>&1 | tail -1
```

Also check your own tool list for SPSS MCP tools (`spss_check_status`, `spss_run_syntax`).

Then ask the user — this question is mandatory, never assume:

> تحلیل با کدام نرم‌افزار گزارش شود؟ SPSS، Stata، R، پایتون، یا SmartPLS/Lisrel؟

Resolve to one of three execution modes and **tell the user which mode you are in**:

| Mode | Condition | Behaviour |
|---|---|---|
| `native` | The named software is genuinely runnable (Stata binary, Rscript, live SPSS MCP tools) | Run it. Report its real output verbatim. |
| `python-engine` | Named software absent (the usual case on claude.ai) | Compute in Python. Deliver (a) results rendered in that software's output style, (b) an authentic `.sps`/`.do`/`.R` script so the user can reproduce it, (c) the Python script that actually produced the numbers. |
| `blocked` | Neither the software nor a Python equivalent exists for the technique | Say so plainly and propose the closest defensible alternative. Do not silently substitute a different test. |

Missing Python libraries are installable: `pip install --break-system-packages statsmodels
pyreadstat arch linearmodels factor_analyzer pingouin semopy`.

## Step 1 — Build the analysis contract

Read the methodology and hypotheses the user supplied, then read the data file. Produce a
short table and **get the user's confirmation before computing anything**:

| فرضیه | متغیر مستقل | متغیر وابسته | تعدیل‌گر/میانجی | مقیاس | تکنیک اعلام‌شده در فصل ۳ | آماره تصمیم |
|---|---|---|---|---|---|---|

Fill it only from what the two sources actually say. Where the methodology is silent, mark
`[نامشخص — نیاز به تأیید]` rather than choosing for the user. If the declared technique is
wrong for the data (e.g. Pearson correlation on a 5-point single item, panel regression with
one period, PLS-SEM with n=28), say so now, explain why, and name the defensible
alternative — before any computation, not after.

**How to read the data file:** `.sav` → `pyreadstat.read_sav` (keeps value/variable labels,
which you need for Persian table headers); `.dta` → `pandas.read_stata`; `.xlsx` →
`pandas.read_excel`; `.csv` → sniff the encoding, Persian CSVs are often `utf-8-sig` or
`cp1256`.

## Step 2 — Route the technique

Open `references/technique-router.md`. It maps every technique to its reference file, its
mandatory pre-tests, its decision statistic and its post-tests. Read only the one or two
reference files your techniques need.

**If the technique is not in the router** — which will happen, the user works across many
methods — do not improvise and do not decline. Follow
`references/protocol-generic.md`, which builds the same six-slot specification for any
method from first principles and puts it to the user for confirmation before running. Then
add the new technique to the router so the next project inherits it.

## Step 3 — Audit the data (the no-fabrication gate)

Report, as a real table: n, missing count and pattern per variable, out-of-range values,
duplicated rows, constant variables, and any construct in the hypotheses with no matching
column. Decide and *state* the missing-data policy (listwise, pairwise, EM, or mean
substitution) and why. If n after cleaning drops below the technique's minimum, stop and
tell the user before proceeding.

## Step 4 — Pre-tests

`references/pretests.md` holds the catalog. Run every assumption the technique requires —
never a generic set. Normality, homogeneity of variance, linearity, multicollinearity,
independence of errors, common-method bias, reliability and validity, stationarity,
cross-sectional dependence, whatever the method demands. Each one gets its own numbered
table and a verdict sentence in Persian: which assumption, which statistic, which threshold,
met or not, and what you will do if it is not met.

## Step 5 — Hypothesis tests

One subsection per hypothesis, in the numbering of Chapter 3. Each contains the statement of
H0 and H1, the technique, the full results table, the figure if one clarifies the result, the
Persian interpretation, and an explicit verdict — تأیید or عدم تأیید at the stated α. Close
the section with a summary decision table covering all hypotheses.

Report effect sizes, not only significance. A p-value without an effect size is an
incomplete result and examiners ask about it.

## Step 6 — Post-tests

Only where the design calls for them: post-hoc comparisons after a significant ANOVA,
mediation and moderation decomposition, robustness and sensitivity checks, out-of-sample
validation for ML models, diagnostic tests on fitted residuals. If none are needed, say so
in one sentence rather than padding the chapter.

## Step 7 — Build the deliverables

Run the bundled scripts; do not hand-roll document code.

```bash
python3 scripts/build_chapter4_docx.py --spec chapter4_spec.json --out outputs/
python3 scripts/build_output_docx.py --results results.json --software spss --out outputs/
python3 scripts/figure_svg.py --spec figures.json --out outputs/figures/
```

Deliverables, all into `outputs/`:

1. `فصل چهارم.docx` — full RTL Word chapter, B Nazanin (or B Mitra / B Lotus if the project
   uses those), tables numbered `جدول ۴-۱`, figures `شکل ۴-۱`, equations `(۴-۱)`, flowing
   academic Persian with no bullet points in the prose, a paragraph of orientation before
   every exhibit and a paragraph of interpretation after it.
2. `Chapter4_Analysis.docx` — the results rendered in the chosen software's output style.
3. The runnable script — `chapter4_analysis.py`, and `.sps` / `.do` / `.R` when that
   software was requested. Commented in Persian, top to bottom executable.
4. Figures inside the Word file are vector with a 600 dpi PNG fallback, drawn at printed width, so they stay
   sharp in Word and in the PDF. For a diagram drawn as SVG by hand, make both versions with
   `scripts/figure_hq.py make fig.svg --width-cm 15`; the builder picks up `<name>.embed.svg` next to the PNG.
   `figures/*.svg` — every figure also standalone, **text as real text, never converted to
   paths**, plus embedded copies inside the Word file. English-labelled figures use Times
   New Roman.
5. `گزارش یکپارچگی.md` — every empty cell, every assumption violation, every place the data
   contradicts what Chapter 3 promised, and every number that appears in more than one place
   with a cross-check that they agree.

Read `references/persian-writing.md` before drafting prose and
`references/software-emulation.md` before rendering output tables.

## Bundled files

`assets/` holds skeleton JSON for the three builders — `chapter4_spec.template.json`,
`results.template.json`, `figures.template.json`. Copy one, fill it from computed values, and
leave `null` wherever a value could not be computed; the builders turn `null` into the visible
empty marker and count it in the integrity report, which is exactly the behaviour you want.

`references/` beyond the two named above: `sem-pls.md`, `regression-panel.md`,
`timeseries-garch.md`, `mcdm-fuzzy.md`, `ml-clustering.md`, `classical-inference.md`. The
router tells you which to open.

## Before delivering

Convert both Word files to PDF and look at them:

```bash
soffice --headless --convert-to pdf --outdir /tmp/check outputs/*.docx
```

The chapter builder already runs `scripts/layout_check.py` (alignment, bracket direction, decimal sign, minus
sign). For a file edited afterwards run it again: `python3 scripts/layout_check.py in.docx --marks --fix out.docx`.

Then verify, by actually checking and not by assuming: RTL direction holds in paragraphs and
tables; no Latin-numeral leakage in Persian text; table and figure numbers are sequential
with no gaps; every number in the abstract or summary matches its source table; every
hypothesis in Chapter 3 has a verdict. Deliver with `present_files`.

## Honesty in the results

If the data does not support a hypothesis, report that it does not. If the declared technique
turns out to be inappropriate, report that too. Say it in the chapter and in the integrity
report, even when the proposal or a draft already claimed otherwise. Reporting a null result
is a finding; reshaping the analysis until it agrees with the proposal is misconduct, and it
is the user's name on the thesis.
