# English AI-writing patterns — catalog and fixes

Sources: Wikipedia "Signs of AI writing" (WikiProject AI Cleanup); Kobak et al. (2025), *Delving into LLM-assisted writing in biomedical publications through excess vocabulary* (arXiv:2406.07016); Liang et al. (2024), *Monitoring AI-modified content at scale* (ICML); editorial style guides (Dynatrace style guide and others). Patterns are descriptive observations, not proof of AI authorship; clusters matter.

## Contents
1. Content-level patterns
2. Vocabulary
3. Sentence and rhetorical structure
4. Formatting
5. Chatbot residue
6. Citation problems
7. Quick rewrite table

## 1. Content-level patterns

**Inflated significance / legacy.** Linking any subject to broad themes it does not need.
Templates: "stands/serves as", "is a testament/reminder to", "plays a vital/significant/crucial/pivotal/key role", "underscores/highlights its importance", "reflects broader trends", "symbolizing its enduring/lasting legacy", "setting the stage for", "marking a key turning point", "in today's rapidly evolving world".
Fix: say what the thing does, with the specific evidence; otherwise delete.

**Promotional / travel-brochure tone.** "breathtaking", "vibrant", "rich cultural heritage", "nestled in", "renowned", "revolutionary", "groundbreaking", "seamless", "cutting-edge".
Fix: neutral description with verifiable attributes.

**Superficial analysis via trailing -ing clauses.** ", highlighting its significance", ", further enhancing its reputation", ", contributing to the broader…", ", reflecting the region's…".
Fix: delete the clause, or turn it into a real claim with evidence in its own sentence.

**Section-ending summaries and "Despite challenges…" codas.** Every section closes with a recap or a forward-looking sentence ("Despite these challenges, X continues to thrive", "In summary…", "Overall…", "Ultimately…").
Fix: cut the recap. Keep a closing sentence that draws an inference, limits the result or leads on.

**False balance / hedged non-positions.** "On the one hand… on the other hand…", "While some argue… others believe…", "It is important to note that both…" when evidence clearly points one way. "Organizations can benefit from…" instead of a claim.
Fix: state the conclusion the evidence supports and its limits.

**Unsupported assertions and vague attribution.** "Experts say", "Studies show", "is widely regarded as", "has garnered significant attention" with no source; listing outlets that covered something instead of what they said.
Fix: name the source and the finding, or cut the claim.

**Confident filler over knowledge gaps.** Smooth sentences that sound informed but carry no information ("The exact details remain a subject of ongoing research and discussion").
Fix: say plainly what is unknown, or ask the user for the fact.

**Generic, surface-level coverage; no voice.** Every point gets equal weight; no example, no anecdote, no judgment.
Fix: prioritize; give one concrete example where the argument turns.

## 2. Vocabulary

High-risk words (overrepresented in LLM text; Wikipedia guide and corpus studies):
delve, delve into, intricate, intricacies, tapestry, pivotal, crucial, vital, underscore, highlight (verb), showcase, landscape (abstract), realm, foster, garner, testament, enhance, bolster, leverage, harness, navigate (abstract), embark, unlock, unveil, elevate, streamline, seamless, multifaceted, nuanced, comprehensive, meticulous, meticulously, commendable, notable, noteworthy, invaluable, paramount, profound, enduring, vibrant, dynamic, ever-evolving, game-changer, encompassing, valuable insight(s), key turning point, in the realm of, a myriad of, plethora, align with, resonate with, shed light on, pave the way, at its core, interplay.

Scientific-writing specifics: Kobak et al. identified hundreds of "excess" style words whose frequency jumped in 2024 PubMed abstracts (e.g., delves, showcasing, underscores, potential, findings, crucial); Liang et al. found "commendable", "meticulous", "intricate" rose roughly 10–35× in ICLR 2024 reviews. Two tiers follow from this. **Avoid**: words that add only hype (delve, tapestry, pivotal, realm, testament, showcase, meticulous, multifaceted, landscape as metaphor). **Allow when literal**: ordinary analytical words (findings, potential, robust, significant in the statistical sense, align with, highlight). Never swap a precise word for a vaguer one to escape the list.

