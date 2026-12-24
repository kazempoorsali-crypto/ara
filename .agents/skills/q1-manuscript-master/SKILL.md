---
name: "q1-manuscript-master"
description: "Use when writing, upgrading, auditing, or revising a Q1/ISI/Scopus journal manuscript (any paradigm), extracting an article from a thesis, or drafting a response to reviewers."
---

# Q1 Manuscript Master

Transform raw research, theses, or technical outputs into publication-ready Q1 journal manuscripts. The skill is paradigm-agnostic (quantitative, qualitative, mixed-methods, simulation, systematic review) and software-agnostic. It focuses on scientific storytelling, desk-reject prevention, reviewer-proof rigor, and absolute data and citation integrity.

## When to Use

- Writing, structuring, or upgrading any section of a Q1/ISI/Scopus manuscript (Title, Abstract, Keywords, Introduction, Literature Review, Methodology, Results, Discussion, Conclusion, References).
- Converting a thesis, dissertation chapter, technical report, or simulation output into a narrative-driven research article.
- Auditing a draft for desk-reject triggers and Reviewer-2 vulnerabilities.
- Drafting a Response to Reviewers letter or executing major/minor revisions.
- Preparing submission front matter: cover letter, highlights, graphical abstract, declarations.

## Step 0. Intake Gate (before writing anything)

Resolve these before producing any file. If any item is unknown and cannot be read from the user's material, ask in one batch; never decide silently and report afterwards.

1. Target journal (name, publisher, scope, author guidelines: word ceiling, abstract limit and structure, reference style, section order, highlights/graphical abstract requirements).
2. Output language (English article vs. Persian article) and whether figures must be English (an article extracted from a Persian thesis gets English figures; the thesis keeps Persian figures).
3. Paradigm branch (A quantitative, B qualitative, C mixed, D review) and the exact methods used.
4. Source material: which file holds the real numbers, tables, quotes, and references. Everything numeric must come from it.
5. Whether other articles have been or will be extracted from the same thesis (overlap risk, see Step 10).
6. Task scope: full manuscript, single section, audit only, or revision with reviewer comments.

## Integrity Rules (non-negotiable)

- Never invent numbers, coefficients, sample sizes, p-values, quotes, tables, or references. If a value is missing from the source, ask the user before building the file. The only exception is when the user explicitly permits invented figures for this task: then label them as illustrative or simulated in the file and list them for the user. The permission never covers references, quotes or DOIs.
- Every citation must be real and verifiable (authors, year, title, journal, DOI). Verify with literature tools or web search when uncertain. Unverifiable sources are dropped, not guessed.
- If an analysis does not support a hypothesis or a claim in the draft, say so plainly, even when it contradicts what the author wants.
- Word ceilings (article, abstract, highlights) are counted programmatically (e.g., a script that counts words in the actual text), never estimated. Report the exact count.
- Before delivery, run the Consistency Audit (Step 11).

## Core Philosophy: Story Over Report

Editors desk-reject manuscripts that read like technical logs ("We applied technique X to dataset Y and report the outputs"). A Q1 paper is a scientific narrative built around an unresolved puzzle:

- Status Quo and Stakes: what vital real-world or theoretical phenomenon is at play?
- Complication (the Puzzle): what paradox, conflicting evidence, theoretical blind spot, or practical failure makes current knowledge insufficient?
- Resolution: how does this study's conceptual and methodological design resolve the tension, and how does the answer change scholarly understanding and practice?

Software is a calculator. Foreground research design logic, theoretical mechanisms, validity/trustworthiness, and substantive interpretation. Software names belong at most in a single methods sentence or footnote.

## 1. Title Engineering

Eliminate thesis-style phrasing ("Investigating the effect of X on Y: A case study of Z"). Build 10 to 16 word titles that foreground mechanism, paradox, or contribution:

- Mechanism/Tension: [Hook or Paradox]: How [Mechanism X] Shapes [Outcome Y] under [Boundary Condition Z]
- Question/Boundary: When Does [Construct X] Backfire? Unpacking the [Mediating/Moderating] Role of [Y]
- Integrative/Review: From [Fragmented State A] to [Integrative Paradigm B]: A Systematic Synthesis and Future Agenda for [Domain]
- Indexing rule: front-load primary constructs in the first 6 words. Keep the country or industry out of the title unless the institutional setting is globally unique; frame local contexts in the text as an "ideal empirical laboratory."
- Offer 3 alternatives from different archetypes and state which journal norm each fits.

## 2. Abstract Architecture (the 60-second editor pitch)

Self-contained micro-story, within the journal's limit (default 180 to 250 words). Follow the journal's structured headings if required (e.g., Purpose / Design/methodology/approach / Findings / Originality/value for Emerald). Each sentence has one job:

