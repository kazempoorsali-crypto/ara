# Installing skills and plugins

Whenever the user asks to install a skill or plugin, install it persistently at project level and commit + push, so it works in every future session:

- Skills: `npx -y skills add <source> [--skill <name>] -y` from the repo root. Files land in `.agents/skills/<name>` and are symlinked into `.claude/skills/`. Review the files (scripts, downloads) before committing. Commit `.agents/`, `.claude/skills/`, and `skills-lock.json`.
- Plugins: `claude plugin install <plugin>@<marketplace> --scope project`. Make sure the marketplace is declared under `extraKnownMarketplaces` in `.claude/settings.json` so fresh sessions can resolve it. Commit `.claude/settings.json`.
- After every skill install or update, run `scripts/unlock-skills.sh`. It strips `disable-model-invocation` / `user-invocable` and "only when explicitly invoked" wording, so Claude uses every skill on its own whenever relevant, without the user invoking it.
- For use in claude.ai chat and Cowork, also package each skill folder as `<name>.zip` (folder at zip root, `SKILL.md` inside) and commit it to the separate orphan branch `skill-zips` (zips at its root), never to the default branch: the site's server pulls the default branch on every update. The user uploads these under Settings → Capabilities → Skills.

# Academic writing

Whenever the user asks to write, rewrite, revise or review a thesis, dissertation, chapter, article, abstract, research report or response to reviewers (Persian or English), use these skills together, without being asked:

- `q1-manuscript-master` for articles, thesis-to-article work and reviewer responses (structure, rigor, data and citation integrity), or `q1-reviewer` when the request is a review or referee report.
- `thesis-chapter4-quant` for a quantitative Chapter 4 or hypothesis testing on a data file.
- `human-voice-writing` from the first draft to the final check, on every piece of prose delivered. The text must be formal and professional but fluent: an academic who has not seen the analysis understands every paragraph on first reading. Follow its order of work, write Persian and English versions separately from one argument map instead of translating, keep Persian text impersonal (no «ما») with simple past for what was done and found, and run `check_flow.py` before delivery. For every Word or PowerPoint file, also follow its `references/layout.md` and run `layout_check.py --marks --fix` last (alignment, RTL, brackets, decimals, sharp figures). It never changes numbers, citations, results or the strength of a claim.

# Persian writing support

Use `persian-writing` automatically for any Persian text, together with the skills above: orthography, نیم‌فاصله, translation in either direction, mixed Persian and English layout, and the final `persian_cleanup.py --edit` / `fa_lint.py --check` pass. The user's preferences and `human-voice-writing` override its defaults: font B Nazanin (B Lotus if asked), not Vazirmatn; academic text stays formal and impersonal (no «ما», simple past for what was done), never colloquial; `layout_check.py --marks --fix` still runs last. Cleanup must not change numbers, citations or quoted text.

# Website motion

Use `reanimate` automatically when a website task asks to reproduce the motion or interaction of a reference (URL, video or gif). Clone movement and layout behaviour only: use the user's own text, images and branding, not the reference site's.
