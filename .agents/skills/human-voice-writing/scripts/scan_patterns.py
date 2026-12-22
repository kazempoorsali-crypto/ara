#!/usr/bin/env python3
"""Scan a draft (.txt/.md/.docx) for documented signs of AI-generated writing
in English and Persian, and for leftover chatbot artifacts/hidden characters.

Output is a checklist with locations, not a verdict: single hits are normal in
human writing; clusters are what matter.

Usage:
  python scan_patterns.py FILE [--lang auto|en|fa] [--json report.json] [--max-hits 15]
"""
import argparse
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_watermarks import ARTIFACT_PATTERNS, BOILERPLATE, clean_chars  # noqa: E402

# ------------------------------------------------------------------ English
EN_WORDS = r"""delve|delves|delved|delving|intricate|intricacies|tapestry|pivotal|crucial|vital|
underscore|underscores|underscored|underscoring|showcase|showcases|showcasing|landscape|realm|
foster|fosters|fostering|garner|garnered|garnering|testament|enhance|enhances|enhancing|bolster|
leverage|leveraging|harness|harnessing|embark|unlock|unlocking|unveil|elevate|streamline|robust|
seamless|seamlessly|multifaceted|nuanced|meticulous|meticulously|commendable|noteworthy|invaluable|
paramount|profound|enduring|vibrant|ever-evolving|game-changer|encompassing|plethora|myriad|
interplay|holistic|transformative|groundbreaking|cutting-edge|navigate|navigating"""
EN_WORD_RE = re.compile(r"\b(" + re.sub(r"\s+", "", EN_WORDS) + r")\b", re.I)

EN_PHRASES = {
    "significance cliché": r"\b(plays? an? (vital|crucial|pivotal|key|significant|important|central) role|"
                           r"serves? as a (testament|reminder)|stands? as a|is a testament to|"
                           r"underscor\w* the (importance|significance|need)|highlight\w* the (importance|significance)|"
                           r"reflects? broader|setting the stage|paving the way|pave the way|key turning point|"
                           r"in today'?s (rapidly )?(evolving|changing|fast-paced|digital) (world|landscape|era)|"
                           r"shed(s|ding)? light on|at its core|in the realm of)\b",
    "negative parallelism": r"\b(it'?s not (just|only|merely)? ?[^.;]{1,60}[,;—-]+ ?(it'?s|but)|"
                            r"not only [^.]{1,80} but also|isn'?t (just|merely) [^.]{1,60}(;|—|,) ?it'?s)",
    "trailing -ing analysis": r",\s+(highlighting|underscoring|emphasizing|reflecting|showcasing|"
                              r"contributing to|further enhancing|solidifying|cementing|symbolizing|"
                              r"demonstrating)\b",
    "copula avoidance": r"\b(serves as|stands as|functions as|acts as|boasts)\b",
    "vague attribution": r"\b(experts (say|believe|agree)|studies (show|suggest)|research (shows|suggests)|"
                         r"is widely (regarded|considered|recognized)|has garnered (significant|considerable|widespread) attention)\b",
    "summary / coda": r"(^|\.\s+)(In conclusion|In summary|Overall|Ultimately|In essence|"
                      r"Despite (these|its|the) challenges)\b",
    "false balance": r"\b(on the one hand|on the other hand|while some argue)\b",
    "chatbot voice": r"\b(certainly!|great question|i hope this helps|let me know if|here is (a|the|your) "
                     r"(revised|rewritten|updated)|feel free to)\b",
}
EN_CONNECTIVE = re.compile(r"^(Moreover|Furthermore|Additionally|In addition|Notably|Importantly|"
                           r"Consequently|Thus|Hence|Ultimately|Overall)\b")
EN_TRIPLET = re.compile(r"\b\w+(?:\s\w+)?, \w+(?:\s\w+)?,? and \w+(?:\s\w+)?\b")

