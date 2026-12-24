#!/usr/bin/env python3
"""layout_check.py - check and repair alignment and direction in Word and PowerPoint.

    python3 layout_check.py file.docx|pptx                      report only
    python3 layout_check.py file.docx --fix out.docx            repair into a new file
        [--profile venue.json] [--lang fa|en|auto] [--keep heading,caption] [--marks]

It decides by the ROLE of each paragraph (title, heading, body, caption, note,
reference, footnote, table cell), not by document, so one tool serves Persian and
English theses, articles, proposals and slides. A venue that wants something else
gets a small JSON profile; the skill itself does not change.

Inside a Persian paragraph it also gives Persian, Latin, brackets, full stops and
numbers their own direction, so brackets do not flip, punctuation does not jump and a
minus stays on the left of its number (invisible marks U+200E/U+200F hold it there).

It never touches the words: it stops if any text would differ. With --marks the digit
and punctuation style may change (0.45 to ۰٫۴۵), never the value. Running it on its
own output changes nothing. Where a document already uses one setting for most
headings, captions or first-line indents, that setting is kept and only the
outliers are brought into line, so a journal template survives.
Needs lxml only.
"""
import argparse, json, re, sys, zipfile
from collections import Counter
from lxml import etree

WN = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
AN = "http://schemas.openxmlformats.org/drawingml/2006/main"
PN = "http://schemas.openxmlformats.org/presentationml/2006/main"
RN = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
MN = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W, A, P, R = ("{%s}" % n for n in (WN, AN, PN, RN))
NS = {"w": WN, "a": AN, "p": PN, "m": MN, "r": RN}

# start = right in Persian, left in English. "auto" cells are decided per column.
DEFAULT = {
    "fa": {"title": "center", "heading": "start", "body": "justify", "caption": "center",
           "note": "start", "reference": "justify", "footnote": "justify", "cell": "auto",
           "slide_title": "start", "slide_body": "start"},
    "en": {"title": "center", "heading": "start", "body": "justify", "caption": "start",
           "note": "start", "reference": "start", "footnote": "justify", "cell": "auto",
           "slide_title": "start", "slide_body": "start"},
    # follow_document: roles where a clear majority in the file beats the default
    "follow_document": ["heading", "caption", "slide_title"],
    "first_line_indent": "majority",      # "majority", "keep", or a number in cm
    "reference_hanging_cm": 1.27,          # 0 leaves references as they are
    "long_cell_chars": 30,                 # a column with longer text is start-aligned
    "min_ppi": 300,
}

PPR = ("pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers "
       "pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE "
       "autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents "
       "suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle "
       "rPr sectPr pPrChange").split()
RPR = ("rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint "
       "noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect "
       "bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath").split()
TBLPR = ("tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc "
         "tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption "
         "tblDescription").split()
SECT = ("headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders "
        "lnNumType pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi rtlGutter "
        "docGrid printerSettings").split()
TCPR = ("cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText "
        "vAlign hideMark").split()

DG = "0-9\u06f0-\u06f9\u0660-\u0669"
# one number, kept in one piece: 0.45  ۰٫۴۵  1,234.5  ۱۲/۳
NUMBER = re.compile("[%s]+(?:[.,/\u066b\u066c][%s]+)*[%%\u066a]?" % (DG, DG))
SIGNED = re.compile("(?:[<>\u2264\u2265]\\s*[-\u2212]?|[-\u2212])(?=[%s])" % DG)
LRM, RLM = "\u200e", "\u200f"
MARKS = re.compile("[\u200e\u200f]")
PAIRS = {"(": ")", "[": "]", "{": "}"}
TO_FA = {ord(str(i)): chr(0x6F0 + i) for i in range(10)}
TO_FA.update({0x660 + i: chr(0x6F0 + i) for i in range(10)})
TO_EN = {c + i: str(i) for i in range(10) for c in (0x6F0, 0x660)}
TO_EN.update({0x66B: ".", 0x66C: ","})
AL = re.compile(r"[\u0620-\u064a\u066e-\u06d3\ufb50-\ufdff\ufe70-\ufeff]")
LA = re.compile(r"[A-Za-z\u00c0-\u024f]")
CAP = re.compile(r"^\s*(جدول|شکل|نمودار|تصویر|نقشه|Table|Figure|Fig\.|Chart|Exhibit)\s*[\(\[]?\s*"
                 r"[0-9\u06f0-\u06f9A-Z]+(\s*[-–.‑:]\s*[0-9\u06f0-\u06f9]+)*", re.I)
NOTE = re.compile(r"^\s*(منبع|منابع داده|یادداشت|توضیح|مأخذ|Note|Notes|Source|Sources)\s*[:.：]", re.I)
REFH = re.compile(r"^\s*(?:[0-9\u06f0-\u06f9.\-\s]*|\(?(?:الف|ب|ج|[A-C])\s*[).\-]\s*)(فهرست منابع|منابع|منابع و مآخذ|منابع فارسی|"
                  r"منابع انگلیسی|منابع لاتین|References|Bibliography|Works Cited)\s*:?\s*$", re.I)
NUM = re.compile(r"^[\s\u200e\u200f\u2066-\u2069\d\u06f0-\u06f9\u0660-\u0669.,٫٬/%٪()\[\]<>=≤≥±+\-–−—*†‡:×■]*$")


def numeric(t):
    """Numbers, ranges and short statistics: ۰٫۱۲ تا ۰٫۴۵, p = 0.016, N = 402, 0.31***"""
    if NUM.match(t):
        return True
    rest = re.sub(r"(?<!\w)(تا|و|to|and)(?!\w)", "", t)
    return (len(t) < 30 and re.search(r"[0-9\u06f0-\u06f9]", t) is not None
            and len(AL.findall(rest)) + len(LA.findall(rest)) <= 2)


def flag(el):
    return el is not None and el.get(W + "val", "1") not in ("0", "false", "off")


def put(parent, tag, order, **attrs):
    """Set a child in schema order (Word can refuse or ignore misplaced ones)."""
    el = parent.find(W + tag)
    if el is None:
        el = etree.Element(W + tag)
        rank = order.index(tag)
        pos = len(parent)
        for i, c in enumerate(parent):
            n = etree.QName(c).localname
            if n in order and order.index(n) > rank:
                pos = i
                break
        parent.insert(pos, el)
    for k, v in attrs.items():
        el.set(W + k, str(v))
    return el