- Puzzle (1 to 2 sentences): acute tension or problem, never a textbook definition.
- Objective and lens (1 sentence).
- Rigor (1 to 2 sentences): paradigm, sample/corpus scope, analytical design, no software brands.
- Findings (2 sentences): concrete mechanisms, themes, configurations, or effect directions/magnitudes taken from the source data.
- So-what (1 to 2 sentences): theoretical advance and decision-maker value.

No citations, no undefined abbreviations, no claims absent from the body.

## 3. Keywords Optimization

Never repeat exact multi-word phrases from the title. Choose 5 to 7 keywords across four slots:

- Slot 1 Core constructs: 2 standard taxonomy terms (JEL, MeSH, APA Thesaurus equivalents). Provide JEL codes when the journal asks.
- Slot 2 Broader domain: 1 to 2 field descriptors.
- Slot 3 Methodological paradigm: 1 term (e.g., Configurational analysis, Fuzzy Delphi, Quasi-experimental design).
- Slot 4 Boundary/context mechanism: 1 term.

## 4. Introduction: The 5-Move Arc

1. Hook and stakes: concrete phenomenon with recent stylized facts or policy/managerial dilemmas (real, cited figures only).
2. What we know: 2 to 3 intersecting streams of recent Q1 literature (last 3 to 5 years).
3. Complication: the exact flaw (conflicting results, restrictive assumptions, overlooked micro-mechanisms, methodological blind spots) and the cost of leaving it unsolved. Avoid the weak "no study has examined X in country Y" gap.
4. Our solution: design, why the setting/corpus is uniquely suited, preview of findings.
5. Explicit contributions: separate paragraphs for theoretical, methodological/empirical, and practical/policy contributions.

Close with a one-sentence paper roadmap only if the journal convention uses one.

## 5. Theoretical Background and Literature Review

Ban chronological "tombstone" reviews ("Author A (2021) did X... Author B (2022) did Y...").

- Thematic synthesis: group studies by conceptual camps, tensions, or competing mechanisms; every paragraph synthesizes several studies into an argument.
- Deductive/quantitative: ground each hypothesis in a named theory, explain the micro-mechanism (how X alters incentives, cognition, or constraints to produce Y), acknowledge competing explanations, then state the hypothesis.
- Inductive/qualitative: frame literature around sensitizing concepts and blind spots, without rigid hypotheses.
- Reviews: organize through an integrative lens (ADO, TCCM).
- Comparative Literature Matrix: table comparing seminal and recent Q1 studies (Study, Theoretical Lens, Design, Core Focus, Unresolved Limitation), with a final row showing how this study bridges the gaps. Only verified studies enter the matrix.

## 6. Methodology: Paradigm-Adaptive Rigor

Write the method as a defense of design choices, never a software manual.

Branch A Quantitative (archival, survey, experimental, simulation, computational)
- Justify design and model specification from data structure and research question.
- Variable Operationalization Table: Construct, Role, Measurement/Formula, Source, Prior Q1 Reference.
- Address validity threats: endogeneity (omitted variables, reverse causality, selection) with IV/GMM/lagged/fixed-effects logic; CMB and non-response bias in surveys; internal/external validity and manipulation checks in experiments; calibration, convergence, and out-of-sample validation in simulations.

Branch B Qualitative (grounded theory, case study, phenomenology, ethnography, thematic analysis)
- Justify paradigm (interpretivist, critical realist) and approach.
- Purposeful/theoretical sampling, informant selection, and how saturation (or information power) was judged.
- Analytical transparency: trace quotes to codes to themes (Gioia structure: 1st-order terms, 2nd-order themes, aggregate dimensions).
- Trustworthiness: credibility, transferability, dependability, confirmability, reflexivity, triangulation/member checking.

Branch C Mixed methods
- State typology, sequence, and priority (e.g., exploratory QUAL -> quant; explanatory QUANT -> qual).
- Justify complementarity: why one method is insufficient and how Phase 1 shapes Phase 2.
- Integration/meta-inference logic and a Joint Display, not two disconnected studies.

Branch D Literature reviews
- PRISMA 2020 protocol: databases, exact search strings, Boolean operators, inclusion/exclusion criteria, time horizon, quality appraisal; registration (e.g., PROSPERO/OSF) when applicable.
- Inter-rater screening reliability and the coding/extraction protocol; for bibliometrics, data cleaning, thresholds, and normalization choices.

### Method-Specific Reviewer Checkpoints

Apply the module(s) matching the methods used. These are the points reviewers most often attack.

