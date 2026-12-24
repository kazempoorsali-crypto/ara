---
name: iran-patent
description: "Prepare an Iranian patent application (اظهارنامه ثبت اختراع) under the Industrial Property Protection Act 1403 (2024): eligibility screen, prior-art check, Persian description in the order the regulation requires, claims, 70-200 word abstract, drawings, IPC class, utility model or patent, PCT national phase into Iran, filing checklist for the Intellectual Property Center. Use with the patent drafting suite whenever the work is for Iran or written in Persian. Triggers: ثبت اختراع، اظهارنامه اختراع، ادعانامه، توصیف اختراع، خلاصه اختراع، نقشه اختراع، طبقه‌بندی بین‌المللی، گواهینامه اختراع، نمونه اشیاء مصرفی، مرکز مالکیت معنوی، کارگزار ثبت اختراع، فاز ملی PCT ایران، قانون حمایت از مالکیت صنعتی."
---

# Iranian patent application

Drafting assistance, not legal advice. A licensed patent agent (کارگزار تخصصی ثبت اختراع, Act Art. 145) or an IP lawyer reviews the package before filing. Rules, article numbers and sources are in `references/ir-rules.md`; read it before drafting and quote the article when you apply a rule.

## Law in force

The Industrial Property Protection Act (قانون حمایت از مالکیت صنعتی) of 1 Khordad 1403 has applied since 4 Mordad 1403 (25 July 2024) and repealed the 1386 Act (Art. 150). Until a new executive regulation is approved, the 1387 regulation still applies where it does not conflict with the new Act (Art. 149). Older guides and templates that cite only the 1386 Act must be checked against the new one. Fees, forms and the online system change without notice: confirm them on the office site before telling the user a figure.

## How this works with the drafting suite

The suite (`patent-orchestrator`, `invention-disclosure-intake`, `prior-art-search`, `inventive-point-finder`, `claims-drafter`, `description-writer`, `abstract-writer`, `patent-drawings`, `consistency-checker`, `patent-docx-export`) knows CN, US and PCT. For Iran:

1. **Project.** Create the project with `patent-project-setup` as `PCT` (the closest rule set) and add `target: IR` to `patent.yaml`. This skill overrides the PCT rules wherever Iranian rules differ.
2. **Disclosure.** `invention-disclosure-intake`, interviewing in Persian. Also ask: inventors and owner (Art. 14), whether the invention was commissioned or made by an employee, any public disclosure in the last six months (grace period, Art. 12 note 3), and any earlier filing abroad (priority).
3. **Eligibility.** Screen against Art. 4 exclusions before searching (list in the reference). A new use of a known product or process and methods of diagnosis or treatment are excluded outright; software and business methods only qualify as a technical solution to a technical problem (Art. 1).
4. **Prior art.** `prior-art-search`. Prior art is worldwide and in any form (Art. 12 note 2), so search Espacenet, Patentscope and Google Patents, plus Persian sources: the Iranian patent gazette, theses (ganj.irandoc.ac.ir) and Persian journals (SID, Magiran, Civilica). Record the closest documents with links.
5. **Inventive step.** `inventive-point-finder` with the problem-solution approach; Iran judges inventive step at the filing or priority date (Art. 12 note 4).
6. **Claims, description, abstract, drawings.** Draft in Persian with the rules below. Write each part from the locked disclosure; do not translate an English draft sentence by sentence.
7. **Checks and export.** `consistency-checker`, then a Persian Word package. Build it with the docx and human-voice-writing skills: B Nazanin, full right-to-left, numbered paragraphs, and `layout_check.py --marks --fix` last.

## Drafting rules (regulation 1387, Arts. 10 to 14, applied under Act Art. 149)

**Description (توصیف اختراع)**, in this order, with these headings:
1. عنوان اختراع (same as in the application form)
2. زمینه فنی اختراع
3. مشکل فنی و بیان اهداف اختراع
4. شرح وضعیت دانش پیشین (enough to judge novelty: cite the closest documents found)
5. ارائه راه‌حل برای مشکل فنی همراه با شرح دقیق، کافی و یکپارچه
6. توضیح اشکال و نقشه‌ها (reference numerals of the drawings must be cited)
7. بیان مزایای اختراع نسبت به اختراعات پیشین و تأثیر فنی آن
8. توضیح دست‌کم یک روش اجرایی
9. کاربرد صنعتی (when not obvious from the invention)

Disclosure must let a person of ordinary skill carry it out and give the best mode known to the inventor (Act Art. 17). Anything left out cannot be added later: amendments may not go beyond the description as filed (Act Art. 26).

**Claims (ادعانامه).** Clear and definite, numbered, a reasonable number for the invention, fully supported by the description, technical features stated in positive terms, no "as described above" or "as shown in the drawings" unless unavoidable; where a drawing is needed, put its sheet number and sign in brackets after the claim. Claims may cover a product, a process, a process for making a product, or a combination, provided they share one inventive concept (unity). Without unity the Center asks for divisional applications. Write an independent claim first, then dependent claims that each add one fallback feature ("... مطابق ادعای ۱، که در آن ..."). Keep one term per element across claims, description and drawings.

**Abstract (خلاصه توصیف).** Starts with the title; 70 to 200 words (count them); states the technical field, the problem, the basis of the solution and the main use; formulas if needed; drawing signs in brackets; no statement of value or advantages. It does not limit the scope of protection.

**Drawings.** Black and white line drawings with numbered parts; the same numeral for the same part everywhere.

**Classification.** Give the IPC class of the invention (Act Art. 14, item 7).

## Patent or utility model

A utility model (نمونه اشیاء مصرفی, Act Arts. 74 to 76) covers only a new shape or structure of a product that improves its function: no processes, no chemical substances, compounds or composites. It needs novelty and industrial application, not inventive step, and the Act gives it three years from filing. Recommend a patent when the invention has an inventive step or is a process; consider a utility model for a modest mechanical improvement that needs fast, cheap protection, and say what is given up.

## PCT national phase into Iran

30 months from the priority date; full Persian translation of the description, claims (as filed and as amended), text in drawings and abstract, in electronic form; filing through an agent authorised before the Office; examination within a year of entry, extendable by six months (PCT Applicant's Guide, IR chapter, 2026). Check the current guide before quoting a deadline.

## Filing checklist (to hand to the user)

Application form data: inventors and owner with identity details, title, IPC class, priority claim if any. Files: description, claims, abstract, drawings, all in Persian; assignment or employment documents when the owner is not the inventor; power of attorney when an agent files; for biotechnology or genetic resources, the origin of the biological material (Art. 16). After filing: substantive examination within a year (extendable six months), one month to answer or amend, publication at 18 months, renewal fees from the end of the second year, protection 20 years from filing (Arts. 26, 27, 34, 65).

## Stop and ask

Stop for the user's decision at: the locked disclosure, the eligibility result, the chosen closest prior art, the locked independent claims, and the final package. Never invent test data, technical effects, prior-art documents, fees or deadlines. Mark gaps as `[تأیید مخترع لازم است]`.
