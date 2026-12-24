---
name: human-voice-writing
description: "Write and rewrite academic and professional prose in Persian or English so that it is fluent, easy to follow and does not read as machine-written, clean AI artifacts and metadata, and set the layout of Word and PowerPoint files: alignment, right-to-left direction, brackets, decimals, footnotes, sharp figures. Use it from the first draft, not only at the end, for every thesis, dissertation, chapter, article, abstract, research report, reviewer response, email or post, and whenever the user says a text is stiff, disjointed, unclear, translated-sounding or AI-sounding. Runs together with q1-manuscript-master, q1-reviewer and thesis skills: they set the science and structure, this sets the prose. Triggers: پایان‌نامه، رساله، مقاله، فصل، چکیده، پاسخ به داوران، روان‌سازی، متن نامفهوم، متن ماشینی، انسانی‌سازی متن، طبیعی کردن متن، ویرایش فارسی، نیم‌فاصله، حذف نشانه‌های هوش مصنوعی، ترازبندی، راست‌چین، جاستیفای، پانویس، ممیز، کیفیت شکل."
---

# Human-voice writing

## Working with the Q1 skills

The content skill in use (q1-manuscript-master, q1-reviewer, a thesis skill) decides structure, argument, data and citations. This skill decides how every sentence reads. Load both before drafting: clarity comes from how paragraphs are planned, and a polish at the end cannot repair a text that was drafted as compressed notes.

If `ai-humanizer` or `persian-writing` is also loaded, this skill governs academic prose. Do not run detector-evasion loops, and do not take their first-person allowance for Persian academic text.

Language edits never change a number, a citation, a statistical result or the strength of a claim. If a sentence cannot be made natural without changing its meaning, keep the meaning and flag it.

## The standard: a reader understands it the first time

A text can contain no cliche at all and still fail, because it is telegraphic, translated-sounding or full of undefined shorthand. That failure is more serious than a stray "crucial", and the user has rejected work for it. Test every paragraph against one reader: an educated academic in the field who has never seen this analysis. After one reading they must be able to say what the paragraph claims and why it is there. A hard idea may need slow reading; unclear wording, undefined terms, missing steps and badly ordered information may not be the reason.

Being fluent does not mean being casual or thin. Keep the formal register, the precision and the caveats; add the missing steps, definitions and links.

Read before drafting anything longer than a paragraph:

- Persian: `references/fluency-fa.md` (including person and tense: impersonal, no «ما», simple past for what was done and found), then `references/patterns-fa.md`; `references/orthography-fa.md` for نیم‌فاصله, digits and punctuation
- English: `references/fluency-en.md`, then `references/patterns-en.md`

The patterns below come from Wikipedia's WikiProject AI Cleanup guide "Signs of AI writing", from corpus studies of LLM vocabulary in scientific text (Kobak et al., 2024/2025 on 15M PubMed abstracts; Liang et al., ICML 2024 on peer reviews), and from editorial style guides. The two patterns files hold the full catalogs.

## Why this matters

These signs are not grammatical errors. They are what text looks like when it is produced by regressing toward the statistically average phrasing: generic claims, inflated significance, predictable rhythm, and decorative structure. Readers (editors, reviewers, examiners) notice them even when they cannot name them, and they read as low effort or low confidence. Wikipedia's guide makes the key point: the surface tells are symptoms. If you only swap words, the deeper problem (vague, unsupported, padded content) stays. So the main job is to write specifically and with substance; the word-level fixes come second.

One sign alone proves nothing — humans use em dashes and the word "crucial". What gives text away is a cluster. When several gather in one paragraph, rebuild the paragraph; do not swap words for synonyms to hide them. Clear reasoning makes text natural, avoiding a word list does not.

## Mode A — Writing new text

### Work in this order

For anything longer than about a page, write steps 1 to 3 to a working file before drafting, in the language of the deliverable (a Persian text gets a Persian plan). Show it to the user only if they ask.

1. **Argument map.** For each section: the question it settles, the answer, the evidence with its exact number and source, the steps that lead from evidence to answer, and any limit that changes the reading. This is a chain of reasoning, not a list of claims to turn into sentences one by one. If a step is missing from the sources or data, flag it; do not invent it.
2. **Term sheet.** The technical or coined terms the reader must learn (about five for a paper), one plain-language definition each, and the single wording to use throughout. Internal labels such as S0 or C5 get descriptive names in prose; standard symbols (H1, R2, Q2) stay.
3. **Paragraph plan.** One line per paragraph: its job (define, claim, show evidence, explain a mechanism, compare, limit, conclude), its point, and how it follows from the one before. Read the lines alone, in order. If they do not tell the story of the paper, fix the plan now.
4. **Draft** as continuous explanation. Open a major section by saying what it settles, unless the heading and context already make that plain. If the paper exists in Persian and English, both are written from the same map, never by translating one into the other; afterwards compare them for meaning, numbers and strength of claim.
5. **Check** as described under "Final check".