- Reflexive thematic analysis (Braun & Clarke): name the version (reflexive TA, 2006/2019/2021), the six phases, inductive vs. deductive orientation, semantic vs. latent coding. Do not claim themes "emerged" and do not report inter-coder kappa as a reliability metric for reflexive TA; use reflexivity and quality criteria instead. Saturation is contested in reflexive TA; justify sample adequacy through information power.
- Fuzzy Delphi: panel selection criteria and size, linguistic scale and triangular fuzzy numbers, aggregation and defuzzification method, consensus threshold (e.g., 0.7 or d <= 0.2 with stated source), number of rounds and stopping rule.
- DEMATEL / fuzzy DEMATEL: expert panel, scale, normalization, total relation matrix, threshold rule for the causal map, prominence (D+R) and relation (D-R) interpretation; sensitivity of the threshold choice.
- TISM / ISM / MICMAC: SSIM construction, transitivity checks and interpretive logic for each link, level partitioning, driving/dependence quadrants; explain why links are interpreted, not just counted.
- MCDM (MABAC, OPA, and similar): criteria derivation, weight method, normalization, sensitivity analysis on weights, rank-reversal check, comparison with at least one alternative method.
- PLS-SEM: justification for PLS over CB-SEM (prediction orientation, formative constructs, complexity), minimum sample (inverse square root or power analysis), outer model (loadings, CR, AVE, HTMT < 0.85/0.90), formative indicators (VIF, weight significance), inner model (VIF, R2, f2, Q2, PLSpredict), bootstrapping settings, CMB via full collinearity VIF or marker variable, mediation per Zhao/Hair logic.
- ANN / SVM / ML: train/validation/test split or k-fold CV, hyperparameter tuning procedure, overfitting controls, benchmark models, performance metrics with variance, explainability (sensitivity analysis or SHAP); for PLS-SEM-ANN, explain the two-stage logic.
- NARDL / ARDL: unit-root tests confirming no I(2), lag selection, bounds test, short- and long-run asymmetry Wald tests, dynamic multipliers, diagnostics (serial correlation, heteroskedasticity, CUSUM/CUSUMSQ), structural breaks.
- DCC-GARCH / BEKK / volatility models: univariate specification choice, distribution assumption, stationarity of conditional correlations, diagnostic tests on standardized residuals, economic interpretation of time-varying correlation episodes.
- Time-series and panel econometrics: stationarity/cointegration, model selection tests (Hausman, F, LM), cross-sectional dependence, robust standard errors, endogeneity strategy.
- Clustering: feature scaling, choice of k (elbow, silhouette, gap), stability/validation, substantive profiling of clusters.
- Bibliometrics/scientometrics: database justification, deduplication, author/keyword normalization, threshold choices, interpretation beyond counts.

## 7. Findings, Tables, and Figures

- Narrative first, numbers second: never open with "Table 2 shows...". Lead with the insight, then anchor it in statistics (effect sizes and economic/practical magnitude, not only p-values) or in quotes interwoven with interpretation.
- Robustness and sensitivity section: alternative operationalizations, sub-samples, estimators, thresholds, or assumptions. Report only robustness checks actually run; if none exist, list what should be run and tell the user.
- Tables: self-explanatory title, footer notes defining every variable, symbol, estimation detail, and significance level; three-line academic format; Panel A/B where useful; consistent 2 to 3 decimals; never raw software output. Number by chapter/section convention when the target requires it.
- Figures: no decorative charts (3D pies, single-series bars). Use high-information visuals: conceptual/process frameworks, interaction/marginal-effect plots with confidence bands, sensitivity heatmaps, Gioia trees, DEMATEL causal maps, MICMAC quadrants, Joint Displays, PRISMA flow plus synthesis maps. Deliver figures embedded as vector with a 600 dpi PNG fallback, drawn at final printed width, and as separate SVG with editable text (Times New Roman for English figures). Never a JPEG, a screenshot or an enlarged low-resolution image. Alignment, brackets, decimals and figure quality in the file follow `references/layout.md` of human-voice-writing; run its `layout_check.py` last.

## 8. Discussion, Implications, Limitations, Conclusion

The Discussion decides acceptance. Never repeat Results.

- 4-step move per key finding: (1) core mechanism; (2) convergent comparison with recent Q1 studies and how this study refines them; (3) divergent comparison with studies showing different patterns; (4) diagnostic explanation of why (hidden moderator, asymmetry, institutional nuance, resolved methodological limitation). Organize discussion finding by finding.
- Theoretical implications: 2 to 3 distinct contributions; answer what scholars assumed before and how models must change now.
- Practical/policy implications: ban vague advice. Use the Actor-Action-Mechanism-Boundary matrix: who, what concrete action/tool/policy, how (tied to a specific finding), under what conditions it works or fails. Map each implication to the finding it rests on.
- Limitations and future research: frame as deliberate scope conditions or trade-offs; pair each limitation with a concrete future question and design.
- Conclusion: 1 to 2 paragraphs answering the opening puzzle, no raw statistics, no new literature.

