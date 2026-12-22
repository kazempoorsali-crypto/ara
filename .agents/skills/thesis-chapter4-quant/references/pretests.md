# Pre-test catalog

Run only the assumptions the chosen technique actually requires — `technique-router.md` lists
them per technique. A generic normality-plus-Levene block attached to every analysis is a
tell-tale sign of unthinking work and examiners notice it.

Each pre-test produces its own numbered table plus one verdict sentence in Persian naming the
assumption, the statistic, the threshold, the outcome, and the remedy if violated.

## Sample adequacy and data quality — always

| Check | How | Threshold / note |
|---|---|---|
| n per analysis | count after listwise deletion | must meet the technique minimum; report both raw and effective n |
| Missing data | count and % per variable; Little's MCAR test if pattern matters | >10% on a key variable needs an explicit policy, not silent deletion |
| Out-of-range | min/max against the instrument's scale | a 7 on a 5-point item is a data-entry error, not an outlier |
| Duplicated rows | `df.duplicated()` | report and decide; identical full rows in survey data are usually duplicates |
| Constant / near-constant variables | variance ≈ 0 | cannot enter any model; report and exclude |
| Univariate outliers | z >|3.29| or boxplot fence | report count; never delete silently |
| Multivariate outliers | Mahalanobis D² against χ² at p<0.001 | relevant for SEM and regression |

## Distributional assumptions

Normality — `scipy.stats.shapiro` when n<50, otherwise skewness and kurtosis against ±2 (or
±1 for strict SEM work); Kolmogorov-Smirnov with Lilliefors correction for larger n. Report
the statistic and p, not just "normal". With n>200 Shapiro-Wilk rejects trivial departures, so
pair it with skew/kurtosis and a Q-Q plot and interpret jointly.

Homogeneity of variance — Levene (mean-centred version) for t-test and ANOVA; Box's M for
MANOVA. If Levene is significant, switch to Welch rather than proceeding as if it were not.

Linearity — scatter of each predictor against the outcome, or partial regression plots; a
Ramsey RESET for functional form in regression.

Homoscedasticity — Breusch-Pagan and White in regression; standardized-residual-vs-fitted
plot alongside. If violated, use heteroscedasticity-robust standard errors and say so.

Independence of errors — Durbin-Watson (acceptable band 1.5–2.5) for ordered data; for panel
data use Wooldridge or Pesaran CD instead, since DW is not meaningful there.

Multicollinearity — VIF and tolerance. VIF >10 is a serious problem in OLS; in PLS-SEM the
conventional ceiling is 5. Report the condition index if VIFs are borderline.

## Measurement quality — whenever constructs are measured by items

Reliability: Cronbach α ≥0.7 (report per construct, never only overall), composite
reliability ≥0.7, rho_A for PLS. Report the item-total correlation and flag any item whose
deletion would raise α materially.

Convergent validity: AVE ≥0.5 and all outer loadings ≥0.7 (0.4–0.7 retained only if AVE and
CR remain acceptable — state the decision).

Discriminant validity: HTMT <0.90 as the primary criterion, Fornell-Larcker and cross-loadings
as supporting evidence.

Common-method bias: Harman single-factor test (first factor <50% of variance) as a minimum;
full collinearity VIF <3.3 or a marker-variable approach if the design allows.

## Time-series assumptions

Stationarity — ADF, Phillips-Perron and KPSS together, at level and first difference, with and
without trend. Report a single table with the decision per series. ARDL and NARDL tolerate a
mix of I(0) and I(1) but no I(2) series; Johansen requires all I(1).

Structural breaks — Zivot-Andrews or Bai-Perron when the period spans a shock (and this user's
projects often do: currency shocks, pandemic periods). An ignored break invalidates unit-root
conclusions.

Lag order — AIC, SBC and HQ; report the table and state which criterion you followed.

ARCH effects — ARCH-LM on mean-equation residuals before fitting any GARCH. If there is no
ARCH effect, a GARCH model is not justified and that must be said.

Stability — CUSUM and CUSUMSQ plots for ARDL/NARDL; roots inside the unit circle for VAR.

## Panel-specific

Poolability (F-test), Breusch-Pagan LM for random effects, Hausman for FE vs RE, Pesaran CD
for cross-sectional dependence, Wooldridge for serial correlation, modified Wald for
groupwise heteroscedasticity. Report each with its statistic and p, then state which
specification the tests jointly imply — the choice must follow the tests, not convenience.

## Non-inferential methods

MCDM and fuzzy methods have no distributional assumptions. Their pre-tests are procedural and
must still appear as a table: number and qualifications of experts, completeness of every
matrix, consistency ratio where defined, convergence across Delphi rounds, provenance of the
weight vector, declared normalization method and criterion directions.

## When an assumption fails

State it, then choose one and justify it: transform the variable (and report the
transformation), switch to the robust or nonparametric equivalent, use corrected standard
errors, or proceed with the violation explicitly acknowledged as a limitation. What is never
acceptable is running the test, finding the assumption violated, and reporting the result as
if the check had passed.
