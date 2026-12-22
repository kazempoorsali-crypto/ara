#!/usr/bin/env python3
"""check_facts.py - compare numbers and cited years before and after a rewrite.

    python3 check_facts.py original.docx|md|txt revised.docx|md|txt

Lists figures found in only one version, and figures whose count changed.
Persian and Latin digits are treated as equal. A difference is a place to look:
a figure may have been dropped on purpose or repeated. It cannot see a figure
moved to the wrong claim, so still compare meaning. Exit code 1 if a figure
exists in only one version. Standard library only; reads files, writes nothing.
"""
import re, sys, zipfile
from collections import Counter
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DIG = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫−", "01234567890123456789.-")


def text(path):
    if path.lower().endswith(".docx"):
        root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
        return "\n".join("".join(t.text or "" for t in p.iter(W + "t")) for p in root.iter(W + "p"))
    return open(path, encoding="utf-8-sig").read()


def figures(s):
    s = re.sub(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", s).translate(DIG)
    s = re.sub(r"(?<=\d)[٬,](?=\d{3}(?!\d))", "", s)
    return Counter(re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?", s))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    a, b = (figures(text(p)) for p in sys.argv[1:])
    gone, new = sorted(set(a) - set(b)), sorted(set(b) - set(a))
    print("only in original:", "، ".join(gone) or "none")
    print("only in revised: ", "، ".join(new) or "none")
    print("count changed:   ", "، ".join(f"{k} ({a[k]}→{b[k]})" for k in sorted(set(a) & set(b)) if a[k] != b[k]) or "none")
    sys.exit(1 if gone or new else 0)


if __name__ == "__main__":
    main()