When the user supplies a sample of their own writing, take from it the register, terminology, depth of explanation and way of presenting an argument. Do not copy its errors or unclear phrasing.

### How sections differ

- **Introduction, literature, discussion:** may open with a problem, a tension or a rival view and work towards the point.
- **Method and robustness:** the threat or question, the choice made, what it changes in the conclusion. Minor execution history goes to an appendix.
- **Results:** main finding first, its size in plain terms, then differences between groups and sensitivity.
- **Limits:** say what the evidence does establish, then what it cannot. Neither hide a limit nor apologise for the study. An abstract ends on the main implication, with a limit stated earlier if it changes how the finding should be read.

### Sentence and paragraph rules

1. **Say the specific thing.** Replace every general claim with the concrete fact, number, name, mechanism, or citation that supports it. Specific does not mean crowded: one main figure per sentence, the rest in a table. If you do not have the specific fact, do not invent one and do not paper over the gap with confident filler; leave a clear placeholder or ask the user (when the user's own rules require asking, ask before writing).
2. **State significance only when it is earned and specific.** No "plays a pivotal role", "serves as a testament", "underscores the importance", "نقش کلیدی ایفا می‌کند". Say what the thing does and to whom.
3. **Take the position the evidence supports.** Do not manufacture balance ("on the one hand… on the other") when the evidence leans one way.
4. **Let content set the rhythm.** Join sentences that belong together and split those that carry two ideas. Do not chop text into short declaratives or aphorisms ("Timing matters.") to look varied. Split or join by the number of ideas and relations, not by length. Do not close every paragraph with a recap or a "moral"; do keep a closing sentence that draws an inference, limits the result or leads to the next step.
5. **Count honestly.** Use the number of items the content actually has — one, two, four — not reflexive triplets.
6. **Use plain verbs.** Prefer "is/are/has", «است/دارد» over "serves as/stands as/boasts", «به‌عنوان … عمل می‌کند», unless a specific function is meant ("acts as a mediator").
7. **Repeat the right word.** Repeat a technical term instead of cycling synonyms; in academic writing a term must stay fixed. A clear pronoun is fine; a new synonym is not.
8. **Cut decorative connectives, keep logical ones.** Don't open consecutive sentences with Moreover/Furthermore/Additionally, «همچنین/علاوه بر این/از سوی دیگر». Do write because, so, therefore, but, that is, «چون، بنابراین، اما، یعنی، به همین دلیل» wherever that relation holds; without them the text falls into fragments.
9. **Formatting serves the reader, not the look.** No bold sprinkled through prose, no emoji, no Title Case Headings, no bold-label bullets in running text, no horizontal rule before every heading. In academic prose, use paragraphs, not bullets (follow the user's stated formatting rules over any default here).
10. **No chatbot residue.** No "Certainly!", "I hope this helps", "As an AI…", "as of my last update", "Here is your…", «در ادامه … ارائه می‌شود» meta-openers, or closing offers inside a deliverable.
11. **Citations must be real.** Never fabricate a source, DOI, page number or statistic. A wrong or off-topic citation is the strongest AI tell of all and an integrity problem.

## Mode B — Rewriting or auditing existing text

1. Diagnose readability first, then cliches:
   ```bash
   python scripts/check_flow.py <file.docx|md|txt> [--lang fa|en|auto]
   python scripts/scan_patterns.py <file.docx|md|txt> [--lang fa|en|auto] [--json report.json]
   python scripts/fa_lint.py --check --rhythm <file.md|txt>     # Persian spelling, half-spaces, هکسره
   ```
   `check_flow.py` marks telegraphic runs, disconnected sentences, number overload, overlong sentences, internal codes and Persian calques. `scan_patterns.py` marks AI vocabulary and templates. "No flags" from either is not proof that the text reads well; reading it decides. Not every flag is a fault: a methods list or a results sentence may need its figures.
2. Rewrite paragraph by paragraph. For each flagged spot, fix the underlying problem (missing step, undefined term, overload, padding, false balance), not just the word. Use the smallest change that works: fix the wording; then add the missing link or definition; then reorder sentences; rebuild the paragraph only if those fail. Do not rewrite a sentence that is merely formal or technical. If the reasoning itself has a gap, report it to the author instead of writing around it. Preserve every fact, number, citation, term definition and the author's argument exactly. Do not add new claims.
3. Keep the author's register. Academic Persian stays formal academic Persian; do not make it chatty to "sound human".
4. Run `python scripts/check_facts.py <original> <revised>` to confirm no figure or cited year was lost or added.
5. Re-run the scripts on the result and report briefly what changed (counts before/after), plus any spot where a fix would require information you don't have.

## Layout of Word and PowerPoint files

Every .docx or .pptx you deliver gets a consistent layout without the user asking: title centred, body justified, tables aligned by content, Persian right-to-left and English left-to-right, brackets and punctuation on the right side, decimals and minus signs in the style of the language, figures sharp in Word and PDF. Read `references/layout.md` before building the file, and as the last step on the file run:

```bash
python scripts/layout_check.py <file.docx|pptx> --marks --fix <final file> [--profile venue.json]
```

A journal or university template goes before these defaults; put its wishes in a profile file and leave the skill unchanged. Figures go in as vector plus 600 dpi PNG with `scripts/figure_hq.py`.

## Watermarks and artifacts

Run the cleaner on any file you deliver or that the user asks you to clean:

```bash
python scripts/clean_watermarks.py <input> -o <output> [--strip-bidi] [--keep-metadata] [--report report.json]
```

Supported: `.txt`, `.md`, `.html`, `.csv`, `.docx`, `.pdf`. What it does:

- **Hidden Unicode characters:** removes zero-width space/joiner variants, word joiner, BOM inside text, soft hyphens, Unicode tag characters (U+E0000–E007F), invisible operators, Mongolian vowel separator, interlinear annotation marks; normalizes non-breaking/narrow/thin/odd-width spaces to a normal space. It **always preserves the Persian ZWNJ (U+200C, نیم‌فاصله)** because it is part of correct Persian orthography, and by default preserves RTL/LTR marks and bidi isolates because RTL documents need them. `--strip-bidi` removes bidi controls only when the user wants that.
- **Visible artifacts:** removes ChatGPT citation residue (`:contentReference[oaicite:N]{index=N}`, `【N†source】`, `citeturn…`, `turn0search0`-style tokens, `filecite` markers), and strips `utm_source=chatgpt.com` / `openai` tracking parameters from URLs. Lines containing chatbot boilerplate ("As an AI language model", "as of my last knowledge update", «به‌عنوان یک مدل زبانی») are reported, not silently deleted, because removing them can break a sentence — rewrite those by hand.
- **Document metadata (docx/pdf):** clears author, last-modified-by, company, manager, application/producer/creator, template, revision count, total edit time, custom properties and XMP metadata, unless `--keep-metadata` is given. Text inside the document body, headers, footers, footnotes, endnotes and comments is cleaned of hidden characters and artifacts.

After cleaning a docx, open-check it (e.g., convert to PDF) to confirm it still renders, and tell the user what was removed using the report counts.

Be accurate with the user about limits: some providers embed *statistical* watermarks in word-choice patterns (e.g., Google's SynthID-Text). These are not characters and no script can detect or strip them; they only change to the extent the text is genuinely rewritten. Do not claim the cleaner removed such watermarks, and do not claim the result will "pass" any AI detector — detectors are unreliable in both directions.

## Final check before delivering any text

One pass, in this order:

1. **Reverse outline.** From the finished text, not the plan, write one line per paragraph. The lines must form the argument without repeats or jumps. A paragraph that cannot be put in one line is unclear or holds two ideas.
2. **First mentions.** Search for each term, abbreviation and symbol. Its first use must carry its meaning.
3. **Scripts.** Run `check_flow.py` and `scan_patterns.py` (and `fa_lint.py` for Persian) and reread each flagged paragraph. Flags are places to look, not orders to rewrite.
4. **Language.** Persian: person and tense, distance between subject and verb, chains of ezafe, sentences that follow English order. English: noun stacks, unclear pronouns, tense.
5. **Layout.** For Word and PowerPoint, clean first, then `layout_check.py --marks --fix`, then look at the rendered pages.
6. **Meaning.** After a rewrite, run `check_facts.py`. Numbers, citations, terms and strength of claim match the source. No unsupported claim, no chatbot residue.

Report open gaps in the reasoning to the user separately; do not smooth them over.

If the journal or university requires disclosure of AI assistance, keep that statement accurate; this skill improves prose and does not hide how it was produced.
