#!/usr/bin/env python3
"""check_flow.py - find passages a reader will struggle to follow (Persian or English).

scan_patterns.py looks for AI cliches. This script looks for the other failure:
text with no cliches that is still telegraphic, overloaded or disconnected.

    python3 check_flow.py draft.docx|draft.md|draft.txt [--lang fa|en|auto] [--max 40] [--json out.json]

Checks, per paragraph (headings, captions, notes, tables, references skipped):
  choppy        3+ short sentences in a row: statements listed, relations missing
  disconnected  3+ sentences in a row with no link to the one before
  numbers       too many figures in one sentence or paragraph
  overlong      sentence too long to parse in one reading
  codes         internal labels (S0, C5, M2...; not H1, R2, Q2, P3) used as words in prose
  citations     paragraph built as a list of sources
  calque        (Persian) phrasing carried over from English
  person        (Persian) first person outside quotations; academic default is impersonal
  tense         (Persian) present-tense procedure or result in method/results sections
  long-par      paragraph too long to hold one idea

Findings are places to reread, not proof of a fault. Exit code is always 0.
Standard library only; reads local files, writes nothing except --json.
"""
import argparse, json, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import Counter

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
FA = "\u0600-\u06FF\u200c"
SKIP_STYLE = re.compile(r"heading|title|caption|bibliograph|^ref|toc|figure|footer|header", re.I)
SKIP_TEXT = re.compile(r"^(\*{0,2}_{0,2})?(یادداشت|جدول|شکل|کلیدواژه|واژگان کلیدی|طبقه‌بندی|Notes?:|Table \d|Figure \d|Keywords|JEL)")
REF_HEAD = re.compile(r"^\W*(منابع|فهرست منابع|references|bibliography|works cited)\W*$", re.I)
ABS_HEAD = re.compile(r"^\W*(چکیده|abstract)\W*$", re.I)

LINK_EN = r"(this|these|that|those|such|it|its|they|their|he|she|here|there|both|neither|either|each|one|another|the (?:same|former|latter|other|second|first|third|result|reason|difference)|but|and|so|yet|or|however|because|since|although|though|while|whereas|when|if|as|for example|for instance|therefore|thus|hence|then|instead|in contrast|by contrast|even|still|also|only|first|second|third|finally|next|after|before|to (?:do|see|test|check|answer)|in (?:other words|short|practice|that|this|these|those|both))\b"
LINK_FA = r"(این|آن|همین|همان|چنین|چنان|اما|ولی|پس|زیرا|چون|چراکه|بنابراین|در نتیجه|از این|از همین|به این|به همین|به بیان|به عبارت|یعنی|برای مثال|برای نمونه|مثلا|با این|با آن|با همه|بااین|در مقابل|در عوض|در این|در آن|در چنین|در هر دو|در حالی|هرچند|اگرچه|گرچه|البته|نخست|اول|دوم|سوم|چهارم|سپس|پس از|پیش از|وقتی|اگر|هر دو|هر یک|هیچ|دلیل|علت|نتیجه|به‌ویژه|حتی|نیز|و |برعکس|سرانجام|در پایان|همچنین|از سوی|به کمک)"
CALQUE_FA = [
    (r"به (?:سوی |سمت |جهتی |سویی )?[^.،؛]{0,20}اشاره می‌کن", "points to → «نشان می‌دهد» یا خود نتیجه"),
    (r"به (?:بررسی|مطالعه|مطالعهٔ|تحلیل|ارزیابی|تبیین) [^.؛]{3,120}(?:می‌پردازد|پرداخت|پرداخته است)", "investigates → «… را بررسی کرد»"),
    (r"(?:^|[.؛] )(?:\S+ ){1,3}(?:اهمیت دارد|مهم است|گویاست)\.", "X matters. → بگویید چرا و چقدر"),
    (r"موضعی? نمی‌گیر", "takes no position → «دربارهٔ … داوری نمی‌شود»"),
    (r"قادر به [^.؛]{2,60}(?:است|می‌باشد|نیست|بود)", "is able to → «می‌تواند»"),
    (r"در تلاش (?:است|هستیم|بود)", "is trying to → «هدف … است»"),
    (r"دارای [^.؛]{2,40}می‌باش", "has → «دارد»"),
    (r"در پایان روز|نگاهی بینداز|تصویر معکوس|نقش بازی می‌کن|روی میز (?:است|قرار)", "اصطلاح ترجمه‌شده → مستقیم بگویید"),
    (r"(?:یافته‌ها|نتایج|داده‌ها) (?:پیشنهاد|استدلال) می‌(?:ده|کن)", "findings suggest → «یافته‌ها نشان داد»"),
    (r"حمایت(?:ی)? (?:را )?(?:برای|از) (?:فرضیه|این فرضیه)", "support for the hypothesis → «فرضیه تأیید شد»"),
]
Z = "[\u200c ]?"
_ST = r"(?:کرد|داد|گرفت|برد|بست|ساخت|یافت|پرداخت|دید|گفت|نوشت|آورد|گذاشت|سنجید|خواست|توانست|داشت|آزمود|رسید|شد|بود|نامید|دانست|نهاد)"
FIRST_FA = re.compile(rf"(?<![{FA}])(?:ما|اینجانب|بنده|(?:ن?می){Z}(?!مستقیم)[{FA}]{{2,}}(?:یم)|{_ST}یم|{_ST}ه{Z}ایم|به نظر من)(?![{FA}])")
QUOTE_FA = re.compile(r"«[^»]*»")
SEC_PAST = re.compile(r"روش|یافته|نتایج|طرح پژوهش|جامعه|نمونه")
SEC_OTHER = re.compile(r"مقدمه|پیشینه|مبانی|چارچوب|بحث|نتیجه|پیشنهاد|محدودیت|بیان مسئله")
PRES_FA = re.compile(rf"(?:استفاده|گردآوری|جمع{Z}آوری|انتخاب|توزیع|اجرا|تحلیل|سنجیده|آزمون|برآورد|تأیید|رد) می{Z}(?:شود|شوند|گردد|کنیم)(?![{FA}])")
STOP = set("the a an of in on to for and or is are was were be by with from at as that this it its we our their not than which who more less most between over under after before because can may".split()) | set("از به در با را که و این آن است بود شد می برای تا بر یا هم نیز هر یک دو سه شده کرد کند دارد دارند ندارد باشد شود شوند بیشتر کمتر نه ما اگر چه یعنی میان پس پیش".split())
LIM = {"fa": dict(short=9, long=40, sent_num=4, par_num=10, abs_num=10, cites=7, par=220),
       "en": dict(short=9, long=38, sent_num=4, par_num=10, abs_num=10, cites=7, par=220)}