def drop(parent, tag):
    for e in parent.findall(W + tag):
        parent.remove(e)


def reorder(el, order):
    kids = list(el)
    key = lambda c: order.index(etree.QName(c).localname) if etree.QName(c).localname in order else 999
    s = sorted(kids, key=key)
    if s != kids:
        for c in kids:
            el.remove(c)
        el.extend(s)
        return True
    return False


def script(text, default):
    fa, en = len(AL.findall(text)), len(LA.findall(text))
    if fa + en == 0:
        return default
    return "fa" if fa >= 0.2 * (fa + en) else "en"


def directions(text):
    """For Persian text: 'r' or 'l' for every character, as Word needs it marked.

    Word draws brackets, full stops and commas in the direction of the run that holds them,
    so a bracket left in a Latin run comes out mirrored or on the wrong side. Letters decide
    for themselves, a number stays whole, a mark follows Latin only when Latin is on both sides.
    """
    d = [None] * len(text)
    for i, c in enumerate(text):
        if AL.match(c) or c == RLM:
            d[i] = "r"
        elif LA.match(c) or "\u0370" <= c <= "\u03ff":
            d[i] = "l"
    for m in NUMBER.finditer(text):
        persian = re.search("[\u06f0-\u06f9\u0660-\u0669]", m.group())
        for i in range(m.start(), m.end()):
            d[i] = "r" if persian else "l"
    def side(i, step):
        i += step
        while 0 <= i < len(text):
            if d[i]:
                return d[i]
            i += step
        return "r"
    fixed, stack = {}, []
    for i, c in enumerate(text):
        if c in PAIRS:
            stack.append(i)
        elif c in PAIRS.values() and stack and PAIRS[text[stack[-1]]] == c:
            a = stack.pop()
            inside = {x for x in d[a:i] if x}
            tight = a > 0 and d[a - 1] == "l"           # f(x)
            v = "l" if "r" not in inside and (tight or (side(a, -1) == side(i, 1) == "l")) else "r"
            fixed[a] = fixed[i] = v
    for i, v in fixed.items():
        d[i] = v
    base = list(d)
    for i in range(len(text)):
        if base[i] is None:
            a = b = None
            k = i - 1
            while k >= 0 and base[k] is None:
                k -= 1
            a = base[k] if k >= 0 else "r"
            k = i + 1
            while k < len(text) and base[k] is None:
                k += 1
            b = base[k] if k < len(text) else "r"
            d[i] = "l" if a == b == "l" else "r"
    return d


def hold_signs(text):
    """Minus and < > stay on the left of their number inside right-to-left text."""
    out, last = [], 0
    for m in SIGNED.finditer(text):
        i = m.start()
        before = text[:i].rstrip()
        if i < last or text[i - 1:i] == LRM or (before and (
                re.match("[%s]" % DG, before[-1]) or before[-1] in ")]" or
                (before == text[:i] and (AL.match(before[-1]) or LA.match(before[-1]))))):
            continue                                    # a range, a hyphen or already held
        n = NUMBER.match(text, m.end())
        out += [text[last:i], LRM, text[i:n.end()]]
        last = n.end()
        if text[last:].strip() and text[last] != RLM:
            out.append(RLM)
    return "".join(out) + text[last:]


def persian_marks(text, cell=False):
    """Persian digits, decimal sign and punctuation; dates, numbering and Latin are left alone."""
    def one(m):
        t, a, b = m.group(), text[:m.start()].rstrip(" \u00a0\u202f=<>(\u2264\u2265-\u2212\u200e"), text[m.end():].lstrip(" \u00a0\u202f")
        persian = re.search("[\u06f0-\u06f9\u0660-\u0669]", t)
        if not persian and ((a and (LA.match(a[-1]) or "\u0370" <= a[-1] <= "\u03ff")) or (b and LA.match(b[0]))):
            return t                                    # p = 0.05, 2019 Hair
        if re.search(r"(جدول|شکل|نمودار|بخش|فصل|معادله|رابطه|پیوست|نسخه|بند|ماده)[\s\u200c]*(های)?$", a):
            return t.translate(TO_FA) if persian else t
        core = t.rstrip("%\u066a")
        if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?" if not persian else "[%s]{1,3}(,[%s]{3})+([.\u066b][%s]+)?" % (DG, DG, DG), core):
            t = t.replace(",", "\u066c")
        if re.fullmatch("[%s\u066c]+\\.[%s]+" % (DG, DG), t.rstrip("%\u066a")) and (a or cell):
            t = t.replace(".", "\u066b")
        elif re.fullmatch("[\u06f0\u0660]/[%s]+" % DG, core):
            t = t.replace("/", "\u066b")               # ۰/۴۵ can only be a decimal
        elif not persian and "\u066c" not in t and (not cell or re.fullmatch(r"(19|20)\d\d", core)):
            return t                                    # years keep the digits of their source
        return t.translate(TO_FA)
    text = NUMBER.sub(one, text)
    for a, b in ((",", "\u060c"), (";", "\u061b"), ("?", "\u061f")):
        text = re.sub("(?<=[\u0620-\u064a\u066e-\u06d3\u200c)\u00bb])" + re.escape(a) + r"(?=\s|$)",
                      lambda m: b if AL.search(text[max(0, m.start() - 4):m.start()]) else m.group(), text)
    if text.count("(") == text.count(")"):              # )text( typed backwards
        text = re.sub(r"(^|\s)\)([^()]+)\((?=\s|$|[.\u060c\u061b])", r"\1(\2)", text)
    return text


def plain(text):
    """Text with direction marks and digit style taken out, to prove that nothing else changed."""
    t = MARKS.sub("", text).translate(TO_EN)
    return t.translate({0x60C: ",", 0x61B: ";", 0x61F: "?", ord("/"): ".", ord(")"): "("})


class Log:
    def __init__(self):
        self.fixed, self.warn = [], []

    def fix(self, what, text):
        self.fixed.append((what, " ".join(text.split())[:60]))

    def add(self, what, text=""):
        self.warn.append((what, " ".join(text.split())[:80]))


# ------------------------------------------------------------------ Word

