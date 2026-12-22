# SEM — PLS-SEM, CB-SEM, CFA, EFA

## Deciding which one the methodology actually implies

PLS-SEM when the model is predictive/exploratory, the sample is small, constructs are
formative, or the data is non-normal. CB-SEM when the aim is theory testing with global fit
indices, the sample is large, and constructs are reflective. If Chapter 3 names SmartPLS,
that is PLS-SEM; Amos, Lisrel or Mplus means CB-SEM. Do not silently swap one for the other —
they answer different questions and the fit statistics are not comparable.

## Order of reporting — this order matters to examiners

Measurement model first, structural model second. Never report path coefficients before
establishing that the constructs are measured adequately; a significant path between two
unreliable constructs is meaningless.

### Stage 1 — measurement model (reflective)

| Criterion | Threshold | Library |
|---|---|---|
| Outer loading | ≥0.708; 0.4–0.708 retained only if AVE and CR stay above threshold — record the decision | computed from the loading matrix |
| Cronbach α | ≥0.7 | `pingouin.cronbach_alpha` |
| Composite reliability (ρc) | 0.7–0.95 (above 0.95 signals redundant items) | Σλ² formula over the construct |
| ρA | ≥0.7 | PLS routine |
| AVE | ≥0.5 | mean of squared loadings |
| HTMT | <0.90 (<0.85 for conceptually similar constructs) | correlation ratios |
| Fornell-Larcker | √AVE > every inter-construct correlation | from AVE and the correlation matrix |
| Cross-loadings | each item highest on its own construct | loading matrix |
| VIF (items) | <5 | `statsmodels.stats.outliers_influence.variance_inflation_factor` |

Formative constructs are judged differently: convergent validity by redundancy analysis
(path to a reflective proxy ≥0.7), collinearity by VIF <5, and each indicator's outer weight
tested for significance. If an outer weight is not significant, report the outer loading and
justify retention theoretically rather than deleting the indicator.

### Stage 2 — structural model

Report in this sequence: collinearity between constructs (VIF <5), path coefficients with
bootstrap results, R² of endogenous constructs, f² effect sizes, Q² predictive relevance,
then PLSpredict if the study claims predictive power.

Bootstrap with 5000 subsamples, no sign changes, two-tailed at 0.05 unless the hypotheses are
directional — if they are directional, one-tailed is defensible and must be stated. Report
original sample estimate, sample mean, standard deviation, t, p, and the bias-corrected
confidence interval. A path whose CI includes zero is not supported, whatever the p-value
rounding suggests.

Benchmarks: R² 0.75 substantial / 0.50 moderate / 0.25 weak, adjusted to the discipline —
in behavioural management research 0.25 is often respectable and claiming otherwise is
naive. f² 0.02 small / 0.15 medium / 0.35 large. Q² >0 means predictive relevance exists.

### Mediation

Do not use the outdated Baron-Kenny sequence alone. Bootstrap the indirect effect a×b, and
classify: significant indirect with non-significant direct is full mediation; both
significant and same sign is complementary partial mediation; both significant with opposite
signs is competitive mediation and must be discussed, not glossed; indirect non-significant
means no mediation regardless of what the proposal predicted. Report the VAF or the ratio of
indirect to total effect.

### Moderation

Product-indicator or two-stage approach in PLS. Report the interaction path coefficient, its
significance, f² of the interaction, and a simple-slope plot at −1SD, mean and +1SD. The
simple-slope figure is what examiners ask to see; include it as a numbered figure.

## CB-SEM specifics

Fit indices to report together, never one alone: χ² with df and p, χ²/df <3, RMSEA <0.08
(<0.06 good) with its 90% CI, SRMR <0.08, CFI and TLI >0.90 (>0.95 good), and one of GFI or
NFI if the committee expects it. Report the values honestly; a model with RMSEA 0.11 is a
poorly fitting model and saying so is better than trimming paths until the numbers move.

Watch for Heywood cases — negative error variance or a standardized loading above 1 signals
misspecification or an inadequate sample, not a result to report.

Implementation: `semopy` handles CB-SEM in Python with a lavaan-like syntax:

```python
import semopy
desc = """
satisfaction =~ q1 + q2 + q3
commitment   =~ q4 + q5 + q6
commitment  ~ satisfaction
"""
m = semopy.Model(desc)
m.fit(df)
print(semopy.calc_stats(m).T)   # fit indices
print(m.inspect(std_est=True))  # loadings and paths, standardized
```

For PLS-SEM, if no dedicated Python PLS package is available, implement the standard PLS
algorithm and validate it against a published example before using it — see the validation
rule in `protocol-generic.md`. State in the integrity report which implementation produced
the estimates, because PLS results differ slightly across software.

## EFA and CFA

EFA: KMO ≥0.6 overall and per item, Bartlett p<0.05, extraction by principal axis factoring
or maximum likelihood (principal components is a data-reduction technique, not a factor
model — say which you used and why), rotation varimax if factors are assumed uncorrelated and
oblimin or promax otherwise, retain factors by parallel analysis or scree rather than the
eigenvalue-greater-than-one rule alone, communalities >0.4, suppress loadings below 0.4 in
the reported matrix. `factor_analyzer` provides `calculate_kmo`, `calculate_bartlett_sphericity`
and `FactorAnalyzer`.

CFA: never run on the same sample that produced the EFA if the study claims validation.
Report standardized loadings, fit indices, construct reliability and discriminant validity.

