---
name: human-voice-writing
description: "Write and rewrite academic and professional prose in Persian or English so that it is fluent, easy to follow and does not read as machine-written, and clean AI artifacts, hidden characters and metadata from text, Word and PDF files. Use it from the first draft, not only at the end, for every thesis, dissertation, chapter, article, abstract, research report, reviewer response, email or post, and whenever the user says a text is stiff, disjointed, unclear, translated-sounding or AI-sounding. Runs together with q1-manuscript-master, q1-reviewer and thesis skills: they set the science and structure, this sets the prose. Triggers: پایان‌نامه، رساله، مقاله، فصل، چکیده، پاسخ به داوران، روان‌سازی، متن نامفهوم، متن ماشینی، انسانی‌سازی متن، طبیعی کردن متن، ویرایش فارسی، نیم‌فاصله، حذف نشانه‌های هوش مصنوعی، پاک‌سازی نویسه پنهان."
---

# Human-voice writing

## Working with the Q1 skills

The content skill in use (q1-manuscript-master, q1-reviewer, a thesis skill) decides structure, argument, data and citations. This skill decides how every sentence reads. Load both before drafting: clarity comes from how paragraphs are planned, and a polish at the end cannot repair a text that was drafted as compressed notes.

Language edits never change a number, a citation, a statistical result or the strength of a claim. If a sentence cannot be made natural without changing its meaning, keep the meaning and flag it.

## The standard: a reader understands it the first time

A text can contain no cliche at all and still fail, because it is telegraphic, translated-sounding or full of undefined shorthand. That failure is more serious than a stray "crucial", and the user has rejected work for it. Test every paragraph against one reader: an educated academic in the field who has never seen this analysis. After one reading they must be able to say what the paragraph claims and why it is there.

Being fluent does not mean being casual or thin. Keep the formal register, the precision and the caveats; add the missing steps, definitions and links.

Read before drafting anything longer than a paragraph:

- Persian: `references/fluency-fa.md`, then `references/patterns-fa.md`; `references/orthography-fa.md` for نیم‌فاصله, digits and punctuation
- English: `references/fluency-en.md`, then `references/patterns-en.md`

The patterns below come from Wikipedia's WikiProject AI Cleanup guide "Signs of AI writing", from corpus studies of LLM vocabulary in scientific text (Kobak et al., 2024/2025 on 15M PubMed abstracts; Liang et al., ICML 2024 on peer reviews), and from editorial style guides. The two patterns files hold the full catalogs.

## Why this matters

These signs are not grammatical errors. They are what text looks like when it is produced by regressing toward the statistically average phrasing: generic claims, inflated significance, predictable rhythm, and decorative structure. Readers (editors, reviewers, examiners) notice them even when they cannot name them, and they read as low effort or low confidence. Wikipedia's guide makes the key point: the surface tells are symptoms. If you only swap words, the deeper problem (vague, unsupported, padded content) stays. So the main job is to write specifically and with substance; the word-level fixes come second.

One sign alone proves nothing — humans use em dashes and the word "crucial". What gives text away is a cluster. Aim for text where no cluster forms.

## Mode A — Writing new text

### Work in this order

1. **Claim list.** Before prose, write the claims in plain words with the exact number and source for each. If the paper exists in Persian and English, both versions are written from this list. Never produce one by translating the other sentence by sentence; that is the main source of unnatural Persian.
2. **Term sheet.** List the technical or coined terms the reader must learn (about five for a paper), one plain-language definition each, and the single wording to use throughout. Internal labels such as S0 or C5 get descriptive names in prose.
3. **Paragraph plan.** One sentence per paragraph: its point. Read these alone, in order. If they do not tell the story of the paper, fix the plan now.
4. **Draft.** Each paragraph opens with its point; each sentence starts from what the last one established; the relation between them is stated; meaning comes before the term and before the number.
5. **Cold read.** Reread as the outside reader, one paragraph at a time, and answer: what does it say, why is it here, which word have I not been told? Rewrite the paragraph from its point when an answer is missing. Swapping words will not fix it.
6. **Check** with the scripts below, then deliver.

When the user supplies a sample of their own writing, match its sentence length, vocabulary and way of opening paragraphs.

### Sentence and paragraph rules

1. **Say the specific thing.** Replace every general claim with the concrete fact, number, name, mechanism, or citation that supports it. Specific does not mean crowded: one main figure per sentence, the rest in a table. If you do not have the specific fact, do not invent one and do not paper over the gap with confident filler; leave a clear placeholder or ask the user (when the user's own rules require asking, ask before writing).
2. **State significance only when it is earned and specific.** No "plays a pivotal role", "serves as a testament", "underscores the importance", "نقش کلیدی ایفا می‌کند". Say what the thing does and to whom.
3. **Take the position the evidence supports.** Do not manufacture balance ("on the one hand… on the other") when the evidence leans one way.
4. **Let content set the rhythm.** Join sentences that belong together and split those that carry two ideas. Do not chop text into short declaratives or aphorisms ("The denominator matters.") to look varied. Do not end every paragraph with a summarizing sentence or a "moral".
5. **Count honestly.** Use the number of items the content actually has — one, two, four — not reflexive triplets.
6. **Use plain verbs.** Prefer "is/are/has", «است/دارد» over "serves as/stands as/boasts", «به‌عنوان … عمل می‌کند».
7. **Repeat the right word.** Repeat a technical term instead of cycling synonyms; in academic writing a term must stay fixed.
8. **Cut decorative connectives, keep logical ones.** Don't open consecutive sentences with Moreover/Furthermore/Additionally, «همچنین/علاوه بر این/از سوی دیگر». Do write because, so, but, that is, «چون، پس، اما، یعنی، به همین دلیل» wherever that relation holds; without them the text falls into fragments.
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
   `check_flow.py` marks telegraphic runs, disconnected sentences, number overload, overlong sentences, internal codes and Persian calques. `scan_patterns.py` marks AI vocabulary and templates. "No flags" from either is not proof that the text reads well; the cold read decides. Not every flag is a fault: a methods list or a results sentence may need its figures.
2. Rewrite paragraph by paragraph. For each flagged spot, fix the underlying problem (missing step, undefined term, overload, padding, false balance), not just the word. For a paragraph that fails the cold read, write down its point and rebuild it from there. Preserve every fact, number, citation, term definition and the author's argument exactly. Do not add new claims.
3. Keep the author's register. Academic Persian stays formal academic Persian; do not make it chatty to "sound human".
4. Re-run the scripts on the result and report briefly what changed (counts before/after), plus any spot where a fix would require information you don't have.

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

Run `check_flow.py` on every article, chapter or abstract and reread each flagged paragraph. Take three paragraphs from different sections and restate each in one plain sentence; if that is hard, the section is not finished. Then read the draft once as a skeptical reviewer and ask: Does every paragraph contain something specific? Is there a cluster of tells anywhere (vocabulary + triplet + em dash + summary sentence in one paragraph)? Is any claim unsupported or any number unverified? Is there leftover chatbot voice? Fix what you find, then deliver.

If the journal or university requires disclosure of AI assistance, keep that statement accurate; this skill improves prose and does not hide how it was produced.
