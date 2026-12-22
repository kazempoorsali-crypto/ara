# Time series — unit roots, ARDL/NARDL, cointegration, GARCH family

## Always start with the unit-root table

One table, all series, ADF and PP and KPSS, at level and first difference, with and without
trend. Report the statistic, the critical value or p, and the conclusion per series.

```python
from statsmodels.tsa.stattools import adfuller, kpss
adfuller(s.dropna(), regression="ct", autolag="AIC")   # ct = constant + trend
kpss(s.dropna(), regression="ct", nlags="auto")        # فرض صفر برعکس ADF است
```

KPSS reverses the null — rejecting KPSS means non-stationary, rejecting ADF means stationary.
Reporting them as if they pointed the same way is a common and visible error.

Gate on the outcome: ARDL and NARDL accept a mix of I(0) and I(1) but no I(2) series;
Johansen requires all series I(1); a GARCH model needs a stationary return series. If a
series is I(2), report it and either difference twice with the interpretation cost stated or
drop the variable — do not proceed as if it were I(1).

Structural breaks: with Iranian macro and market data the sample almost always contains a
regime shift (currency shock, sanctions episode, pandemic period). Run Zivot-Andrews; if a
break is present, standard ADF is biased toward non-rejection, and unit-root conclusions must
be drawn from the break-adjusted test.

## ARDL and NARDL

```python
from statsmodels.tsa.ardl import ARDL, ardl_select_order
sel = ardl_select_order(y, maxlag=4, exog=X, maxorder=4, ic="aic", trend="c")
res = sel.model.fit()
bounds = res.bounds_test()      # F-Bounds برای هم‌انباشتگی
```

Sequence: lag selection with the AIC/SBC/HQ table shown, F-Bounds test against Pesaran's
upper and lower critical values with the decision stated, then the long-run (level)
coefficients, then the error-correction model where the ECM coefficient must be negative and
significant and between 0 and −1 — report the implied speed of adjustment in periods.

NARDL adds the asymmetric decomposition. Build POS and NEG as partial sums of positive and
negative changes:

```python
dx = x.diff()
pos = dx.clip(lower=0).cumsum()
neg = dx.clip(upper=0).cumsum()
```

Then estimate with pos and neg in place of x, and test asymmetry explicitly with a Wald test:
long-run asymmetry is H0 that the two long-run coefficients are equal, short-run asymmetry is
H0 on the sums of the short-run coefficients. Report both Wald statistics with p. A NARDL
paper that never tests the asymmetry restriction has not established asymmetry — it has only
assumed it, and reviewers at Q1 level catch this.

Deliver the cumulative dynamic multiplier plot as a numbered figure; it is the standard visual
in NARDL papers and its absence is noticed.

Post-estimation for both: LM serial correlation, Breusch-Pagan or ARCH heteroscedasticity,
Jarque-Bera normality, Ramsey RESET functional form, and CUSUM with CUSUMSQ for stability. All
five in one diagnostics table.

## Johansen cointegration and VECM

```python
from statsmodels.tsa.vector_ar.vecm import coint_johansen, VECM
jr = coint_johansen(df[cols], det_order=0, k_ar_diff=lag-1)
```

Report the trace and maximum-eigenvalue statistics side by side with their 5% critical values
and the number of cointegrating vectors each implies. If they disagree, say so and justify the
rank you adopt. Then the VECM with adjustment coefficients, weak exogeneity tests, Granger
causality, impulse responses with confidence bands, and variance decomposition.

## GARCH family

Preconditions, reported before any GARCH table: the return series is stationary; there is
excess kurtosis; and ARCH-LM on the mean-equation residuals is significant. If ARCH-LM is not
significant, a GARCH specification is not justified and the honest report says so.

```python
from arch import arch_model
am = arch_model(ret, mean="AR", lags=1, vol="GARCH", p=1, q=1, dist="skewt")
res = am.fit(disp="off")
print(res.summary())
```

Report ω, α, β with standard errors and p; verify α+β<1 for stationarity of the conditional
variance and state the implied half-life of a volatility shock. Choose the error distribution
by information criteria across normal, Student-t and skewed-t and show the comparison —
financial returns rarely justify the normal.

Model selection among GARCH, EGARCH, GJR-GARCH and APARCH should be evidence-based: fit the
candidates, compare AIC/BIC in a table, and test for leverage effects (sign-bias test). If
EGARCH's asymmetry parameter is significant, the leverage effect exists and a plain GARCH
understates downside volatility.

Post-estimation: Ljung-Box on standardized residuals and on squared standardized residuals
(both should be insignificant), the news-impact curve for asymmetric models, and a plot of
conditional volatility against the return series.

## DCC-GARCH and BEKK — volatility spillover

This is the design behind spillover and contagion studies, including crypto-to-TEDPIX work.
Two stages, and stage one must be validated before stage two:

1. Fit and diagnose a univariate GARCH for each series separately. Report each one's
   parameters and Ljung-Box diagnostics. A DCC built on a misspecified univariate model is
   not salvageable at stage two.
2. Estimate the dynamic conditional correlation on the standardized residuals. Report the DCC
   parameters a and b, verify a+b<1, and test the constant-correlation null — if it is not
   rejected, a CCC model suffices and DCC adds nothing, which is itself a finding.

Deliverables: a table of DCC parameters, the time-varying conditional correlation series as a
numbered figure, and — if the hypotheses are about transmission direction — a Wald test on the
relevant off-diagonal parameters rather than an eyeball reading of the correlation plot.

For BEKK, report the A and B matrices with significance per element, since the hypotheses
about direction of transmission live in specific off-diagonal elements. Note the parameter
count: full BEKK on more than three series is usually not estimable on typical sample sizes,
and the diagonal or scalar variant should be used with that restriction stated.

## Reporting the period honestly

State the exact sample window, the frequency, the source of each series, and the treatment of
non-trading days and of any currency conversion. When a study uses Toman-denominated crypto
prices, the exchange-rate component is part of the variance and the chapter must acknowledge
that the measured spillover is not purely a crypto effect.
