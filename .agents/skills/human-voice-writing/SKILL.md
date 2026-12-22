---
name: human-voice-writing
description: "Write and rewrite any text (Persian or English) so it does not carry the well-documented signs of AI-generated writing, and strip visible and hidden AI artifacts/watermarks from text, Word and PDF files. Use this skill whenever Claude drafts prose of any kind — thesis chapters, Q1 articles, abstracts, reviewer responses, emails, posts, reports — and whenever the user asks to humanize, de-AI, naturalize, clean up \"ChatGPT-sounding\" text, remove watermarks, hidden characters, oaicite/utm_source artifacts, or document metadata. Also use it when reviewing a draft for AI tells, even if the user does not say \"humanize\". Persian triggers include انسانی\u200Cسازی متن، طبیعی کردن متن، حذف نشانه\u200Cهای هوش مصنوعی، حذف واترمارک، پاک\u200Cسازی نویسه پنهان، بازنویسی متن ماشینی. Always run it together with q1-manuscript-master (writing or revising a Q1 article, thesis-to-article, response to reviewers), q1-reviewer (the referee report itself) and any thesis or dissertation chapter skill: those skills set the science and structure, this one sets the prose, and neither replaces the other. Trigger it for every پایان\u200Cنامه، رساله، مقاله، فصل، چکیده، گزارش پژوهشی and نامه پاسخ به داوران."
---

# Human-voice writing

## Working with the Q1 skills

This skill is the final language pass for scholarly writing, and it runs alongside the content skills rather than instead of them. When drafting or revising an article, thesis chapter, abstract or reviewer response, follow q1-manuscript-master (or the thesis skill in use) for structure, argument, data and citations, and apply this skill to every paragraph before delivery. When producing a q1-reviewer report, write the report itself under these rules too. Language edits must never change a number, a citation, a statistical result or a claim's strength; if a sentence cannot be made natural without changing its meaning, keep the meaning and flag the sentence.

The patterns below come from Wikipedia's WikiProject AI Cleanup guide "Signs of AI writing", from corpus studies of LLM vocabulary in scientific text (Kobak et al., 2024/2025 on 15M PubMed abstracts; Liang et al., ICML 2024 on peer reviews), and from editorial style guides. The full catalogs with examples and replacements are in:

- `references/patterns-en.md` — English patterns, high-risk vocabulary, fixes
- `references/patterns-fa.md` — Persian equivalents for academic Persian prose

Read the reference file for the language you are writing in before drafting anything longer than a paragraph.

## Why this matters

These signs are not grammatical errors. They are what text looks like when it is produced by regressing toward the statistically average phrasing: generic claims, inflated significance, predictable rhythm, and decorative structure. Readers (editors, reviewers, examiners) notice them even when they cannot name them, and they read as low effort or low confidence. Wikipedia's guide makes the key point: the surface tells are symptoms. If you only swap words, the deeper problem (vague, unsupported, padded content) stays. So the main job is to write specifically and with substance; the word-level fixes come second.

One sign alone proves nothing — humans use em dashes and the word "crucial". What gives text away is a cluster. Aim for text where no cluster forms.

## Mode A — Writing new text

Apply these while drafting, not as a cleanup pass afterwards:

1. **Say the specific thing.** Replace every general claim with the concrete fact, number, name, mechanism, or citation that supports it. If you do not have the specific fact, do not invent one and do not paper over the gap with confident filler; leave a clear placeholder or ask the user (when the user's own rules require asking, ask before writing).
2. **State significance only when it is earned and specific.** No "plays a pivotal role", "serves as a testament", "underscores the importance", "نقش کلیدی ایفا می‌کند". Say what the thing does and to whom.
3. **Take the position the evidence supports.** Do not manufacture balance ("on the one hand… on the other") when the evidence leans one way.
4. **Vary rhythm naturally.** Mix sentence lengths. Let some paragraphs be short. Do not end every paragraph with a summarizing sentence or a "moral".
5. **Count honestly.** Use the number of items the content actually has — one, two, four — not reflexive triplets.
6. **Use plain verbs.** Prefer "is/are/has", «است/دارد» over "serves as/stands as/boasts", «به‌عنوان … عمل می‌کند».
7. **Repeat the right word.** Repeat a technical term instead of cycling synonyms; in academic writing a term must stay fixed.
8. **Keep connectives sparse.** Don't open consecutive sentences with Moreover/Furthermore/Additionally, «همچنین/علاوه بر این/از سوی دیگر».
9. **Formatting serves the reader, not the look.** No bold sprinkled through prose, no emoji, no Title Case Headings, no bold-label bullets in running text, no horizontal rule before every heading. In academic prose, use paragraphs, not bullets (follow the user's stated formatting rules over any default here).
10. **No chatbot residue.** No "Certainly!", "I hope this helps", "As an AI…", "as of my last update", "Here is your…", «در ادامه … ارائه می‌شود» meta-openers, or closing offers inside a deliverable.
11. **Citations must be real.** Never fabricate a source, DOI, page number or statistic. A wrong or off-topic citation is the strongest AI tell of all and an integrity problem.

## Mode B — Rewriting or auditing existing text

1. If the input is a file, first run the scanner to get an objective list of tells and their locations:
   ```bash
   python scripts/scan_patterns.py <file.txt|file.md|file.docx> [--lang fa|en|auto] [--json report.json]
   ```
   It reports high-risk vocabulary, phrase templates (negative parallelism, significance clichés, chatbot residue), em-dash density, triplet density, connective openers, sentence-length uniformity, and artifact strings. Treat its output as a checklist, not a verdict.
2. Rewrite paragraph by paragraph. For each flagged spot, fix the underlying problem (missing specificity, padding, false balance), not just the word. Preserve every fact, number, citation, term definition and the author's argument exactly. Do not add new claims.
3. Keep the author's register. Academic Persian stays formal academic Persian; do not make it chatty to "sound human".
4. Re-run the scanner on the result and report briefly what changed (counts before/after), plus any spot where a fix would require information you don't have.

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

Read the draft once as a skeptical reviewer and ask: Does every paragraph contain something specific? Is there a cluster of tells anywhere (vocabulary + triplet + em dash + summary sentence in one paragraph)? Is any claim unsupported or any number unverified? Is there leftover chatbot voice? Fix what you find, then deliver.