# ------------------------------------------------------------------ Persian
FA_PHRASES = {
    "significance cliché": r"(نقش (کلیدی|محوری|حیاتی|بسزایی|مهمی|اساسی|تعیین[‌ ]?کننده(ای)?)[^.؟!]{0,50}ایفا|"
                           r"از اهمیت (ویژه|بالا|بسیار|زیاد)[‌ای]* برخوردار|حائز اهمیت|امری (اجتناب[‌ ]?ناپذیر|ضروری)|"
                           r"گواهی بر|بیانگر اهمیت|اهمیت .{0,20}دوچندان|نقطه عطف|"
                           r"در دنیای (پرشتاب|پیچیده|متغیر|امروز)|در عصر (حاضر|دیجیتال)|راه را هموار|افق[‌ ]?های (تازه|جدید)|"
                           r"پرده (برداشتن|برمی[‌ ]?دارد))",
    "negative parallelism": r"(نه تنها .{1,80}بلکه|صرفاً .{1,50}نیست[،؛ ]+بلکه|فقط .{1,50}نیست[،؛ ]+بلکه)",
    "trailing clause analysis": r"[،,]\s*(که این (امر|موضوع) (نشان[‌ ]?دهنده|بیانگر|حاکی)|امری که|"
                                r"و این خود (نشان|بیانگر))",
    "copula avoidance / passive": r"(به[‌ ]?عنوان .{1,30} عمل می[‌ ]?کند|به شمار می[‌ ]?رود|محسوب می[‌ ]?(شود|گردد)|"
                                  r"مورد (بررسی|استفاده|تحلیل|توجه|ارزیابی)[^.؟!]{0,25} قرار (گرفت|می[‌ ]?گیرد|گرفته|دهد|داد)|"
                                  r"(صورت|انجام) (می[‌ ]?)?(پذیرفت|گرفت|پذیرد|گیرد))",
    "vague attribution": r"(پژوهش[‌ ]?ها نشان می[‌ ]?دهد|صاحب[‌ ]?نظران (بر این باورند|معتقدند)|"
                         r"به[‌ ]?طور گسترده پذیرفته|توجه (بسیاری|زیادی) را به خود جلب)",
    "summary / coda": r"(در مجموع می[‌ ]?توان گفت|به[‌ ]?طور کلی می[‌ ]?توان|در نهایت می[‌ ]?توان|"
                      r"با وجود (این )?چالش[‌ ]?(ها|های موجود))",
    "false balance": r"(از یک سو|از سوی دیگر|برخی (معتقدند|بر این باورند))",
    "filler": r"(لازم به ذکر است|شایان ذکر است|قابل ذکر است|بدون شک|بی[‌ ]?تردید|در این راستا|در راستای)",
    "doublet": r"(بررسی و تحلیل|توسعه و گسترش|اهمیت و ضرورت|بهبود و ارتقا|تقویت و توسعه|شناسایی و تبیین|جامع و یکپارچه)",
    "chatbot voice": r"(حتماً!|سؤال (بسیار )?خوبی|امیدوارم (این )?(پاسخ )?مفید|اگر مایل باشید|در ادامه .{0,30}ارائه می[‌ ]?شود)",
}
FA_CONNECTIVE = re.compile(r"^(همچنین|علاوه بر این|افزون بر این|از سوی دیگر|در این راستا|بنابراین|در واقع|به علاوه)")
TRACK_URL = re.compile(r"utm_[a-z]+=(chatgpt|openai|perplexity|copilot|gemini|claude)[\w.]*", re.I)
FA_TRIPLET = re.compile(r"[؀-ۿ‌]+،\s*[؀-ۿ‌]+\s+و\s+[؀-ۿ‌]+")