**Copula avoidance.** "serves as", "stands as", "functions as", "acts as", "boasts", "features" instead of "is/has".

**Elegant variation.** Cycling synonyms to avoid repetition (the study / the research / the investigation / the inquiry / this work) — fatal in technical writing where terms must be stable.

**Connective overuse.** Moreover, Furthermore, Additionally, In addition, Notably, Importantly, Ultimately, especially as consecutive sentence openers. Cut these additive openers only. Logical connectives (because, but, so, therefore, thus, however, that is) stay wherever the relation holds. See `fluency-en.md` rule 3.

**Intensifier stacking.** "significantly", "substantially", "deeply", "truly", "incredibly", "it is crucial/essential/important to note that".

## 3. Sentence and rhetorical structure

**Negative parallelism.** "It's not X, it's Y", "not just X but Y", "not only… but also…", "X isn't merely…; it's…". One of the most recognizable tells. Fix: state Y directly.

**Rule of three.** Reflexive triplets of adjectives, benefits, examples, clauses ("fast, reliable, and scalable"). Fix: use the true count.

**Em-dash overuse.** Dashes for asides and dramatic emphasis where a comma, colon, or parentheses would do. Fix: keep at most an occasional dash; prefer commas.

**Uniform rhythm.** Sentences of similar length and structure, frictionless transitions, mathematically even paragraphs. Fix: let sentence length follow the argument; do not vary it for its own sake.

**"From X to Y" false ranges.** "from ancient traditions to modern innovations" for items that do not form a spectrum.

**Unneeded enumeration.** "Here are three key reasons:" / "1. … 2. … 3. …" for points that read better as an argument.

**Rhetorical questions as transitions.** "But what does this mean for…?" "So, why does this matter?"

**Colon reveals and punchy fragments.** "The result? A complete transformation." "The bottom line: …"

## 4. Formatting

Mechanical bold for emphasis (often every instance of a key term); Title Case In Every Heading; bullet lists with **Bold label:** explanation; emoji in headings or bullets; horizontal rules before every heading; Markdown syntax (##, **) leaking into Word/plain text; curly vs. straight quote inconsistency in copy-pasted text; headings like "Conclusion" on a three-paragraph answer.

## 5. Chatbot residue

"Certainly!", "Great question!", "I hope this helps", "Let me know if you'd like…", "Here is a revised version…", "As an AI language model…", "As of my last knowledge update…", "up to my training cutoff", "[Insert date]" / "[Your Name]" placeholders, "I cannot browse the internet". Search-tool artifacts: `turn0search0`, `citeturn0search1`, `【4†source】`, `:contentReference[oaicite:2]{index=2}`, `?utm_source=chatgpt.com`.

## 6. Citation problems

Hallucinated references; broken links; DOIs that do not resolve; ISBNs with invalid checksums; real papers cited for claims they do not support or in unrelated fields; page numbers or years that do not match. Every reference must be verifiable.

## 7. Quick rewrite table

| AI pattern | Rewrite direction |
|---|---|
| X plays a pivotal role in Y | X does [specific action], which changes Y by [evidence] |
| This underscores the importance of Z | (delete) or: Z matters here because [specific reason] |
| It's not just A; it's B | B. |
| fast, robust, and scalable | name the one property the evidence shows |
| Moreover, … Furthermore, … Additionally, … | drop most connectives; order sentences logically |
| serves as a hub for | is a hub for |
| has garnered significant attention | [Author, year] reported [finding] |
| In conclusion, X is a multifaceted topic… | end on the last real point |
| delve into / shed light on | examine / show / test |
| meticulously designed | designed (+ what was controlled) |