## 9. Reference and Citation Architecture

- Recency and authority: aim for roughly 60 to 70% of references from the last 5 years, 15 to 20% seminal works. Report the actual ratio.
- Target-journal integration: cite 3 to 6 relevant recent articles from the target journal and its direct peers (verified).
- Synthesized in-text citations that group studies analytically.
- 100% alignment between in-text citations and the reference list; list only cited works; follow the journal style (default APA 7).
- Never fabricate. Verify authors, year, title, journal, volume, pages, DOI.

## 10. Thesis-to-Article Extraction

- One article = one puzzle. Compress the thesis literature chapter into a focused theoretical background; drop descriptive background chapters.
- When several articles come from one thesis, give each a distinct research question, construct set, or analytical layer, and check text and table overlap between them to avoid redundant publication/salami-slicing flags. Rewrite rather than copy thesis paragraphs to reduce similarity-check scores.
- Convert thesis hypotheses numbering, chapter references, and Persian-specific conventions to journal conventions.

## 11. Consistency Audit (run before every delivery)

Check and report every mismatch found between:

- Abstract vs. results vs. tables vs. conclusion (numbers, signs, significance, sample size).
- Hypotheses list vs. results table vs. discussion (every hypothesis has a verdict).
- In-text citations vs. reference list (missing or orphan entries).
- Table/figure numbering and in-text call-outs.
- Response letter vs. manuscript changes (every promised change actually exists, with location).
- Word counts (exact) against journal ceilings.

## 12. Submission Package

When requested or required by the journal, also produce:

- Cover letter: fit with journal scope, the puzzle, the contribution, originality statement, no simultaneous submission statement.
- Highlights: 3 to 5 bullets, each within the journal's character limit (often 85 characters), counted exactly.
- Graphical abstract concept.
- Declarations: data availability, funding, conflict of interest, ethics/consent, CRediT author contributions, and generative-AI use disclosure per publisher policy.

## 13. Response to Reviewers

- Point-by-point table: Reviewer comment (verbatim), Response, Change made, Location (section/page/line).
- Thank briefly, then answer substantively. Accept valid points; where disagreeing, give evidence and a respectful rationale, and offer a partial accommodation (e.g., a limitation note or robustness check).
- Never claim an analysis was run unless it was; if a reviewer asks for a new analysis that the data cannot support, explain transparently.
- Mark changes in the manuscript (tracked or highlighted) and keep the response and manuscript consistent (Step 11).

## 14. Language and Voice

- Load the human-voice-writing skill before drafting and follow it for all prose, in English and Persian: its order of work, fluency rules, cliche lists and final check are not repeated here.
- If that skill is not available, keep to this minimum: plan the argument before writing; define a term before using it; give the meaning of a result before its number; state how sentences relate; no hype words; no bullet points in academic prose.
- To meet a word ceiling, drop secondary results or move them to a supplement. Do not compress the explanation of the main ones.
- English manuscripts: "we" is acceptable where the journal uses it.
- Persian manuscripts are not English manuscripts in translation. Plan and write them in Persian, impersonal (no «ما» or first-person verbs unless the journal or user asks), with simple past for what was done and found, and present for definitions, general truths, table call-outs and interpretation. The title and gap patterns in this file are English models; a descriptive Persian title («تأثیر … بر … با نقش میانجی …») is normal in Iranian journals.
- Persian manuscripts: formal flowing Persian, RTL Word output with the user's font conventions; in-text author names in Persian, year in the calendar and digits of the source language (براون و کلارک، 2006؛ رضایی، ۱۴۰۱) unless the journal says otherwise; first-mention English names and technical terms as real Word footnotes; "et al." written as «و همکاران» in text. Use the docx skill for building Word files. In Word, put a Latin-digit year in its own run without the RTL mark, otherwise B Nazanin shows it with Persian digits; keep footnote ids in order of appearance.

## Gotchas

- Never present research as a technical or software report; always wrap it in a puzzle and narrative arc.
- Never write chronological literature summaries; synthesize by stream and include the comparative matrix.
- Never report bare numbers or quotes without mechanism, magnitude, and theoretical meaning.
- Never fill a missing value with a plausible-looking number; ask first.
- Never claim a word count without counting it.
- Always conclude review or structuring tasks with a Reviewer-2 Diagnostic Audit Table: Dimension (Storytelling, Theory, Methodological Validity, Results/Robustness, Discussion, References/Integrity), Vulnerability, Severity (High/Medium/Low), Pre-emptive Fix, Status.