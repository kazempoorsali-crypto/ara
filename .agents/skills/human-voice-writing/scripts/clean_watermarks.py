#!/usr/bin/env python3
"""Remove hidden Unicode watermark characters, chatbot citation artifacts and
identifying document metadata from .txt/.md/.html/.csv, .docx and .pdf files.

Persian ZWNJ (U+200C) is always preserved. Bidi marks/isolates are preserved
unless --strip-bidi is given, because RTL documents depend on them.

Usage:
  python clean_watermarks.py INPUT -o OUTPUT [--strip-bidi] [--keep-metadata] [--report r.json]
"""
import argparse
import datetime as _dt
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
import zipfile
from collections import Counter
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# ---------------------------------------------------------------- characters
ZWNJ = "‌"
REMOVE_ALWAYS = {
    "​": "zero-width space",
    "⁠": "word joiner",
    "⁡": "invisible function application",
    "⁢": "invisible times",
    "⁣": "invisible separator",
    "⁤": "invisible plus",
    "﻿": "BOM / zero-width no-break space",
    "­": "soft hyphen",
    "᠎": "Mongolian vowel separator",
    "͏": "combining grapheme joiner",
    "￹": "interlinear annotation anchor",
    "￺": "interlinear annotation separator",
    "￻": "interlinear annotation terminator",
    "ᅟ": "Hangul choseong filler",
    "ᅠ": "Hangul jungseong filler",
    "ㅤ": "Hangul filler",
    "ﾠ": "halfwidth Hangul filler",
    "឴": "Khmer inherent AQ",
    "឵": "Khmer inherent AA",
}
SPACE_LIKE = {c: "odd-width/no-break space" for c in
              [" ", " ", " ", " ", " ", " ", " ",
               " ", " ", " ", " ", " ", " ", " ",
               "　"]}
BIDI = {c: "bidi control" for c in
        ["‎", "‏", "؜", "‪", "‫", "‬", "‭",
         "‮", "⁦", "⁧", "⁨", "⁩"]}
LINE_SEPS = {" ": "line separator", " ": "paragraph separator"}
PRIVATE_CHATGPT = re.compile("[\ue200-\ue206]")


def _is_emoji(ch):
    if not ch:
        return False
    cp = ord(ch)
    return (0x1F000 <= cp <= 0x1FAFF or 0x2600 <= cp <= 0x27BF or
            0x2300 <= cp <= 0x23FF or 0x1F1E6 <= cp <= 0x1F1FF or cp == 0x20E3)


def clean_chars(text, strip_bidi=False, newline_ok=True, counts=None):
    counts = counts if counts is not None else Counter()
    out = []
    n = len(text)
    for i, ch in enumerate(text):
        cp = ord(ch)
        if ch == ZWNJ:
            out.append(ch)
            continue
        if ch in REMOVE_ALWAYS:
            counts["hidden: " + REMOVE_ALWAYS[ch]] += 1
            continue
        if ch == "‍":  # ZWJ: keep only inside emoji sequences
            prev = out[-1] if out else ""
            nxt = text[i + 1] if i + 1 < n else ""
            if _is_emoji(prev) or _is_emoji(nxt):
                out.append(ch)
            else:
                counts["hidden: zero-width joiner"] += 1
            continue
        if 0xE0000 <= cp <= 0xE007F:
            counts["hidden: Unicode tag character"] += 1
            continue
        if 0xE0100 <= cp <= 0xE01EF:
            counts["hidden: variation selector supplement"] += 1
            continue
        if 0xFE00 <= cp <= 0xFE0F:
            prev = out[-1] if out else ""
            if prev and unicodedata.category(prev).startswith(("L", "N", "Z", "P")) \
                    and not _is_emoji(prev):
                counts["hidden: variation selector after text"] += 1
                continue
            out.append(ch)
            continue
        if ch in SPACE_LIKE:
            counts["normalized: " + SPACE_LIKE[ch]] += 1
            out.append(" ")
            continue
        if ch in LINE_SEPS:
            counts["normalized: " + LINE_SEPS[ch]] += 1
            out.append("\n" if newline_ok else " ")
            continue
        if ch in BIDI and strip_bidi:
            counts["removed: bidi control"] += 1
            continue
        out.append(ch)
    return "".join(out), counts


