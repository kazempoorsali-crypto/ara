# Classical inference — t-tests, ANOVA family, nonparametric, association

## The decision path

Comparing two independent groups: normality per group and Levene both hold → independent t;
normality holds but variances differ → Welch t; normality fails → Mann-Whitney U. Two related
measures: normality of the difference → paired t, otherwise Wilcoxon signed-rank. Three or
more independent groups: assumptions hold → one-way ANOVA, variances differ → Welch ANOVA
with Games-Howell post-hoc, normality fails → Kruskal-Wallis with Dunn post-hoc. Three or
more related measures: repeated-measures ANOVA with Mauchly's sphericity test, otherwise
Friedman.

Choose from the test results, then report the path you took. A chapter that runs a t-test,
reports a significant Levene, and proceeds as if variances were equal has an error an examiner
can see in one glance at the table.

## Implementation

```python
from scipy import stats
import pingouin as pg
stats.shapiro(g1); stats.levene(g1, g2, center="mean")
stats.ttest_ind(g1, g2, equal_var=False)        # ولش
pg.ttest(g1, g2, correction="auto")             # همراه با اندازه اثر و توان
pg.anova(data=df, dv="score", between="group", detailed=True)
pg.welch_anova(data=df, dv="score", between="group")
pg.pairwise_tukey(data=df, dv="score", between="group")
pg.rm_anova(data=df, dv="score", within="time", subject="id", detailed=True)
pg.friedman(data=df, dv="score", within="time", subject="id")
```

`pingouin` is preferable to raw `scipy` here because it returns effect sizes and observed
power in the same object, and both belong in the reported table.

## Effect sizes — not optional

Cohen's d for two means, with the convention 0.2 small / 0.5 medium / 0.8 large; η² or ω² for
ANOVA, with 0.01 / 0.06 / 0.14; partial η² for factorial and repeated-measures designs;
Cramér's V for χ²; r = Z/√N for Mann-Whitney and Wilcoxon.

A significant p with a trivial effect size is a real and reportable outcome, especially with
large samples: with n=900 a difference of 0.06 scale points reaches p<0.05 and means nothing
practically. Say that plainly instead of presenting it as a strong finding.

## Post-hoc selection

Tukey HSD when variances are equal and group sizes are similar; Scheffé when comparisons are
complex or unplanned; Games-Howell when variances are unequal; Bonferroni for a small number
of planned comparisons; Dunn with Bonferroni adjustment after Kruskal-Wallis. Name the
procedure in the table caption, report every pairwise comparison with mean difference,
standard error, adjusted p and the CI, and mark which pairs differ.

Report post-hoc results even for non-significant pairs. A table showing only the significant
comparisons hides the shape of the result.

## χ² and association

Check expected frequencies before reporting: at least 80% of cells ≥5 and no cell below 1.
For a 2×2 table with a small expected count use Fisher's exact test; for larger tables collapse
categories with a stated rationale. Report χ², df, p, Cramér's V, and the standardized
residuals that show which cells drive the association — the residuals are what let the chapter
interpret the result rather than merely announce it.

## Correlation

Pearson requires interval data, linearity and bivariate normality. A five-point Likert single
item is ordinal, and Spearman is the defensible choice; a summed multi-item scale is commonly
treated as interval and Pearson is acceptable if that reasoning is stated. Report r, p, n and
the confidence interval, and present the correlation matrix with significance marked once, not
duplicated above and below the diagonal.

Partial correlation when a control variable is theoretically required: `pg.partial_corr`.

## Reporting conventions for the chapter

Every test gets: the hypothesis in words, H0 and H1 in statistical form, the assumption check
outcome, the test statistic with degrees of freedom, the exact p (three decimals, or `۰٫۰۰۱>`),
the effect size with its interpretation, and the explicit verdict at the stated α.

Report p as it is. `p = 0.049` and `p = 0.051` are practically identical evidence, and treating
the first as proof and the second as failure is a known weakness of threshold reporting —
mention the closeness rather than pretending the line is meaningful. Never write "approaching
significance" or "marginally significant"; state the value and let the reader see it.

One-tailed tests are legitimate only when the hypothesis in Chapter 3 was directional and
stated before the analysis. Switching to one-tailed after a two-tailed test failed is
p-hacking; if the temptation arises, the honest report is the non-significant two-tailed result.