def docx_paras(path):
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    body = root.find(W + "body")
    for p in body.findall(W + "p"):
        st = p.find(f"{W}pPr/{W}pStyle")
        ital = "".join(t.text or "" for t in p.iter(W + "t")).strip()
        if ital:
            yield (st.get(W + "val") if st is not None else ""), ital


def text_paras(path):
    raw = open(path, encoding="utf-8").read()
    raw = re.sub(r"```.*?```", "", raw, flags=re.S)
    for block in re.split(r"\n\s*\n", raw):
        b = block.strip()
        if not b or b.startswith("|") or re.match(r"^[-*_]{3,}$", b):
            continue
        if b.startswith("#"):
            yield "heading", b.lstrip("# ")
        else:
            yield "", " ".join(b.split())


def load(path):
    """Prose paragraphs as (index, is_abstract, section, text), stopping at the reference list."""
    src = docx_paras(path) if path.lower().endswith(".docx") else text_paras(path)
    in_abs, sec = False, ""
    for i, (style, text) in enumerate(src):
        if REF_HEAD.match(text):
            break
        if len(text.split()) < 12 and not re.search(r"[.؟?!:؛]$", text):
            if SEC_PAST.search(text) and not SEC_OTHER.search(text):
                sec = "past"
            elif SEC_OTHER.search(text):
                sec = ""
        if ABS_HEAD.match(text):
            in_abs = True
            continue
        if SKIP_STYLE.search(style) and len(text.split()) < 60:
            in_abs = False
            continue
        if SKIP_TEXT.match(text) or len(text.split()) < 12:
            continue
        yield i, in_abs, sec, text


def split_sentences(t):
    t = re.sub(r"\b(et al|e\.g|i\.e|vs|cf|Fig|Eq|No|Dr|p|pp)\.", lambda m: m.group(0)[:-1] + "\u0001", t)
    return [s.replace("\u0001", ".").strip() for s in re.split(r"(?<=[.!?؟])\s+(?=[A-Z\"“«(\u0600-\u06FF])", t) if s.strip()]


CITE = re.compile(r"\([^()]*?(?:1[3-9]\d\d|20\d\d|[۱][۳-۹][۰-۹]{2}|۲۰[۰-۹]{2})[a-z]?[^()]*\)")
YEAR = re.compile(r"(?<![\d۰-۹٫.])(?:1[3-9]\d\d|20\d\d|۱[۳۴][۰-۹]{2}|۲۰[۰-۹]{2})(?![\d۰-۹٫.])")
NUM = re.compile(r"[\d۰-۹]+(?:[.,٫٬][\d۰-۹]+)*")


def is_cite(m):
    return bool(re.search(r"[A-Za-z\u0600-\u06FF]{3,}\W+(?:\S+\W+){0,3}?[\d۰-۹]{4}", m)) and not re.search(r"[٫%٪]|\d\.\d", m)


def strip_cites(s):
    return CITE.sub(lambda m: " " if is_cite(m.group(0)) else m.group(0), s)


def count_numbers(s):
    s = YEAR.sub(" ", strip_cites(s))
    s = re.sub(r"(?:جدول|شکل|بخش|رابطه|معادله|Table|Figure|Section|Equation|Eq\.?)\s*[\d۰-۹][\d۰-۹.\-]*", " ", s)
    s = re.sub(r"\b[A-Za-z]+\d+\w*", " ", s)
    return len(NUM.findall(s))


