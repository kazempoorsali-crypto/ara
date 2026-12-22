# Technique router

Find the technique the methodology names, read only the reference file in its row, then run
the pre-tests, decision statistic and post-tests listed. If the technique is absent from
every table below, go to `protocol-generic.md` — that is the designed path, not a failure.

Contents: [Structural models](#structural-models) · [Regression & panel](#regression-and-panel)
· [Time series](#time-series) · [MCDM & fuzzy](#mcdm-and-fuzzy) · [Machine learning](#machine-learning)
· [Classical inference](#classical-inference) · [Naming aliases](#naming-aliases)

---

## Structural models

Reference file: `sem-pls.md`

| Technique | Mandatory pre-tests | Decision statistic | Post-tests |
|---|---|---|---|
| PLS-SEM | outer loadings ≥0.7, CR & Cronbach α ≥0.7, AVE ≥0.5, HTMT <0.90, Fornell-Larcker, VIF <5, n ≥ 10× max arrows into a construct | path coefficient β with bootstrap t (≥1.96) and p | R², f², Q² blindfolding, GoF, mediation via bootstrapped indirect effect, PLS-predict |
| CB-SEM / covariance SEM | KMO ≥0.6, Bartlett p<0.05, multivariate normality (Mardia), no Heywood cases, n ≥ 200 or ≥10 per parameter | χ²/df <3, RMSEA <0.08, CFI & TLI & NFI >0.9, SRMR <0.08, then path significance | modification indices, invariance testing, competing-model comparison (AIC/BIC) |
| CFA | same as CB-SEM plus construct reliability | factor loadings, fit indices | discriminant validity, second-order model test |
| EFA | KMO, Bartlett, communalities >0.4 | eigenvalue >1 or parallel analysis, cumulative variance ≥50–60% | rotated matrix interpretation, then CFA on a split sample |

## Regression and panel

Reference file: `regression-panel.md`

| Technique | Mandatory pre-tests | Decision statistic | Post-tests |
|---|---|---|---|
| OLS multiple regression | linearity, normality of residuals, homoscedasticity (Breusch-Pagan / White), no autocorrelation (Durbin-Watson 1.5–2.5), VIF <10, no influential outliers (Cook's D) | F for the model, t and β per predictor, adjusted R² | robust standard errors if heteroscedastic, stepwise or hierarchical comparison, residual plots |
| Logistic regression | linearity of the logit, no multicollinearity, events-per-variable ≥10, no complete separation | Wald or LR χ², odds ratio with CI, Hosmer-Lemeshow, Nagelkerke R² | classification table, ROC/AUC, marginal effects |
| Panel: pooled / FE / RE | Chow or F-test for poolability, Breusch-Pagan LM, Hausman FE-vs-RE, cross-sectional dependence (Pesaran CD), panel unit root if T large | coefficient t with the correct standard error family | Driscoll-Kraay or clustered SE, heterogeneity and sub-sample splits |
| GMM (Arellano-Bond) | endogeneity justification, instrument count < N | coefficient z | Sargan/Hansen over-identification, AR(1)/AR(2) serial correlation |
| Quantile regression | no distributional assumption; check sufficient n per quantile | coefficient per quantile with bootstrap SE | inter-quantile equality test, quantile process plot |

## Time series

Reference file: `timeseries-garch.md`

| Technique | Mandatory pre-tests | Decision statistic | Post-tests |
|---|---|---|---|
| ARDL | ADF/PP/KPSS unit root (no I(2) variable allowed), lag selection by AIC/SBC, stability | F-Bounds test against Pesaran critical values, then long-run and ECM coefficients | CUSUM/CUSUMSQ stability, LM serial correlation, Ramsey RESET, normality |
| NARDL | as ARDL, plus a defensible positive/negative decomposition of the asymmetric variable | F-Bounds, then Wald test of long-run and short-run asymmetry | asymmetric cumulative dynamic multiplier plot, all ARDL diagnostics |
| Johansen cointegration | all series I(1), VAR lag order selection | trace and max-eigenvalue statistics | VECM estimation, weak exogeneity, impulse response |
| GARCH family | ARCH-LM on mean-equation residuals, stationarity of the return series, leptokurtosis | significance of α and β, α+β <1 | Ljung-Box on standardized and squared standardized residuals, sign-bias, news-impact curve |
| DCC-GARCH / BEKK | fit univariate GARCH first and validate each, then test constant-correlation null | DCC parameters a and b with a+b <1 | dynamic conditional correlation series and plot, spillover/variance decomposition, Wald test on volatility transmission |
| VAR / VECM | stationarity, lag order, no residual autocorrelation | Granger causality χ² | impulse response with confidence bands, forecast error variance decomposition, stability roots inside unit circle |

## MCDM and fuzzy

Reference file: `mcdm-fuzzy.md`

These are expert-judgement methods. The pre-tests are about the panel and the matrices, not
about distributions.

| Technique | Mandatory pre-tests | Decision statistic | Post-tests |
|---|---|---|---|
| Fuzzy Delphi | expert count and qualification table, defensible fuzzy scale, round-to-round convergence | defuzzified value against the agreed threshold (commonly 0.7) | disagreement below threshold triggers another round; report round count and drop-outs |
| DEMATEL / fuzzy DEMATEL | consensus/consistency of the direct-relation matrix across experts | D+R (prominence) and D−R (relation) | inner dependence matrix, causal diagram, threshold sensitivity |
| ISM / TISM / MICMAC | SSIM completeness, transitivity resolution documented | reachability matrix levels | driving–dependence power plot, four-quadrant classification |
| ANP | pairwise matrices complete | CR ≤0.1, limit supermatrix weights | weight sensitivity to cluster changes |
| AHP / fuzzy AHP | pairwise matrices complete | CR ≤0.1, then normalized weights | rank-reversal check, sensitivity to weight perturbation |
| BWM | best and worst identified consistently | consistency ratio, optimal weights | comparison against AHP weights |
| MABAC, TOPSIS, VIKOR, EDAS, CoCoSo, WASPAS | weights sourced and stated, normalization method stated, benefit/cost direction per criterion | final ranking score per alternative | rank comparison across at least two methods, weight sensitivity, Spearman rank correlation between methods |
| OPA | ordinal preferences of experts complete | linear-programme optimal weights | ranking stability when an expert is removed |

## Machine learning

Reference file: `ml-clustering.md`

| Technique | Mandatory pre-tests | Decision statistic | Post-tests |
|---|---|---|---|
| ANN / MLP | scaling, train/validation/test split declared before tuning, class balance | RMSE/MAE/R² or accuracy on the held-out test set | k-fold cross-validation, learning curve, permutation importance, comparison to a linear baseline |
| SVM / SVR | scaling mandatory, kernel and C/γ selection by grid search on validation only | test-set metric, confusion matrix | ROC/AUC, cross-validated variance, comparison to logistic or OLS baseline |
| Random forest / boosting | no scaling needed; check leakage and duplicated rows | test metric, OOB error | feature importance with permutation, SHAP if requested, partial dependence |
| k-means / hierarchical clustering | scaling, outlier handling, distance metric stated | elbow and silhouette for k | cluster profile table with ANOVA or χ² per variable, stability under reseeding, dendrogram |

## Classical inference

Reference file: `classical-inference.md`

| Technique | Mandatory pre-tests | Decision statistic | Post-tests |
|---|---|---|---|
| Independent-samples t-test | normality per group (Shapiro-Wilk if n<50, else skew/kurtosis), Levene | t, df, p, Cohen's d | Welch correction if variances unequal; Mann-Whitney if normality fails |
| Paired t-test | normality of the difference | t, p, Cohen's d | Wilcoxon signed-rank fallback |
| One-way ANOVA | normality, Levene, independence | F, p, η² or ω² | Tukey / Scheffé / Games-Howell post-hoc, Welch ANOVA or Kruskal-Wallis fallback |
| Repeated-measures ANOVA | sphericity (Mauchly) | F, p, partial η² | Greenhouse-Geisser correction, Bonferroni pairwise |
| ANCOVA | homogeneity of regression slopes, plus ANOVA assumptions | adjusted F, partial η² | estimated marginal means with pairwise comparison |
| MANOVA | Box's M, multivariate normality | Wilks' λ, Pillai's trace | follow-up univariate ANOVAs, discriminant analysis |
| Pearson correlation | bivariate normality, linearity, interval scale | r, p, CI | Spearman if assumptions fail; partial correlation |
| χ² independence | expected frequency ≥5 in ≥80% of cells | χ², df, p | Cramér's V, Fisher exact for 2×2 with small cells, standardized residuals |
| Friedman / Kruskal-Wallis | ordinal or non-normal by design | χ², p | Dunn or Nemenyi pairwise with Bonferroni |
| Wilcoxon / Mann-Whitney | independence, ordinal scale | Z, p, r effect size | — |
| One-sample t-test (single-mean hypothesis) | normality | t, p against the test value | descriptive CI of the mean |

## Naming aliases

Persian and English names the user or the methodology may use, mapped to the row above.

| Written as | Read as |
|---|---|
| مدل‌سازی معادلات ساختاری، مدل ساختاری، اسمارت پی‌ال‌اس، SmartPLS | PLS-SEM |
| لیزرل، آموس، معادلات ساختاری کوواریانس‌محور، Lisrel, AMOS, Mplus | CB-SEM |
| تحلیل عاملی تأییدی / اکتشافی | CFA / EFA |
| رگرسیون چندگانه، رگرسیون سلسله‌مراتبی | OLS multiple regression |
| داده‌های تابلویی، پانل، پنل دیتا | panel FE/RE |
| خودرگرسیون با وقفه توزیعی، ARDL غیرخطی | ARDL / NARDL |
| هم‌انباشتگی، یوهانسن | Johansen cointegration |
| سرریز نوسان، انتقال تلاطم، سرایت ریسک | DCC-GARCH / BEKK |
| دلفی فازی، غربالگری فازی | fuzzy Delphi |
| دیمتل، دیماتل | DEMATEL |
| مدل‌سازی ساختاری تفسیری، تحلیل میک‌مک | ISM/TISM + MICMAC |
| تحلیل مضمون، براون و کلارک | **not quantitative** — this skill does not cover it; say so |
| علم‌سنجی، کتاب‌سنجی، PRISMA | **not hypothesis testing** — bibliometric/systematic review, out of scope here |
| شبکه عصبی مصنوعی، پرسپترون چندلایه | ANN / MLP |
| ماشین بردار پشتیبان | SVM / SVR |
| خوشه‌بندی، تحلیل خوشه | k-means / hierarchical |

When the methodology is qualitative (thematic analysis) or a review (bibliometrics, PRISMA),
this skill is the wrong tool. Say that in one sentence and stop rather than forcing the work
into a hypothesis-testing shape.