class Docx:
    def __init__(self, parts, prof, lang, keep, log, marks=False):
        self.marks = marks
        self.parts, self.prof, self.keep, self.log = parts, prof, keep, log
        self.doc = parts["word/document.xml"]
        self.styles = {}
        self.dp, self.dr = None, None
        st = parts.get("word/styles.xml")
        if st is not None:
            for s in st.iter(W + "style"):
                self.styles[s.get(W + "styleId")] = s
                if s.get(W + "default") == "1" and s.get(W + "type") == "paragraph":
                    self.defstyle = s.get(W + "styleId")
            self.dp = st.find(".//" + W + "pPrDefault/" + W + "pPr")
            self.dr = st.find(".//" + W + "rPrDefault/" + W + "rPr")
        self.defstyle = getattr(self, "defstyle", None)
        self.lang = lang if lang != "auto" else script("".join(self.doc.itertext(W + "t")), "en")

    # effective formatting: paragraph, then its style chain, then defaults
    def chain(self, sid):
        seen = set()
        while sid and sid in self.styles and sid not in seen:
            seen.add(sid)
            s = self.styles[sid]
            yield s
            b = s.find(W + "basedOn")
            sid = b.get(W + "val") if b is not None else None

    def sid(self, p):
        e = p.find(W + "pPr/" + W + "pStyle")
        return e.get(W + "val") if e is not None else self.defstyle

    def pprop(self, p, tag, attr=None):
        srcs = [p.find(W + "pPr")] + [s.find(W + "pPr") for s in self.chain(self.sid(p))] + [self.dp]
        for s in srcs:
            e = s.find(W + tag) if s is not None else None
            if e is not None and (attr is None or e.get(W + attr) is not None):
                return e if attr is None else e.get(W + attr)
        return None

    def rprop(self, r, p, tag):
        rp = r.find(W + "rPr")
        srcs = [rp]
        rs = rp.find(W + "rStyle") if rp is not None else None
        if rs is not None:
            srcs += [s.find(W + "rPr") for s in self.chain(rs.get(W + "val"))]
        srcs += [s.find(W + "rPr") for s in self.chain(self.sid(p))] + [self.dr]
        for s in srcs:
            e = s.find(W + tag) if s is not None else None
            if e is not None:
                return e
        return None

    def style_names(self, p):
        out = []
        for s in self.chain(self.sid(p)):
            n = s.find(W + "name")
            out.append((n.get(W + "val") if n is not None else "").lower())
        return out

    @staticmethod
    def text(p):
        return "".join(t.text or "" for t in p.iter(W + "t")
                       if next(a for a in t.iterancestors(W + "p")) is p)

    def align(self, p):
        jc = self.pprop(p, "jc", "val") or "start"
        return {"left": "start", "both": "justify", "right": "end", "distribute": "justify"}.get(jc, jc)

    def ind(self, p):
        def g(*names):
            for n in names:
                v = self.pprop(p, "ind", n)
                if v is not None:
                    try:
                        return int(float(v))
                    except ValueError:
                        return 0
            return 0
        return g("left", "start"), g("right", "end"), g("firstLine") - g("hanging")

    def mono(self, p):
        for r in p.iter(W + "r"):
            f = self.rprop(r, p, "rFonts")
            if f is not None and re.search(r"consol|courier|mono", f.get(W + "ascii") or "", re.I):
                return True
        return False

    def roles(self):
        """[(paragraph, role, text)] for body paragraphs outside tables and text boxes."""
        out, inrefs, seen_head, seen_title = [], False, False, False
        body = self.doc.find(W + "body")
        paras = [p for p in body.iter(W + "p")
                 if not any(etree.QName(a).localname in ("tbl", "txbxContent") for a in p.iterancestors())]
        for p in paras:
            t = self.text(p)
            names = self.style_names(p)
            lvl = self.pprop(p, "outlineLvl", "val")
            head = (lvl is not None and lvl.isdigit() and int(lvl) < 9) or any(n.startswith("heading") for n in names)
            if re.match(r"^\s*(abstract|چکیده|appendix|پیوست|ضمیمه)\b", t, re.I) and len(t) < 60:
                inrefs = False
            if any(n.startswith(("toc", "table of", "index")) for n in names):
                role = "skip"
            elif p.find(".//" + W + "drawing") is not None or p.find(".//" + W + "pict") is not None:
                role = "skip" if t.strip() else "picture"
            elif not t.strip():
                role = "skip"
            elif any(n == "title" for n in names):
                role, seen_title = "title", True
            elif REFH.match(t) and len(t) < 40:
                role, inrefs = "heading", True
            elif head:
                role, inrefs = "heading", False
            elif p.find(".//" + "{%s}oMath" % MN) is not None and len(t.strip()) < 25:
                role = "skip"
            elif self.mono(p):
                role = "skip"
            elif CAP.match(t) and len(t) < 700 and (
                    any("caption" in n for n in names)
                    # "Table 1 compares ..." is a sentence; "Table 1. Title" is a caption
                    or ((re.match(r"\s*[.:：\-–—|)\]]", t[CAP.match(t).end():]) or
                         (len(t) < 120 and not t.rstrip().endswith("."))) and self.near_exhibit(p))):
                role = "caption"
            elif NOTE.match(t):
                role = "note"
            elif inrefs and re.search(r"[12]\d{3}|[\u06f0-\u06f9]{4}|n\.d\.|بی‌تا|in press|زیر چاپ", t):
                role = "reference"
            elif self.pprop(p, "numPr") is not None:
                role = "list"
            elif len(t) < 300 and self.align(p) == "center" and (
                    any("title" in n for n in names) or
                    all(flag(self.rprop(r, p, "b")) for r in p.iter(W + "r") if r.find(W + "t") is not None)):
                role = "title"                          # e.g. the English title of a Persian article
            elif len(t) >= 110 or (len(t) > 45 and re.search(r"[.!?؟:؛]\s*$", t) and self.align(p) != "center"):
                role = "body"
            else:
                role = "short"
            # a title typed without the Title style: first text of the file, short, bold or large
            if role == "short" and not seen_title and not seen_head and not out and len(t) < 250:
                r = next((r for r in p.iter(W + "r") if r.find(W + "t") is not None), None)
                if r is not None and flag(self.rprop(r, p, "b")):
                    role, seen_title = "title", True
            seen_head = seen_head or role in ("heading", "body")
            if role != "skip":
                out.append((p, role, t))
        return out

    def near_exhibit(self, p):
        for step in ("getnext", "getprevious"):
            e, n = p, 0
            while n < 3:
                e = getattr(e, step)()
                if e is None:
                    break
                n += 1
                if e.tag == W + "tbl" or e.find(".//" + W + "drawing") is not None:
                    return True
                if e.tag == W + "p" and len(self.text(e)) > 250:
                    break
        return False

    # ---- one paragraph
    def set(self, p, role, lang, want, text):
        ppr = p.find(W + "pPr")
        if ppr is None:
            ppr = etree.Element(W + "pPr")
            p.insert(0, ppr)
        rtl_now = flag(self.pprop(p, "bidi"))
        if rtl_now != (lang == "fa"):
            old = self.align(p)
            put(ppr, "bidi", PPR, val="1" if lang == "fa" else "0")
            self.log.fix(f"{role}: direction set to {'right-to-left' if lang == 'fa' else 'left-to-right'}", text)
            if want is None and old in ("start", "end") and role in ("short", "list"):
                want = "start"
        if want and self.align(p) != want:
            was = self.align(p)
            put(ppr, "jc", PPR, val={"start": "left", "end": "right", "justify": "both"}.get(want, want))
            self.log.fix(f"{role}: {was} -> {want}", text)
        if lang == "fa":
            self.runs(p, role)
        elif self.marks and self.lang == "en":
            for e in p.iter(W + "t"):
                if e.text and e.text.translate(TO_EN) != e.text and not AL.search(text):
                    e.text = e.text.translate(TO_EN)
                    self.log.fix("text: English digits and decimal point", e.text)

    def runs(self, p, role=""):
        """Mark every piece of a Persian paragraph with its own direction, splitting mixed runs."""
        ts = [t for t in p.iter(W + "t") if next(a for a in t.iterancestors(W + "p")) is p]
        old = "".join(t.text or "" for t in ts)
        new = [t.text or "" for t in ts]
        # changes are made on the whole paragraph and handed back piece by piece
        if self.marks and role not in ("heading", "reference"):
            full = persian_marks(old, role == "table cell")
            if full != old and len(full) == len(old):
                self.log.fix("text: Persian digits, decimal sign or punctuation", full)
                k = 0
                for i, x in enumerate(new):
                    new[i] = full[k:k + len(x)]
                    k += len(x)
        joined, held = "".join(new), hold_signs("".join(new))
        if held != joined:
            self.log.fix("number: minus or < > held on the left", joined)
            k = 0
            for i, x in enumerate(new):
                buf = ""
                for c in x:
                    while held[k] != c:                 # an added mark
                        buf += held[k]
                        k += 1
                    buf += c
                    k += 1
                new[i] = buf
        for t, x in zip(ts, new):
            if t.text != x:
                t.text = x
        for m in re.finditer("(?<![%s/])[\u06f1-\u06f9][%s]*/[%s]{2,}(?![%s/])" % (DG, DG, DG, DG), "".join(new)):
            self.log.add("slash number: decimal (write \u066b) or a real fraction?", m.group())
        d, k = directions("".join(new)), 0
        for t, x in zip(ts, new):
            mine, k = d[k:k + len(x)], k + len(x)
            r = t.getparent()
            if r.tag != W + "r" or not x:
                continue
            if x.isspace():
                continue
            pieces = []
            for c, m in zip(x, mine):
                if pieces and (pieces[-1][0] == m):
                    pieces[-1][1] += c
                else:
                    pieces.append([m, c])
            if len(pieces) == 1:
                self.run_dir(r, p, pieces[0][0], x)
                continue
            if len([c for c in r if c.tag != W + "rPr"]) > 1:
                continue                                # run also holds a tab, break or note mark
            self.log.fix("run: Persian, Latin, brackets and punctuation given their own direction", x)
            last = r
            for n, (m, c) in enumerate(pieces):
                q = r if n == 0 else etree.fromstring(etree.tostring(r))
                e = q.find(W + "t")
                e.text = c
                e.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                if n:
                    last.addnext(q)
                    last = q
            q = r
            for m, c in pieces:
                self.run_dir(q, p, m, c, quiet=True)
                q = q.getnext()

    def run_dir(self, r, p, want, t, quiet=False):
        now = "r" if flag(self.rprop(r, p, "rtl")) else "l"
        if now == want:
            return
        rpr = r.find(W + "rPr")
        if rpr is None:
            rpr = etree.Element(W + "rPr")
            r.insert(0, rpr)
        # an rtl run is drawn with szCs/bCs/iCs, others with sz/b/i: carry the visible look over
        names = (("sz", "szCs"), ("b", "bCs"), ("i", "iCs"))
        for a, b in (names if want == "r" else [(y, x) for x, y in names]):
            src, dst = self.rprop(r, p, a), self.rprop(r, p, b)
            if a.startswith("sz"):
                if src is not None and (dst is None or dst.get(W + "val") != src.get(W + "val")):
                    put(rpr, b, RPR, val=src.get(W + "val"))
            elif flag(src) != flag(dst):
                put(rpr, b, RPR, val="1" if flag(src) else "0")
        put(rpr, "rtl", RPR, val="1" if want == "r" else "0")
        if not quiet:
            self.log.fix("run: marked " + ("right-to-left" if want == "r" else "left-to-right"), t)

    def set_ind(self, p, start, end, first, role, text):
        if tuple(abs(a - b) <= 12 for a, b in zip(self.ind(p), (start, end, first))) == (True,) * 3:
            return
        ppr = p.find(W + "pPr")
        if ppr is None:
            ppr = etree.Element(W + "pPr")
            p.insert(0, ppr)
        drop(ppr, "ind")
        at = {"left": start, "right": end}
        at["hanging" if first < 0 else "firstLine"] = abs(first)
        put(ppr, "ind", PPR, **at)
        self.log.fix(f"{role}: indent made the same as the rest", text)

    def majority(self, items):
        c = Counter(items)
        if not c:
            return None
        v, n = c.most_common(1)[0]
        return v if n >= 2 and n >= 0.7 * len(items) else None

    def run(self):
        roles = self.roles()
        for p, role, t in roles:
            lang = script(t, self.lang)
            if role in ("caption", "note", "title", "heading", "body", "list") and self.lang == "fa" and AL.search(t):
                lang = "fa"
        # table captions, figure captions and each heading level have their own convention
        kind = lambda p, r, t: (("caption", bool(re.match(r"\s*(جدول|table)", t, re.I))) if r == "caption" else
                                (r, self.pprop(p, "outlineLvl", "val") or self.sid(p)))
        follow = {}
        for role in ("heading", "caption"):
            if role in self.prof["follow_document"]:
                groups = {}
                for p, r, t in roles:
                    if r == role:
                        groups.setdefault((kind(p, r, t), script(t, self.lang)), []).append(self.align(p))
                for g, al in groups.items():
                    # "end" is never a convention: it is the right/left mix-up in bidi paragraphs
                    m = self.majority([a for a in al if a != "end"])
                    if m and m != "justify":
                        follow[g] = m
        bodies = [p for p, r, t in roles if r == "body"]
        fli = self.prof["first_line_indent"]
        firsts = [self.ind(p)[2] for p in bodies]
        first = None
        if isinstance(fli, (int, float)):
            first = round(fli * 567)
        elif fli == "majority" and firsts:
            first = Counter(firsts).most_common(1)[0][0]
            if Counter(firsts)[first] < 0.5 * len(firsts):
                first = None
                self.log.add("first-line indents vary and no value is used by most paragraphs; set first_line_indent in a profile")
        hang = round((self.prof["reference_hanging_cm"] or 0) * 567)
        used = self.majority([self.ind(p) for p, r, t in roles if r == "reference"])
        refind = used if used and used[2] < 0 else None  # a hanging indent already in use stays
        for p, role, t in roles:
            lang = script(t, self.lang)
            if role in self.keep:
                continue
            if role == "picture":
                if self.align(p) != "center":
                    self.set(p, role, "fa" if flag(self.pprop(p, "bidi")) else "en", "center", "[picture]")
                if any(self.ind(p)):
                    self.set_ind(p, 0, 0, 0, role, "[picture]")
                rule = self.pprop(p, "spacing", "lineRule")
                if rule == "exact":
                    self.log.add("picture sits in a paragraph with exact line spacing and will be cut off")
                continue
            if role == "short" and lang == "en" and self.lang == "fa":
                continue                                # equation, address or name in a Persian file
            want = {"short": None, "list": None}.get(role, "x")
            if want == "x":
                want = follow.get((kind(p, role, t), lang)) or self.prof[lang][role]
            if role == "short" and self.align(p) == "end" and lang == "fa":
                want = "start"
            if role == "heading" and (kind(p, role, t), lang) not in follow and self.align(p) == "center" \
                    and "heading" in self.prof["follow_document"] and self.pprop(p, "outlineLvl", "val") in (None, "0"):
                want = "center"                         # a centred chapter title
            if role == "list" and len(t) >= 110:
                want = self.prof[lang]["body"]
            self.set(p, role, lang, want, t)
            s, e, f = self.ind(p)
            if role in ("title", "caption") and self.align(p) == "center" and (s or e or f):
                self.set_ind(p, 0, 0, 0, role, t)       # an indent pushes centred text off centre
            elif role == "body" and first is not None:
                # block quotations are indented on purpose; only slips under 0.5 cm are removed
                if s < 284 and e < 284:
                    self.set_ind(p, 0, 0, first, role, t)
            elif role == "reference" and self.prof["reference_hanging_cm"] and self.pprop(p, "numPr") is None:
                self.set_ind(p, *(refind or (hang, 0, -hang)), role, t)
            if re.match(r"^[ \u00a0\t]{2,}\S", t):
                self.log.add("indent typed with spaces", t)
            if role == "heading" and not flag(self.pprop(p, "keepNext")):
                put(p.find(W + "pPr"), "keepNext", PPR)
                self.log.fix("heading: kept with the next paragraph", t)
        self.tables()
        self.footnotes()
        self.sections()
        self.settings()
        self.pictures()
        n = 0
        for part in (v for k, v in self.parts.items() if k != "__media__"):
            for tag, order in (("pPr", PPR), ("rPr", RPR), ("tblPr", TBLPR), ("sectPr", SECT), ("tcPr", TCPR)):
                for el in part.iter(W + tag):
                    n += reorder(el, order)
        if n:
            self.log.fix(f"{n} property blocks put in the order Word expects", "")
        empties = 0
        for p in self.doc.find(W + "body").findall(W + "p"):
            blank = not self.text(p).strip() and len(p.findall(".//" + W + "r")) == 0
            empties = empties + 1 if blank else 0
            if empties == 3:
                self.log.add("three or more empty paragraphs in a row used as spacing")

    def tables(self):
        for tbl in self.doc.iter(W + "tbl"):
            rows = tbl.findall(W + "tr")
            if len(rows) < 2 or tbl.find(".//" + W + "tbl") is not None:
                continue                                # layout frames are left alone
            alltext = "".join(tbl.itertext(W + "t"))
            lang = script(alltext, self.lang) if self.lang == "en" else ("fa" if AL.search(alltext) else "en")
            name = " | ".join(self.text(p) for p in rows[0].iter(W + "p"))
            pr = tbl.find(W + "tblPr")
            if pr is None:
                pr = etree.Element(W + "tblPr")
                tbl.insert(0, pr)
            if flag(pr.find(W + "bidiVisual")) != (lang == "fa"):
                drop(pr, "bidiVisual")
                if lang == "fa":
                    put(pr, "bidiVisual", TBLPR)
                self.log.fix("table: column order set for " + ("Persian" if lang == "fa" else "English"), name)
            jc = pr.find(W + "jc")
            if (jc is None or jc.get(W + "val") != "center") and pr.find(W + "tblpPr") is None:
                put(pr, "jc", TBLPR, val="center")
                drop(pr, "tblInd")
                self.log.fix("table: centred on the page", name)
            if "cell" in self.keep:
                continue
            grid = {}
            for i, tr in enumerate(rows):
                col = 0
                for tc in tr.findall(W + "tc"):
                    span = tc.find(W + "tcPr/" + W + "gridSpan")
                    n = int(span.get(W + "val")) if span is not None else 1
                    grid[i, col] = (tc, n)
                    col += n
            heads = 1
            for i, tr in enumerate(rows):
                if flag(tr.find(W + "trPr/" + W + "tblHeader")):
                    heads = i + 1
            ctext = lambda tc: " ".join(self.text(p) for p in tc.iter(W + "p")).strip()
            cols = {}
            for (i, c), (tc, n) in grid.items():
                if i >= heads and n == 1 and ctext(tc):
                    cols.setdefault(c, []).append(ctext(tc))
            for (i, c), (tc, n) in grid.items():
                vals = cols.get(c, [])
                words = [v for v in vals if not numeric(v)]
                rule = self.prof[lang]["cell"]
                if rule != "auto":
                    want = rule
                elif i < heads or n > 1:
                    want = "center"
                elif not words or numeric(ctext(tc)):
                    want = "center"                     # numbers
                elif c == 0 and any(len(v) > 12 for v in words):
                    want = "start"                      # row labels
                else:
                    want = "start" if max(map(len, words)) > self.prof["long_cell_chars"] else "center"
                for p in tc.findall(W + "p"):
                    t = self.text(p)
                    if not t.strip():
                        continue
                    pl = script(t, lang) if len(t) > 30 else lang
                    w2 = want
                    if want == "start" and pl != lang:
                        w2 = "end"                      # a Latin item in a Persian column keeps the column edge
                    self.set(p, "table cell", pl, w2, t)
                    if any(self.ind(p)) and want == "center":
                        self.set_ind(p, 0, 0, 0, "table cell", t)
                tcpr = tc.find(W + "tcPr")
                if tcpr is None:
                    tcpr = etree.Element(W + "tcPr")
                    tc.insert(0, tcpr)
                if tcpr.find(W + "vAlign") is None:
                    put(tcpr, "vAlign", TCPR, val="center")
                    self.log.fix("table cell: centred vertically", ctext(tc))
            for tr in rows:
                trpr = tr.find(W + "trPr")
                if trpr is None:
                    trpr = etree.Element(W + "trPr")
                    pos = 1 if len(tr) and tr[0].tag == W + "tblPrEx" else 0
                    tr.insert(pos, trpr)
                if trpr.find(W + "cantSplit") is None:
                    etree.SubElement(trpr, W + "cantSplit")
                    self.log.fix("table: rows no longer break across pages", name)
            if rows[0].find(W + "trPr/" + W + "tblHeader") is None:
                etree.SubElement(rows[0].find(W + "trPr"), W + "tblHeader")
                self.log.fix("table: header row repeats on the next page", name)

    def footnotes(self):
        for part in ("word/footnotes.xml", "word/endnotes.xml"):
            root = self.parts.get(part)
            if root is None or "footnote" in self.keep:
                continue
            for note in root:
                for p in note.findall(W + "p"):
                    t = self.text(p)
                    if note.get(W + "type"):            # the separator line follows the page side
                        if self.lang == "fa" and not flag(self.pprop(p, "bidi")):
                            self.set(p, "footnote line", "fa", None, "")
                        continue
                    if not t.strip():
                        continue
                    lang = script(t, self.lang)
                    want = self.prof[lang]["footnote"] if len(t) > 100 else "start"
                    self.set(p, "footnote", lang, want, t)

    def sections(self):
        for s in self.doc.iter(W + "sectPr"):
            if self.lang == "fa" and not flag(s.find(W + "bidi")):
                put(s, "bidi", SECT)
                self.log.fix("section set to right-to-left", "")

    def settings(self):
        st = self.parts.get("word/settings.xml")
        if st is None:
            return
        # keep pictures at full resolution when Word saves
        if st.find(W + "doNotAutoCompressPictures") is None:
            e = etree.Element(W + "doNotAutoCompressPictures")
            after = {"characterSpacingControl", "printTwoOnOne", "strictFirstAndLastChars", "noLineBreaksAfter",
                     "noLineBreaksBefore", "savePreviewPicture"}
            before = None
            stop = ("savePreviewPicture doNotValidateAgainstSchema saveInvalidXml ignoreMixedContent "
                    "alwaysShowPlaceholderText doNotDemarcateInvalidXml saveXmlDataOnly useXSLTWhenSaving "
                    "saveThroughXslt showXMLTags alwaysMergeEmptyNamespace updateFields hdrShapeDefaults "
                    "footnotePr endnotePr compat docVars rsids mathPr attachedSchema themeFontLang "
                    "clrSchemeMapping doNotIncludeSubdocsInStats captions readModeInkLockDown smartTagType "
                    "schemaLibrary shapeDefaults doNotEmbedSmartTags decimalSymbol listSeparator").split()
            for c in st:
                if etree.QName(c).localname in stop or etree.QName(c).namespace != WN:
                    before = c
                    break
            before.addprevious(e) if before is not None else st.append(e)
            self.log.fix("picture compression on save turned off", "")
        br = sum(1 for p in self.doc.iter(W + "p") if self.align(p) == "justify"
                 for b in p.iter(W + "br") if b.get(W + "type") in (None, "textWrapping"))
        if br:
            c = st.find(W + "compat")
            if c is not None and c.find(W + "doNotExpandShiftReturn") is None:
                c.insert(0, etree.Element(W + "doNotExpandShiftReturn"))
                self.log.fix("lines ended with Shift+Enter no longer stretch when justified", "")

    def pictures(self):
        rels = self.parts.get("word/_rels/document.xml.rels")
        target = {r.get("Id"): r.get("Target") for r in rels} if rels is not None else {}
        media = self.parts["__media__"]
        for d in self.doc.iter(W + "drawing"):
            ext = d.find(".//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent")
            blip = d.find(".//" + A + "blip")
            if ext is None or blip is None:
                continue
            check_ppi(media.get("word/" + (target.get(blip.get(R + "embed")) or "")), int(ext.get("cx")),
                      b"svgBlip" in etree.tostring(blip), target.get(blip.get(R + "embed")), self.prof, self.log)