# ---------------------------------------------------------------- artifacts
ARTIFACT_PATTERNS = [
    ("contentReference/oaicite", re.compile(r":?contentReference\[oaicite:\d+\]\{index=\d+\}")),
    ("oaicite", re.compile(r"\[oaicite:\d+\]")),
    ("【N†source】 citation", re.compile(r"【[^】\n]{0,60}†[^】\n]{0,60}】")),
    ("cite/turn search marker", re.compile(
        r"[\ue200-\ue206]?(?:cite|filecite|navlist|image_group|entity)?[\ue200-\ue206]?"
        r"(?:turn\d+(?:search|news|view|fetch|file|image|product)\d+[\ue200-\ue206]?)+"
        r"(?:L\d+-L\d+)?[\ue200-\ue206]?")),
    ("filecite marker", re.compile(r"filecite[^\s]{0,40}")),
]
URL_RE = re.compile(r"https?://[^\s<>\"'\)\]]+")
TRACK_VAL = re.compile(r"(chatgpt|openai|perplexity|copilot|gemini|claude)", re.I)
BOILERPLATE = re.compile(
    r"(as an ai language model|as a large language model|as an ai developed by|"
    r"as of my (last )?(knowledge|training) (update|cutoff)|my knowledge cutoff|"
    r"up to my last training update|i (cannot|can't) browse the internet|"
    r"i hope this helps|let me know if you('d| would) like|certainly!|great question|"
    r"\[insert [^\]]+\]|\[your name\]|"
    r"به\s?عنوان یک مدل زبانی|به‌عنوان یک مدل زبانی|به عنوان یک هوش مصنوعی|"
    r"تا تاریخ آخرین به[‌\s]?روزرسانی|امیدوارم (این )?(پاسخ )?مفید باشد|اگر مایل باشید)",
    re.I)


def clean_url(url, counts):
    try:
        parts = urlsplit(url)
    except ValueError:
        return url
    if not parts.query:
        return url
    q = parse_qsl(parts.query, keep_blank_values=True)
    kept = [(k, v) for k, v in q
            if not (k.lower().startswith("utm_") and TRACK_VAL.search(v))]
    if len(kept) == len(q):
        return url
    counts["artifact: AI tracking parameter in URL"] += len(q) - len(kept)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(kept), parts.fragment))


def clean_artifacts(text, counts, findings, where=""):
    removed = False
    for name, pat in ARTIFACT_PATTERNS:
        text, k = pat.subn("", text)
        if k:
            counts["artifact: " + name] += k
            removed = True
    if removed:  # tidy the gaps left where markers were cut out
        text = re.sub(r"(?<=\S) {2,}(?=\S)", " ", text)
        text = re.sub(r" +([.,;:!?،؛؟])", r"\1", text)
    k = len(PRIVATE_CHATGPT.findall(text))
    if k:
        text = PRIVATE_CHATGPT.sub("", text)
        counts["artifact: private-use citation delimiter"] += k
    text = URL_RE.sub(lambda m: clean_url(m.group(0), counts), text)
    for m in BOILERPLATE.finditer(text):
        s = max(0, m.start() - 40)
        findings.append({"where": where, "match": m.group(0),
                         "context": text[s:m.end() + 40].replace("\n", " ")})
    return text


def clean_string(text, args, counts, findings, where="", newline_ok=True):
    text, _ = clean_chars(text, args.strip_bidi, newline_ok, counts)
    return clean_artifacts(text, counts, findings, where)


# ---------------------------------------------------------------- plain text
def process_text(inp, out, args):
    counts, findings = Counter(), []
    with open(inp, "r", encoding="utf-8-sig", errors="strict") as f:
        lines = f.read().split("\n")
    cleaned = [clean_string(l, args, counts, findings, f"line {i+1}") for i, l in enumerate(lines)]
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(cleaned))
    return counts, findings


# ---------------------------------------------------------------- docx
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
TEXT_PARTS = re.compile(r"^word/(document|header\d*|footer\d*|footnotes|endnotes|comments)\.xml$")
RELS_PARTS = re.compile(r"^word/_rels/.*\.rels$")


