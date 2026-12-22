# Generic protocol — any technique, including ones not in the router

Read this when the methodology names a technique that `technique-router.md` does not list.
The router will always be incomplete: this user works across management, HR, accounting and
tax, finance, economics, psychology, marketing, industrial engineering and computer science,
and new methods appear constantly. An unlisted technique is a routine event, not a blocker.
What follows turns any named technique into a runnable sequence.

## The six slots

Every quantitative technique, without exception, can be specified by filling six slots.
Fill them from the user's methodology first, from the primary methodological source second,
and from first principles last. Then put the filled table in front of the user and get
confirmation **before computing anything**.

| Slot | The question it answers | If you cannot fill it |
|---|---|---|
| 1. Purpose | What claim does this technique license? Difference, association, prediction, ranking, causal effect, dimension reduction, classification, weighting of criteria? | Ask. Purpose cannot be guessed; everything else depends on it. |
| 2. Data requirements | Measurement scale of each variable, minimum n, structure (cross-section, panel, time series, pairwise-comparison matrix, distance matrix), balance/completeness | Ask, then verify against the file. |
| 3. Assumptions | What must be true for the result to be interpretable, and which observable test checks each one | If a method has no distributional assumptions (most MCDM), say so explicitly and substitute the procedural checks: panel size, matrix completeness, consistency, convergence. |
| 4. Estimation | The concrete computational procedure, and the exact library call that performs it | If no implementation exists, this is a `blocked` case — report it and propose the nearest implementable method. Do not hand-code a novel estimator for a thesis unless the user asks and accepts the validation burden. |
| 5. Decision rule | The statistic, its threshold, and the sentence that converts it into تأیید / عدم تأیید | Never leave blank. A hypothesis test with no stated decision rule is not a test. |
| 6. Post-estimation | Diagnostics on the fitted object, robustness, sensitivity, validation | Say "not applicable" only after checking; most methods have at least one. |

## Worked example of filling the slots

The methodology says: *«برای رتبه‌بندی گزینه‌ها از روش MARCOS استفاده شده است.»* MARCOS is not
in the router.

1. **Purpose** — compound ranking of alternatives against weighted criteria. Licenses a
   ranking claim, not a causal or inferential one.
2. **Data** — a decision matrix, alternatives × criteria; a weight vector; each criterion
   labelled benefit or cost. No distributional requirement, no minimum n in the inferential
   sense.
3. **Assumptions** — weights must come from a stated source (expert panel, entropy, BWM,
   AHP) and that source must itself be reported; criteria directions must be declared;
   normalization method must be stated; the matrix must be complete.
4. **Estimation** — extend the matrix with ideal and anti-ideal alternatives, normalize,
   weight, compute utility degrees against both reference points, combine into the final
   utility function. Implementable in numpy directly; verify against a published numeric
   example before trusting it on the user's data.
5. **Decision rule** — final utility value per alternative, descending; the ranking itself
   is the result. There is no p-value and the chapter must not imply one.
6. **Post-estimation** — re-rank with a second method (TOPSIS or MABAC) and report the
   Spearman correlation between rankings; perturb the weights ±10% and report whether the
   top rank changes.

Note the pattern: the unfamiliar name did not change the workflow. It changed only which
formulas go in slot 4.

## Verify the implementation before trusting it

When you implement a technique yourself rather than calling an established library, validate
it before it touches the user's data:

1. Find a published numeric example of the method — the original paper or a textbook
   worked example.
2. Run your implementation on that example's input.
3. Compare against the published output to the printed precision.
4. Report in the integrity file that the implementation was validated, and against what.

If you cannot find a numeric example to validate against, tell the user that the
implementation is unvalidated and let them decide whether to accept it. An unvalidated
custom estimator producing thesis results is a defect, and it is worse when unannounced.

## Classify the technique family, then inherit

Most "new" techniques are variants. Place the technique in a family and inherit that family's
pre-tests and post-tests, adjusting only what genuinely differs:

- **Anything with a p-value on a coefficient** inherits the regression family: residual
  diagnostics, multicollinearity, functional form, influence.
- **Anything comparing group means or distributions** inherits the classical-inference
  family: normality, variance homogeneity, independence, effect size, post-hoc.
- **Anything with latent constructs measured by items** inherits the SEM family: reliability,
  convergent and discriminant validity, common-method bias.
- **Anything ranking alternatives from expert judgement** inherits the MCDM family: weight
  provenance, consistency, cross-method comparison, weight sensitivity.
- **Anything fitted on one sample and applied to another** inherits the ML family: split
  discipline, cross-validation, held-out metrics, baseline comparison, leakage check.
- **Anything indexed by time** inherits the time-series family: stationarity, lag selection,
  residual autocorrelation, stability.
- **Anything with fuzzy numbers** inherits its crisp parent's checks, plus: the membership
  function and its justification, the defuzzification rule, and a sensitivity check on the
  fuzzy scale.

A technique can inherit from two families at once — fuzzy DEMATEL is MCDM plus fuzzy; a panel
ARDL is time series plus panel. Union the requirements; do not pick one.

## Then update the router

After finishing a project with a technique that was not in `technique-router.md`, append its
row to the right section of the router with the pre-tests, decision statistic and post-tests
you actually used. This is how the library grows to match how the user works, and it means
the same method never needs re-deriving.

Record it in the same shape as the existing rows so the router stays uniform:

```
| MARCOS | weight provenance stated, criteria directions declared, normalization stated, matrix complete | final utility value, descending ranking | cross-method rank comparison (Spearman), ±10% weight sensitivity |
```

## What never changes, whatever the technique

The purpose, the assumptions and the decision rule get stated in the chapter in Persian
before the numbers appear. The numbers come from real computation on the user's file. Empty
cells stay visibly empty. The verdict on each hypothesis is explicit. And if the technique
the methodology declared cannot answer the hypothesis it was assigned to, that gets reported
rather than papered over.