def px_width(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big")
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            m = data[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                return int.from_bytes(data[i + 7:i + 9], "big")
            i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return None


def check_ppi(data, cx, vector, name, prof, log):
    if data is None or vector:
        return
    w = px_width(data)
    if w and cx:
        ppi = w / (cx / 914400)
        if ppi < prof["min_ppi"]:
            log.add(f"picture is only {ppi:.0f} ppi at its printed size (needs {prof['min_ppi']}); "
                    "make it again from the source with figure_hq.py, enlarging pixels does not help", name)
        elif data[:2] == b"\xff\xd8":
            log.add("picture is a JPEG; a chart or diagram should be SVG+PNG (photos are fine)", name)


# ------------------------------------------------------------------ PowerPoint

class Pptx:
    """DrawingML alignment is physical: algn="r" is the right side whatever rtl says."""

    def __init__(self, parts, prof, lang, keep, log, marks=False):
        self.marks = marks
        self.parts, self.prof, self.keep, self.log = parts, prof, keep, log
        self.slides = sorted((k for k in parts if re.fullmatch(r"ppt/slides/slide\d+\.xml", k)),
                             key=lambda k: int(re.findall(r"\d+", k)[0]))
        alltext = "".join("".join(parts[k].itertext(A + "t")) for k in self.slides)
        self.lang = lang if lang != "auto" else script(alltext, "en")

    def inherited(self, slide, ptype):
        """Alignment a placeholder gets from its layout, then from the slide master."""
        def follow(part, word):
            rels = self.parts.get(re.sub(r"([^/]+)$", r"_rels/\1.rels", part))
            for r in rels if rels is not None else ():
                if r.get("Type", "").endswith("/" + word):
                    return "ppt/" + r.get("Target").replace("../", "").replace("/ppt/", "")
        same = {"ctrTitle": "title"}
        lay = follow(slide, "slideLayout")
        mas = follow(lay, "slideMaster") if lay else None
        for part in (lay, mas):
            for sp in self.parts[part].iter(P + "sp") if part in self.parts else ():
                ph = sp.find(".//" + P + "ph")
                if ph is not None and same.get(ph.get("type"), ph.get("type", "body")) == same.get(ptype, ptype):
                    e = sp.find(P + "txBody/" + A + "lstStyle/" + A + "lvl1pPr")
                    if e is not None and e.get("algn"):
                        return e.get("algn")
        if mas in self.parts:
            e = self.parts[mas].find(".//" + P + ("titleStyle" if "itle" in ptype and ptype != "subTitle" else "bodyStyle")
                                     + "/" + A + "lvl1pPr")
            return e.get("algn") if e is not None else None

    def para(self, p, role, lang, want, text, base=None):
        """want is start/center/justify, or None to touch the direction only."""
        ppr = p.find(A + "pPr")
        if ppr is None:
            ppr = etree.Element(A + "pPr")
            p.insert(0, ppr)
        rtl = ppr.get("rtl") in ("1", "true")
        if rtl != (lang == "fa") and (lang == "fa" or ppr.get("rtl")):
            ppr.set("rtl", "1" if lang == "fa" else "0")
            self.log.fix(f"{role}: direction set", text)
        cur = ppr.get("algn")
        side = "r" if lang == "fa" else "l"
        if want is None:
            new = side if (cur is None and lang == "fa") or cur == ("l" if lang == "fa" else "r") else cur
        else:
            new = {"start": side, "center": "ctr", "justify": "just"}[want]
        if new != cur and not (cur is None and (new == "l" or new == base)):
            ppr.set("algn", new)
            self.log.fix(f"{role}: {cur or 'inherited'} -> {new}", text)
        if lang == "fa":
            for e in p.iter(A + "t"):
                x = e.text or ""
                y = persian_marks(x, "cell" in role) if self.marks and "title" not in role else x
                y = hold_signs(y)
                if x != y:
                    e.text = y
                    self.log.fix("text: digits, decimal sign or minus put right", y)
            for r in p.findall(A + "r"):
                rpr = r.find(A + "rPr")
                if rpr is None or not AL.search("".join(r.itertext(A + "t"))):
                    continue
                la, cs = rpr.find(A + "latin"), rpr.find(A + "cs")
                if la is not None and (cs is None or cs.get("typeface") != la.get("typeface")):
                    if cs is None:
                        cs = etree.Element(A + "cs")
                        prev = [e for e in (rpr.find(A + "ea"), la) if e is not None][0]
                        prev.addnext(cs)
                    cs.set("typeface", la.get("typeface"))
                    self.log.fix("text: Persian font set for the Persian letters too", "".join(r.itertext(A + "t")))

    def run(self):
        size = self.parts["ppt/presentation.xml"].find(P + "sldSz")
        W0, H0 = int(size.get("cx")), int(size.get("cy"))
        title_align = Counter()
        ptype = lambda sp: next((h.get("type", "body") for h in sp.iter(P + "ph")), None)
        title = lambda sp: ptype(sp) if ptype(sp) in ("title", "ctrTitle") else None
        for k in self.slides:
            for sp in self.parts[k].iter(P + "sp"):
                if title(sp):
                    if k != self.slides[0]:
                        for p in sp.iter(A + "p"):
                            pp = p.find(A + "pPr")
                            if "".join(p.itertext(A + "t")).strip():
                                title_align[(pp.get("algn") if pp is not None else None) or self.inherited(k, "title")] += 1
        for n, k in enumerate(self.slides, 1):
            root = self.parts[k]
            for sp in root.iter(P + "sp"):
                kind = title(sp)
                first_slide = n == 1
                for p in sp.iter(A + "p"):
                    t = "".join(p.itertext(A + "t"))
                    if not t.strip():
                        continue
                    lang = script(t, self.lang)
                    pp = p.find(A + "pPr")
                    cur = pp.get("algn") if pp is not None else None
                    if cur is None and ptype(sp):
                        cur = self.inherited(k, ptype(sp))
                    if ptype(sp) == "subTitle":
                        self.para(p, f"slide {n} subtitle", lang, "center", t, cur)
                    elif kind:
                        if "title" in self.keep or "slide_title" in self.keep:
                            continue
                        major = title_align.most_common(1)[0][0] if title_align else None
                        if first_slide or kind == "ctrTitle":
                            want = "center"
                        elif "slide_title" in self.prof["follow_document"] and major == "ctr":
                            want = "center"
                        else:
                            want = self.prof[lang]["slide_title"]
                        self.para(p, f"slide {n} title", lang, want, t, cur)
                    else:
                        ext = sp.find(P + "spPr/" + A + "xfrm/" + A + "ext")
                        wide = ext is None or int(ext.get("cx")) > 0.45 * W0
                        # centred text in cards, chips and diagrams is a design choice
                        if cur == "ctr":
                            want = "center"
                        elif len(t) > 140 and wide:
                            want = "justify"
                        else:
                            want = self.prof[lang]["slide_body"] if cur else None
                        self.para(p, f"slide {n} text", lang, want, t, cur)
            for tbl in root.iter(A + "tbl"):
                self.table(tbl, n)
            self.edges(root, n, W0, H0)
            self.pictures(root, k, n)

    def table(self, tbl, n):
        alltext = "".join(tbl.itertext(A + "t"))
        lang = "fa" if AL.search(alltext) and self.lang == "fa" else script(alltext, self.lang)
        pr = tbl.find(A + "tblPr")
        if pr is not None and (pr.get("rtl") in ("1", "true")) != (lang == "fa"):
            pr.set("rtl", "1" if lang == "fa" else "0")
            self.log.fix(f"slide {n} table: column order set", alltext)
        rows = tbl.findall(A + "tr")
        cell = lambda tc: " ".join("".join(p.itertext(A + "t")) for p in tc.iter(A + "p")).strip()
        for i, tr in enumerate(rows):
            for c, tc in enumerate(tr.findall(A + "tc")):
                vals = [cell(x.findall(A + "tc")[c]) for x in rows[1:] if len(x.findall(A + "tc")) > c]
                words = [v for v in vals if not numeric(v)]
                t = cell(tc)
                if i == 0 or not words or numeric(t):
                    want = "center"
                elif c == 0 and any(len(v) > 12 for v in words):
                    want = "start"
                else:
                    want = "start" if max(map(len, words)) > self.prof["long_cell_chars"] else "center"
                for p in tc.iter(A + "p"):
                    pt = "".join(p.itertext(A + "t"))
                    if pt.strip():
                        self.para(p, f"slide {n} table cell", lang if want == "start" else script(pt, lang), want, pt)
                tcpr = tc.find(A + "tcPr")
                if tcpr is None:
                    tcpr = etree.SubElement(tc, A + "tcPr")
                if tcpr.get("anchor") is None:
                    tcpr.set("anchor", "ctr")
                    self.log.fix(f"slide {n} table cell: centred vertically", t)

    def edges(self, root, n, W0, H0):
        tree = root.find(".//" + P + "spTree")
        lefts, rights = [], []
        for sp in tree:
            off, ext = sp.find(P + "spPr/" + A + "xfrm/" + A + "off"), sp.find(P + "spPr/" + A + "xfrm/" + A + "ext")
            if off is None or ext is None:
                continue
            x, y, w, h = int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))
            t = "".join(sp.itertext(A + "t"))
            if t.strip() and (x < 0 or y < 0 or x + w > W0 + 1000 or y + h > H0 + 1000):
                self.log.add(f"slide {n}: a text box runs off the slide", t)
            if t.strip():
                lefts.append((x, t))
                rights.append((x + w, t))
        for name, e in (("left", lefts), ("right", rights)):
            e.sort(key=lambda z: z[0])
            for (a, ta), (b, tb) in zip(e, e[1:]):
                if 9000 < b - a < 90000:                # 0.25 to 2.5 mm: a slip, not a design
                    self.log.add(f"slide {n}: {name} edges of two boxes miss each other by {(b - a) / 36000:.1f} mm", f"{ta[:30]} / {tb[:30]}")

    def pictures(self, root, k, n):
        rels = self.parts.get(k.replace("slides/", "slides/_rels/") + ".rels")
        target = {r.get("Id"): r.get("Target") for r in rels} if rels is not None else {}
        for pic in root.iter(P + "pic"):
            blip, ext = pic.find(".//" + A + "blip"), pic.find(P + "spPr/" + A + "xfrm/" + A + "ext")
            if blip is None or ext is None:
                continue
            tg = target.get(blip.get(R + "embed")) or ""
            check_ppi(self.parts["__media__"].get("ppt/" + tg.replace("../", "")), int(ext.get("cx")),
                      b"svgBlip" in etree.tostring(blip), f"slide {n}: {tg}", dict(self.prof, min_ppi=200), self.log)