def content(s, lang):
    ws = re.findall(rf"[{FA}]+|[A-Za-z][A-Za-z'’-]+", s.lower())
    out = set()
    for w in ws:
        if w in STOP or len(w) < 3:
            continue
        w = re.sub(r"\u200c?(ها|های|هایی|تر|ترین|ی|اش|شان)$", "", w) if lang == "fa" else re.sub(r"(ing|ed|es|s|ly)$", "", w)
        out.add(w[:6])
    return out


def runs(flags, n):
    start = None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start >= n:
                yield start, i
            start = None


def check(path, lang="auto"):
    paras = list(load(path))
    if lang == "auto":
        j = " ".join(t for *_, t in paras)
        lang = "fa" if len(re.findall(f"[{FA}]", j)) > len(re.findall("[A-Za-z]", j)) else "en"
    L, link = LIM[lang], re.compile(LINK_FA if lang == "fa" else LINK_EN, re.I)
    out, nsent, nwords = [], 0, 0

    def add(kind, i, snip, why):
        out.append(dict(kind=kind, paragraph=i, text=snip[:170], why=why))

    for i, is_abs, sec, t in paras:
        ss = split_sentences(t)
        lens = [len(strip_cites(s).split()) for s in ss]
        nsent += len(ss); nwords += sum(lens)
        for a, b in runs([n <= L["short"] for n in lens], 3):
            add("choppy", i, " ".join(ss[a:b]), f"{b-a} short sentences in a row; join them by cause, contrast or result")
        cs = [content(s, lang) for s in ss]
        loose = [False] + [not (link.match(ss[k].lstrip("«\"“(*_ ")) or cs[k] & cs[k - 1]) for k in range(1, len(ss))]
        for a, b in runs(loose, 3):
            add("disconnected", i, " ".join(ss[a - 1:b]), f"{b-a} sentences do not pick up anything from the one before")
        for s, n in zip(ss, lens):
            if n > L["long"]:
                add("overlong", i, s, f"{n} words")
            k = count_numbers(s)
            if k > L["sent_num"]:
                add("numbers", i, s, f"{k} figures in one sentence; keep the one that carries the point, move the rest to a table")
        k, cap = count_numbers(t), L["abs_num" if is_abs else "par_num"]
        if k > cap:
            add("numbers", i, t, f"{k} figures in one {'abstract' if is_abs else 'paragraph'} (guide: {cap})")
        codes = [c for c in re.findall(r"\b[A-Z]{1,2}\d{1,2}[a-z]?\b", strip_cites(t))
                 if not re.match(r"(?:H\d+[a-z]?|[RQFfI]2|F1|Q[1-4]|P\d+|G(?:7|20))$", c)]
        if codes:
            add("codes", i, t, "labels in prose: " + ", ".join(sorted(set(codes))) + "; use a descriptive name")
        nc = sum(len(re.split("[;؛]", m)) for m in CITE.findall(t) if is_cite(m))
        if nc > L["cites"]:
            add("citations", i, t, f"{nc} sources; fine if they share one finding; if each is summarised in turn, rebuild around the question")
        if lang == "fa":
            for pat, why in CALQUE_FA:
                m = re.search(pat, t)
                if m:
                    add("calque", i, t[max(0, m.start() - 50):m.end() + 30], why)
            q = QUOTE_FA.sub(" ", t)
            fp = sorted({m.group(0) for m in FIRST_FA.finditer(q)})
            if fp:
                add("person", i, q, "first person: " + "، ".join(fp[:6]) + "; use impersonal wording unless the journal or user wants it")
            if sec == "past":
                for m in PRES_FA.finditer(q):
                    add("tense", i, q[max(0, m.start() - 80):m.end() + 5], "present tense for something done or found; use simple past (keep present for definitions and formulas)")
        if sum(lens) > L["par"]:
            add("long-par", i, t, f"{sum(lens)} words; probably more than one idea")
    return dict(lang=lang, paragraphs=len(paras), sentences=nsent, words=nwords,
                mean_sentence=round(nwords / max(nsent, 1), 1),
                counts=dict(Counter(f["kind"] for f in out)),
                flagged_paragraphs=len({f["paragraph"] for f in out}), findings=out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--lang", default="auto", choices=["auto", "fa", "en"])
    ap.add_argument("--max", type=int, default=40, help="findings to print"); ap.add_argument("--json")
    a = ap.parse_args()
    r = check(a.file, a.lang)
    print(f"{a.file} [{r['lang']}] {r['words']} words, {r['sentences']} sentences (mean {r['mean_sentence']}), "
          f"{r['flagged_paragraphs']}/{r['paragraphs']} paragraphs flagged")
    print("counts:", ", ".join(f"{k}={v}" for k, v in sorted(r["counts"].items(), key=lambda x: -x[1])) or "none")
    for f in r["findings"][:a.max]:
        print(f"\n¶{f['paragraph']} {f['kind']}: {f['why']}\n   {f['text']}")
    if len(r["findings"]) > a.max:
        print(f"\n... {len(r['findings']) - a.max} more (--max)")
    if a.json:
        json.dump(r, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
