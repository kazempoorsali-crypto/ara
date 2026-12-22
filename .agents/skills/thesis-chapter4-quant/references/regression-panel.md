# Regression and panel models

## OLS

```python
import statsmodels.api as sm
X = sm.add_constant(df[predictors]); y = df[outcome]
model = sm.OLS(y, X).fit()
robust = sm.OLS(y, X).fit(cov_type="HC3")   # اگر ناهمسانی واریانس بود
```

Report, in this order: model F with df and p, R² and adjusted R², then per predictor the
unstandardized B with standard error, the standardized β, t and p, and the 95% CI. Add
tolerance and VIF in the same table — SPSS prints them there and examiners look for them.

Standardized β is computed on standardized variables, not by rescaling B afterwards; when
predictors are on different scales it is the only comparable coefficient.

Diagnostics that must appear as a table, not as a claim:

| Assumption | Test | Library |
|---|---|---|
| Normality of residuals | Jarque-Bera, Shapiro-Wilk, Q-Q plot | `stats.jarque_bera(model.resid)` |
| Homoscedasticity | Breusch-Pagan, White | `sm.stats.het_breuschpagan`, `het_white` |
| Autocorrelation | Durbin-Watson (1.5–2.5), Breusch-Godfrey | `sm.stats.durbin_watson`, `acorr_breusch_godfrey` |
| Multicollinearity | VIF <10, condition index | `variance_inflation_factor` |
| Functional form | Ramsey RESET | `sm.stats.diagnostic.linear_reset` |
| Influence | Cook's D >4/n, leverage, DFFITS | `model.get_influence()` |

Hierarchical regression: enter blocks in the theoretical order stated in Chapter 3, and
report ΔR² with its F-change and p for each block. The ΔR² table is the point of a
hierarchical design; a single final model does not test the incremental hypothesis.

## Logistic regression

`sm.Logit(y, X).fit()`. Report the model LR χ² with df and p, −2 log-likelihood, Cox-Snell
and Nagelkerke R², Hosmer-Lemeshow goodness of fit, then per predictor B, SE, Wald, p, and
the odds ratio with its CI (`np.exp(model.params)` and `np.exp(model.conf_int())`).

Interpret the odds ratio correctly: OR 1.45 means the odds multiply by 1.45 per one-unit
increase, not that probability rises 45 percentage points. Add the classification table and
the ROC/AUC. Check events-per-variable ≥10 and report it; a logistic model with 8 events and
5 predictors is not interpretable and that must be said rather than reported as findings.

## Panel data

```python
from linearmodels.panel import PanelOLS, RandomEffects, PooledOLS
d = df.set_index(["firm", "year"])
fe = PanelOLS(d[y], sm.add_constant(d[X]), entity_effects=True,
              time_effects=True).fit(cov_type="clustered", cluster_entity=True)
re = RandomEffects(d[y], sm.add_constant(d[X])).fit()
```

Specification sequence, and the chapter must show it as a table of test results leading to
the choice:

1. Poolability — F-test of pooled against fixed effects. Significant means pooled OLS is
   rejected.
2. Breusch-Pagan LM — significant means random effects beats pooled.
3. Hausman — significant means fixed effects is consistent and random effects is not. If
   Hausman is significant, use FE and say so; do not report RE because its coefficients look
   better.
4. Cross-sectional dependence — Pesaran CD. If significant, use Driscoll-Kraay standard
   errors.
5. Serial correlation — Wooldridge test. If significant, cluster by entity.
6. Groupwise heteroscedasticity — modified Wald. If significant, robust or clustered SE.

For this user's accounting and finance panels (TSE firm-year data) the usual outcome is FE
with standard errors clustered by firm, and both time and entity effects when the period
covers a macro shock. Report the number of firms, the number of years, whether the panel is
balanced, and the effective observation count after cleaning.

Dynamic panels: when a lagged dependent variable is a regressor, OLS and FE are biased. Use
system GMM, report the instrument count against N, and report Hansen or Sargan
over-identification plus AR(1) and AR(2) serial correlation. If the instrument count exceeds
the number of groups, the specification is over-fitted and the Hansen test becomes
uninformative — report that limitation rather than the reassuring p-value.

## Reporting effect sizes

f² for the model, partial η² where the framing is ANOVA-like, and always the practical
magnitude in the units the reader cares about: a β of 0.31 on a 5-point scale means
something the committee can interpret only if you translate it.