def read_paragraphs(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        import docx
        d = docx.Document(path)
        paras = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                for cell in row.cells:
                    paras.extend(p.text for p in cell.paragraphs)
        return paras
    with open(path, encoding="utf-8-sig") as f:
        return f.read().split("\n")


def detect_lang(text):
    ar = len(re.findall(r"[؀-ۿ]", text))
    la = len(re.findall(r"[A-Za-z]", text))
    return "fa" if ar > la else "en"


def sentences(text, lang):
    sep = r"(?<=[.!?؟])\s+" if lang == "en" else r"(?<=[.!?؟])\s+|\n"
    return [s.strip() for s in re.split(sep, text) if len(s.strip().split()) >= 3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--lang", default="auto", choices=["auto", "en", "fa"])
    ap.add_argument("--json")
    ap.add_argument("--max-hits", type=int, default=15)
    a = ap.parse_args()

    paras = read_paragraphs(a.file)
    full = "\n".join(paras)
    lang = detect_lang(full) if a.lang == "auto" else a.lang
    words = len(re.findall(r"\S+", full)) or 1
    hits = defaultdict(list)

    def add(cat, pi, m, text):
        s = max(0, m.start() - 30)
        hits[cat].append({"para": pi + 1, "match": m.group(0).strip(),
                          "context": text[s:m.end() + 30].strip()})

    vocab = Counter()
    conn_runs = 0
    for pi, p in enumerate(paras):
        if not p.strip():
            continue
        # Both languages: English academic text often appears inside Persian docs.
        for m in EN_WORD_RE.finditer(p):
            vocab[m.group(1).lower()] += 1
        groups = dict(EN_PHRASES)
        if lang == "fa" or re.search(r"[؀-ۿ]", p):
            groups.update({"fa: " + k: v for k, v in FA_PHRASES.items()})
        for cat, pat in groups.items():
            for m in re.finditer(pat, p, re.I | re.M):
                add(cat, pi, m, p)
        for name, pat in ARTIFACT_PATTERNS:
            for m in pat.finditer(p):
                add("ARTIFACT: " + name, pi, m, p)
        for m in BOILERPLATE.finditer(p):
            add("ARTIFACT: chatbot boilerplate", pi, m, p)
        for m in TRACK_URL.finditer(p):
            add("ARTIFACT: AI tracking parameter in URL", pi, m, p)
        sents = sentences(p, lang)
        prev = False
        for s in sents:
            cur = bool(EN_CONNECTIVE.match(s) or FA_CONNECTIVE.match(s))
            if cur and prev:
                conn_runs += 1
            prev = cur
    hidden = Counter()
    clean_chars(full, False, True, hidden)

    sents_all = sentences(full, lang)
    lens = [len(s.split()) for s in sents_all]
    cv = round(statistics.pstdev(lens) / statistics.mean(lens), 2) if len(lens) > 3 else None
    em = full.count("—")
    trip = len((FA_TRIPLET if lang == "fa" else EN_TRIPLET).findall(full))
    conn_total = sum(1 for s in sents_all if EN_CONNECTIVE.match(s) or FA_CONNECTIVE.match(s))

    per_k = lambda n: round(1000 * n / words, 1)
    metrics = {
        "language": lang, "words": words, "sentences": len(lens),
        "sentence_length_mean": round(statistics.mean(lens), 1) if lens else None,
        "sentence_length_cv": cv,
        "em_dashes_per_1000_words": per_k(em),
        "triplets_per_1000_words": per_k(trip),
        "connective_openers_share": round(conn_total / len(lens), 2) if lens else None,
        "consecutive_connective_openers": conn_runs,
        "high_risk_english_words_per_1000": per_k(sum(vocab.values())),
        "hidden_characters": {k: v for k, v in hidden.items() if k.startswith("hidden")},
    }
    flags = []
    if cv is not None and cv < 0.35:
        flags.append("Uniform sentence length (CV < 0.35): vary rhythm.")
    if metrics["em_dashes_per_1000_words"] > 3:
        flags.append("Heavy em-dash use.")
    if trip >= 3 and metrics["triplets_per_1000_words"] > 6:
        flags.append("Frequent three-item lists.")
    if metrics["connective_openers_share"] and metrics["connective_openers_share"] > 0.2:
        flags.append("Many sentences open with a connective.")
    if metrics["high_risk_english_words_per_1000"] > 5:
        flags.append("Dense high-risk English vocabulary.")
    if metrics["hidden_characters"]:
        flags.append("Hidden Unicode characters present: run clean_watermarks.py.")
    if any(k.startswith("ARTIFACT") for k in hits):
        flags.append("Chatbot artifacts present: clean and rewrite.")

    report = {"metrics": metrics, "flags": flags, "vocabulary": dict(vocab.most_common()),
              "hits": {k: v[: a.max_hits] for k, v in sorted(hits.items())},
              "hit_counts": {k: len(v) for k, v in sorted(hits.items())}}
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"== {a.file}  [{lang}]  words={words}")
    for k, v in metrics.items():
        print(f"  {k}: {v}")
    print("Flags:" if flags else "Flags: none")
    for f_ in flags:
        print("  -", f_)
    if vocab:
        print("High-risk vocabulary:", ", ".join(f"{w}×{n}" for w, n in vocab.most_common(20)))
    for cat, lst in sorted(hits.items()):
        print(f"\n[{cat}] {len(lst)}")
        for h in lst[: a.max_hits]:
            print(f"  ¶{h['para']}: {h['match']!r} … {h['context']}")


if __name__ == "__main__":
    main()
