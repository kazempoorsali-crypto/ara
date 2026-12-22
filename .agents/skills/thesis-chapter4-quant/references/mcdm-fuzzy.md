# MCDM and fuzzy methods

These are expert-judgement methods. There is no sampling distribution, no p-value and no
significance. A chapter that reports "the result is significant at 0.05" for a DEMATEL or
MABAC analysis is wrong, and examiners in industrial engineering notice immediately.

What replaces inference is transparency: who the experts were, what they were asked, whether
their judgements were consistent, and how sensitive the answer is to the weights.

## The expert panel table — mandatory in every MCDM chapter

Number of experts, and for each: field, position, years of experience, highest degree, and
the selection criterion that qualified them. Purposive sampling is standard here; state that
it is purposive and give the inclusion criteria. Typical panel sizes: 10–15 for fuzzy Delphi,
5–15 for DEMATEL, 8–20 for ISM. Report drop-outs between rounds.

## Fuzzy Delphi

State the linguistic scale and its triangular fuzzy numbers explicitly in a table — scales
differ across papers and an unstated scale makes the results unreproducible. Aggregate across
experts (usually minimum, geometric mean, maximum for the triangular case), defuzzify by the
stated rule (centre of area is common: (l+m+u)/3), compare against the agreed threshold —
0.7 is conventional but must be declared in advance rather than chosen after seeing the
values — and report accept/reject per item.

Report convergence: for each round, the number of items accepted, rejected, and carried
forward, plus the change in the defuzzified values between rounds. Stopping is justified by
convergence, not by having run a fixed number of rounds.

## DEMATEL and fuzzy DEMATEL

Direct-relation matrix from experts → normalized matrix → total-relation matrix
T = X(I − X)⁻¹ → D (row sums) and R (column sums) → prominence D+R and net relation D−R.

Report: the average direct-relation matrix, the total-relation matrix, the D, R, D+R and D−R
table, the threshold used to prune the inner-dependence matrix and how it was chosen (mean of
T plus one standard deviation is defensible; an arbitrary round number is not), and the
causal diagram as a numbered figure with the threshold stated in its note.

Consistency across experts should be reported — the maximum percentage difference between
consecutive average matrices, or a consensus coefficient. Sensitivity: re-derive the causal
diagram at a slightly different threshold and state whether the cause-effect classification
of any factor changes.

## ISM, TISM and MICMAC

Structural self-interaction matrix from expert judgement, initial reachability matrix,
transitivity resolution, final reachability matrix, level partitioning by iterative
intersection of reachability and antecedent sets, then the digraph.

Two things are routinely missing and must not be: every transitive link inferred during
closure should be documented (TISM in particular requires interpretation of each link), and
the MICMAC plot must place every factor in one of the four quadrants — autonomous,
dependent, linkage, independent — with the driving and dependence power values tabulated,
not only plotted.

## AHP, ANP, BWM

AHP and ANP require the consistency ratio: CR = CI/RI with CI = (λmax − n)/(n − 1). CR ≤0.1 is
the accepted ceiling. Report CR for every pairwise matrix, not just an overall figure; a
single inconsistent matrix invalidates the weights derived from it and the fix is to return to
that expert, not to average the inconsistency away.

BWM: report the best and worst criteria identified, the two comparison vectors, the optimal
weights from the linear programme, and the consistency ratio. BWM needs fewer comparisons
than AHP and usually yields lower inconsistency — if the methodology chose BWM, that is the
justification to state.

ANP additionally needs the unweighted supermatrix, the weighted supermatrix and the limit
supermatrix; report all three or the weights cannot be verified.

## Ranking methods — TOPSIS, VIKOR, MABAC, EDAS, CoCoSo, WASPAS, MARCOS

Common requirements regardless of which one:

State the decision matrix, the weight vector with its source (entropy, AHP, BWM, expert
panel — and if weights came from another method, that method's own diagnostics belong in the
chapter too), the benefit/cost direction of every criterion, and the normalization formula
used. Different normalizations produce different rankings, so an unstated normalization makes
the result unreproducible.

Then report the intermediate matrices the method defines and the final score per alternative
with the ranking.

Two validations are expected at thesis level. Cross-method comparison: run at least one
second ranking method and report the Spearman rank correlation between the rankings. Weight
sensitivity: perturb the criteria weights (±10%, or set each criterion to maximum weight in
turn) and report whether the top-ranked alternative changes. A ranking that flips when a
weight moves 5% is fragile, and saying so is a genuine contribution rather than a weakness.

## OPA — ordinal priority approach

OPA's advantage is that it needs no pairwise comparison, no normalization and no weighting
step — experts supply ordinal preferences only, and a linear programme returns weights for
experts, criteria and alternatives simultaneously. State the expert ranking, the criteria
ranking per expert, and the alternative ranking per criterion per expert, then the LP
formulation and the optimal weights. Validate by removing one expert at a time and reporting
whether the top alternative is stable.

## Fuzzy extensions of any of the above

Whatever the crisp parent method requires, plus three things: the membership function and why
that shape was chosen, the defuzzification rule, and a sensitivity check across at least one
alternative fuzzy scale. Report whether the fuzzy and crisp versions agree; when they agree,
the fuzzy layer added rigour but not a different conclusion, and that is worth one honest
sentence.