def _docx_text_part(data, args, counts, findings, name):
    from lxml import etree
    root = etree.fromstring(data)
    for tag in ("t", "instrText", "delText"):
        for el in root.iter("{%s}%s" % (W_NS, tag)):
            if el.text:
                new = clean_string(el.text, args, counts, findings, name, newline_ok=False)
                if new != el.text:
                    el.text = new
                    if new != new.strip():
                        el.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _docx_rels(data, counts):
    from lxml import etree
    root = etree.fromstring(data)
    for rel in root:
        t = rel.get("Target")
        if t and t.startswith("http"):
            new = clean_url(t, counts)
            if new != t:
                rel.set("Target", new)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _docx_core(data, counts):
    from lxml import etree
    root = etree.fromstring(data)
    now = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for el in list(root):
        local = etree.QName(el).localname
        if local in ("creator", "lastModifiedBy", "lastPrinted", "keywords",
                     "description", "category", "contentStatus", "identifier", "version"):
            if (el.text or "").strip():
                counts["metadata: core." + local] += 1
            if local == "lastPrinted":
                root.remove(el)
            else:
                el.text = ""
        elif local == "revision":
            el.text = "1"
            counts["metadata: core.revision reset"] += 1
        elif local in ("created", "modified"):
            el.text = now
            counts["metadata: core." + local + " reset"] += 1
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _docx_app(data, counts):
    from lxml import etree
    root = etree.fromstring(data)
    for el in list(root):
        local = etree.QName(el).localname
        if local in ("Application", "AppVersion", "Company", "Manager", "Template",
                     "HyperlinkBase"):
            if (el.text or "").strip():
                counts["metadata: app." + local] += 1
            root.remove(el)
        elif local == "TotalTime":
            el.text = "0"
            counts["metadata: app.TotalTime reset"] += 1
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def process_docx(inp, out, args):
    counts, findings = Counter(), []
    drop_custom = not args.keep_metadata
    with zipfile.ZipFile(inp) as zin:
        names = zin.namelist()
        tmp_fd, tmp = tempfile.mkstemp(suffix=".docx")
        os.close(tmp_fd)
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                name = item.filename
                data = zin.read(name)
                if drop_custom and name == "docProps/custom.xml":
                    counts["metadata: custom properties part removed"] += 1
                    continue
                if TEXT_PARTS.match(name):
                    data = _docx_text_part(data, args, counts, findings, name)
                elif RELS_PARTS.match(name):
                    data = _docx_rels(data, counts)
                elif drop_custom and name == "docProps/core.xml":
                    data = _docx_core(data, counts)
                elif drop_custom and name == "docProps/app.xml":
                    data = _docx_app(data, counts)
                elif drop_custom and name == "[Content_Types].xml" and "docProps/custom.xml" in names:
                    data = re.sub(rb'<Override[^>]*PartName="/docProps/custom\.xml"[^>]*/>', b"", data)
                elif drop_custom and name == "_rels/.rels" and "docProps/custom.xml" in names:
                    data = re.sub(rb'<Relationship[^>]*Target="docProps/custom\.xml"[^>]*/>', b"", data)
                zout.writestr(item, data)
    shutil.move(tmp, out)
    return counts, findings


# ---------------------------------------------------------------- pdf
def process_pdf(inp, out, args):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject
    counts, findings = Counter(), []
    reader = PdfReader(inp)
    # report (cannot safely edit) hidden characters in the text layer
    for pno, page in enumerate(reader.pages, 1):
        try:
            txt = page.extract_text() or ""
        except Exception:
            continue
        c = Counter()
        clean_chars(txt, False, True, c)
        for k, v in c.items():
            if k.startswith("hidden"):
                counts["pdf text layer (reported, not removed): " + k[8:]] += v
        f2 = []
        clean_artifacts(txt, Counter(), f2, f"page {pno}")
        findings.extend(f2)
    writer = PdfWriter(clone_from=reader)
    if not args.keep_metadata:
        info = reader.metadata or {}
        for k, v in info.items():
            if v:
                counts["metadata: pdf." + str(k).lstrip("/")] += 1
        writer.metadata = None
        root = writer._root_object
        if NameObject("/Metadata") in root:
            del root[NameObject("/Metadata")]
            counts["metadata: XMP stream removed"] += 1
    with open(out, "wb") as f:
        writer.write(f)
    return counts, findings


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--strip-bidi", action="store_true", help="also remove RLM/LRM/ALM and bidi embeddings/isolates")
    ap.add_argument("--keep-metadata", action="store_true", help="do not touch document metadata")
    ap.add_argument("--report", help="write a JSON report here")
    args = ap.parse_args()

    ext = os.path.splitext(args.input)[1].lower()
    if os.path.abspath(args.input) == os.path.abspath(args.output):
        sys.exit("Refusing to overwrite the input; choose a different output path.")
    if ext == ".docx":
        counts, findings = process_docx(args.input, args.output, args)
    elif ext == ".pdf":
        counts, findings = process_pdf(args.input, args.output, args)
    elif ext in (".txt", ".md", ".markdown", ".html", ".htm", ".csv", ".tex", ".json"):
        counts, findings = process_text(args.input, args.output, args)
    else:
        sys.exit(f"Unsupported file type: {ext}")

    report = {"input": args.input, "output": args.output,
              "removed_or_normalized": dict(sorted(counts.items())),
              "boilerplate_to_rewrite_by_hand": findings,
              "note": "Statistical (word-choice) watermarks cannot be detected or removed by this script."}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