# ------------------------------------------------------------------ shell

def load(path):
    parts, raw, media = {}, {}, {}
    with zipfile.ZipFile(path) as z:
        order = z.namelist()
        for n in order:
            data = raw[n] = z.read(n)
            if "/media/" in n:
                media[n] = data
            elif re.search(r"\.(xml|rels)$", n) and n.startswith(("word/", "ppt/")):
                parts[n] = etree.fromstring(data, etree.XMLParser(resolve_entities=False, huge_tree=True))
    parts["__media__"] = media
    return parts, raw, order


def words(parts, norm):
    out = []
    for k, v in parts.items():
        if k != "__media__":
            for p in v.iter(W + "p", A + "p"):
                out.append(norm("".join(t.text or "" for t in p.iter(W + "t", A + "t"))))
    return out


def repair(src, out=None, prof=None, lang="auto", keep=(), marks=True):
    """Repair src into out (may be the same path). Returns (document language, log)."""
    parts, raw, order = load(src)
    norm = plain if marks else lambda t: MARKS.sub("", t)
    before = words(parts, norm)
    orig = {k: etree.tostring(v) for k, v in parts.items() if k != "__media__"}
    log = Log()
    cls = Docx if "word/document.xml" in parts else Pptx
    job = cls(parts, prof or json.loads(json.dumps(DEFAULT)), lang, set(keep), log, marks)
    job.run()
    if words(parts, norm) != before:
        sys.exit("stopped: the text would have changed, nothing written")
    if out:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for n in order:
                changed = n in parts and etree.tostring(parts[n]) != orig[n]
                z.writestr(n, etree.tostring(parts[n], xml_declaration=True, encoding="UTF-8", standalone=True)
                           if changed else raw[n])
    return job.lang, log


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--fix", metavar="OUT")
    ap.add_argument("--profile")
    ap.add_argument("--marks", action="store_true",
                    help="also write digits, decimal signs, comma and question mark in the style of the language")
    ap.add_argument("--lang", default="auto", choices=("auto", "fa", "en"))
    ap.add_argument("--keep", default="", help="roles to leave alone, comma separated")
    a = ap.parse_args()
    prof = json.loads(json.dumps(DEFAULT))
    if a.profile:
        for k, v in json.load(open(a.profile, encoding="utf-8")).items():
            if k not in prof:
                sys.exit(f"unknown profile key: {k} (known: {', '.join(prof)})")
            if isinstance(v, dict):
                prof[k].update(v)
                # a rule the venue states outranks the habit of the document
                prof["follow_document"] = [r for r in prof["follow_document"] if r not in v]
            else:
                prof[k] = v
    lang, log = repair(a.file, a.fix, prof, a.lang, filter(None, a.keep.split(",")), a.marks)
    print(f"document language: {lang}")
    tally = Counter(w for w, _ in log.fixed)
    print(f"{'repaired' if a.fix else 'to repair'}: {len(log.fixed)}")
    for w, n in tally.most_common():
        ex = next((t for x, t in log.fixed if x == w and t), "")
        print(f"  {n:4d}  {w}" + (f"   e.g. {ex}" if ex else ""))
    print(f"needs a person: {len(log.warn)}")
    for w, t in log.warn[:40]:
        print(f"  - {w}" + (f": {t}" if t else ""))
    if a.fix:
        print("written:", a.fix)
    sys.exit(1 if log.warn or (log.fixed and not a.fix) else 0)


if __name__ == "__main__":
    main()
