# Software output: execute when possible, emulate faithfully when not

## First, probe — never assume

```bash
which stata stata-mp stata-se Rscript pspp 2>/dev/null
```

And check your own tool list for `spss_check_status` / `spss_run_syntax`. On claude.ai these
are normally absent: the installed `stata`, `spss-analyst` and `spss-mcp-guard` skills are
syntax and convention references, not execution engines. Having those skills available does
not mean the software is installed. Verify, then tell the user which mode you are in.

If Stata or Rscript is present, run it and paste its real output. If SPSS MCP tools are live,
follow `spss-analyst`'s defensive workflow: `spss_check_status`, then read metadata, then a
smoke test (`DESCRIPTIVES` or `FREQUENCIES`), then the real procedure.

## The emulation contract

When the software is absent, the numbers still come from real computation in Python on the
user's file. Emulation governs only layout: column names, row order, the labels the software
would print, and the rounding it would apply. Three things must always accompany an emulated
table:

1. The authentic syntax file (`.sps`, `.do`, `.R`) that reproduces the analysis in that
   software, so the user can verify independently.
2. The Python script that actually produced the numbers.
3. A line in the integrity report stating that output was rendered in the named software's
   style from Python computation, with the library and version used.

Never claim or imply the software was run when it was not. Do not fabricate version banners,
license headers, timestamps or file paths that suggest a genuine session.

## SPSS Viewer style

SPSS tables carry a caption above, a boxed header row, and specific label wording. Reproduce
these conventions, respecting SPSS's own rounding (3 decimals for statistics, 3 for
significance, `.000` displayed when p<0.0005).

Independent-samples t-test appears as two stacked tables — Group Statistics (N, Mean, Std.
Deviation, Std. Error Mean per group) then Independent Samples Test with Levene's Test for
Equality of Variances (F, Sig.) beside t-test for Equality of Means (t, df, Sig. 2-tailed,
Mean Difference, Std. Error Difference, 95% CI Lower and Upper), on two rows labelled *Equal
variances assumed* and *Equal variances not assumed*.

Regression appears as four tables in this order: Model Summary (R, R Square, Adjusted R
Square, Std. Error of the Estimate, Durbin-Watson), ANOVA (Sum of Squares, df, Mean Square,
F, Sig. over Regression/Residual/Total), Coefficients (Unstandardized B and Std. Error,
Standardized Beta, t, Sig., Collinearity Tolerance and VIF), and Residuals Statistics.

One-way ANOVA appears as Descriptives, Test of Homogeneity of Variances (Levene Statistic,
df1, df2, Sig.), ANOVA (Between Groups / Within Groups / Total), then Post Hoc Tests with
Multiple Comparisons and Homogeneous Subsets.

Common SPSS footnotes to reproduce where they apply: `a. Dependent Variable: …`,
`b. Predictors: (Constant), …`, `*. The mean difference is significant at the 0.05 level.`,
`a. Lilliefors Significance Correction`.

Write the syntax in the conventions of the `spss-analyst` skill: keywords uppercase, every
command ends with a period, subcommands begin with `/`, strings in single quotes, comments
begin with `*`.

## Stata console style

Stata prints monospaced fixed-width output. Reproduce the regression table exactly: the
top-right block with `Number of obs`, `F(df1, df2)`, `Prob > F`, `R-squared`,
`Adj R-squared`, `Root MSE`; then the coefficient table with columns `Coef.` (or
`Coefficient` in recent versions), `Std. err.`, `t`, `P>|t|` and `[95% conf. interval]`,
separated by the `-----+-----` rule with the dependent variable named in the stub head.

Preserve the command echo line beginning with `. ` before each block, since that is how a
Stata log reads. Use a monospaced font in the Word file for these blocks — proportional
fonts destroy the column alignment and make the emulation obviously wrong.

Write the `.do` file with `version`, `clear all`, `set more off` at the top, Persian comments
after `*`, and `estimates store` / `esttab` if the user wants publication tables.

## R console style

R prints `Call:`, then `Residuals:` five-number summary, then `Coefficients:` with `Estimate`,
`Std. Error`, `t value`, `Pr(>|t|)` and significance stars, then the signif-codes legend, then
residual standard error, multiple and adjusted R-squared, and the F-statistic line. Reproduce
that order. Monospaced font again.

Write the `.R` script with `library()` calls at the top, `set.seed()` where anything is
stochastic, and Persian comments after `#`.

## SmartPLS and Lisrel

These produce report-style output rather than a console log. For PLS-SEM, present the
standard result tables — outer loadings, construct reliability and validity, discriminant
validity (HTMT and Fornell-Larcker), collinearity, path coefficients with bootstrap results
(original sample, sample mean, standard deviation, t, p), R², f², Q² — and the path diagram
as a figure. Compute with `semopy` or a PLS routine, and state in the integrity report which
was used, since PLS estimates differ slightly across implementations.

## Rounding and locale

Match each software's default rounding rather than Python's. In the Persian body text, numbers
use Persian digits and the Persian decimal separator; inside an emulated software block,
numbers stay in Latin digits with a decimal point, because that is what the software prints.
This mixture is correct and intentional — do not "fix" it in either direction.
