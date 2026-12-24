#!/usr/bin/env python3
"""figure_hq.py - sharp figures for Word, PowerPoint and the PDF made from them.

    python3 figure_hq.py make  fig.svg [--width-cm 15] [--dpi 600] [--out DIR]
    python3 figure_hq.py embed file.docx|pptx --out new.docx  "شکل ۴-۱.png=شکل ۴-۱.embed.svg" ...

make   takes an SVG with live text (the editable original, left untouched) and writes
         <name>.embed.svg  same drawing with letters as outlines: looks the same on every
                           machine, also where B Nazanin is missing
         <name>.png        600 dpi at the printed width, for old Office versions
embed  adds the vector drawing behind a PNG already placed in the file. Word 2016+ and
       PowerPoint show the vector, so it stays sharp at any zoom and in the PDF.

From Python: add_svg(document_part, blip_element, "x.embed.svg").
make needs Chromium (Playwright) and poppler (pdftocairo); embed needs python-docx/python-pptx.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
from lxml import etree

SVG = "http://www.w3.org/2000/svg"
XL = "{http://www.w3.org/1999/xlink}href"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
ASVG = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"


def flatten(path):
    """Replace <use> glyph references by the shapes themselves; Office draws those reliably."""
    tree = etree.parse(path)
    root = tree.getroot()
    ids = {e.get("id"): e for e in root.iter() if isinstance(e.tag, str) and e.get("id")}
    for u in list(root.iter("{%s}use" % SVG)):
        src = ids.get((u.get(XL) or u.get("href") or "").lstrip("#"))
        if src is None:
            continue
        g = etree.Element("{%s}g" % SVG)
        for k, v in u.attrib.items():
            if k not in (XL, "href", "x", "y", "width", "height"):
                g.set(k, v)
        x, y = u.get("x", "0"), u.get("y", "0")
        if (x, y) != ("0", "0"):
            g.set("transform", (g.get("transform", "") + f" translate({x} {y})").strip())
        kids = list(src) if etree.QName(src).localname in ("symbol", "g") else [src]
        for k in kids:
            c = etree.fromstring(etree.tostring(k))
            c.attrib.pop("id", None)
            g.append(c)
        g.tail = u.tail
        u.getparent().replace(u, g)
    tree.write(path, xml_declaration=True, encoding="utf-8")


def size_px(svg):
    root = etree.parse(svg).getroot()
    vb = root.get("viewBox")
    if vb:
        return tuple(float(v) for v in re.split(r"[ ,]+", vb.strip())[2:4])
    return tuple(float(re.match(r"[\d.]+", root.get(k)).group()) for k in ("width", "height"))


def chromium_pdf(svg, w_in, h_in, pdf):
    html = os.path.join(os.path.dirname(pdf), "f.html")
    data = re.sub(r"^\s*<\?xml.*?\?>|<!DOCTYPE[^>]*>", "", open(svg, encoding="utf-8").read(), flags=re.S)
    with open(html, "w", encoding="utf-8") as f:
        f.write(f"<!DOCTYPE html><meta charset=utf-8><style>@page{{size:{w_in}in {h_in}in;margin:0}}"
                f"html,body{{margin:0;height:100%;overflow:hidden}}svg{{display:block;width:{w_in}in!important;"
                f"height:{h_in}in!important}}</style>{data}")
    js = ("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          "const p=await b.newPage();await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);"
          "await p.pdf({path:process.argv[2],preferCSSPageSize:true,printBackground:true,pageRanges:'1'});"
          "await b.close()})().catch(e=>{console.error(e.message);process.exit(1)})")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        if not shutil.which("node"):
            sys.exit("Chromium with Playwright is needed to outline a hand-made SVG")
        subprocess.run(["node", "-e", js, html, pdf], check=True)
        return
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        page = b.new_page()
        page.goto("file://" + html)
        page.pdf(path=pdf, prefer_css_page_size=True, print_background=True, page_ranges="1")
        b.close()


def make(svg, width_cm=15.0, dpi=600, out=None):
    out = out or os.path.dirname(os.path.abspath(svg))
    os.makedirs(out, exist_ok=True)
    base = os.path.join(out, os.path.splitext(os.path.basename(svg))[0])
    w, h = size_px(svg)
    w_in = width_cm / 2.54
    h_in = w_in * h / w
    with tempfile.TemporaryDirectory() as t:
        pdf = os.path.join(t, "f.pdf")
        chromium_pdf(svg, w_in, h_in, pdf)
        subprocess.run(["pdftocairo", "-svg", pdf, base + ".embed.svg"], check=True)
        subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", str(dpi), pdf, base], check=True)
    flatten(base + ".embed.svg")
    # smallest lettering at printed size: below about 7 pt nobody can read it on paper
    sizes = [float(x) for x in re.findall(r"font-size[:=]\s*[\"']?([\d.]+)", open(svg, encoding="utf-8").read())]
    if sizes and min(sizes) * w_in * 72 / w < 7:
        print(f"warning: smallest text is {min(sizes) * w_in * 72 / w:.1f} pt at {width_cm} cm wide")
    return base + ".embed.svg", base + ".png"


def add_svg(part, blip, svg):
    """Attach a vector version to a picture (a:blip) that already shows a PNG."""
    from docx.opc.packuri import PackURI
    try:
        from pptx.opc.package import Part as PPart, PackURI as PUri
    except ImportError:
        PPart = PUri = None
    data = open(svg, "rb").read()
    n, names = 1, {str(p.partname) for p in part.package.iter_parts()}
    folder = "/ppt/media" if str(part.partname).startswith("/ppt") else "/word/media"
    while f"{folder}/vector{n}.svg" in names:
        n += 1
    name = f"{folder}/vector{n}.svg"
    if folder.startswith("/ppt"):
        new = PPart(PUri(name), "image/svg+xml", part.package, data)
    else:
        from docx.opc.part import Part
        new = Part(PackURI(name), "image/svg+xml", data, part.package)
    rid = part.relate_to(new, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    lst = blip.find("{%s}extLst" % A)
    if lst is None:
        lst = etree.SubElement(blip, "{%s}extLst" % A)
    ext = etree.SubElement(lst, "{%s}ext" % A, uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}")
    el = etree.SubElement(ext, "{%s}svgBlip" % ASVG, nsmap={"asvg": ASVG})
    el.set("{%s}embed" % R, rid)


def embed(path, out, pairs):
    """pairs: {png file: svg file}. A picture is recognised by its bytes."""
    want = {open(k, "rb").read(): v for k, v in pairs.items()}
    if path.lower().endswith(".pptx"):
        from pptx import Presentation
        doc = Presentation(path)
        parts = [s.part for s in doc.slides]
        root = lambda p: p._element
    else:
        from docx import Document
        doc = Document(path)
        parts = [doc.part]
        root = lambda p: p.element
    n = 0
    for part in parts:
        for blip in list(root(part).iter("{%s}blip" % A)):
            rid = blip.get("{%s}embed" % R)
            if rid is None or b"svgBlip" in etree.tostring(blip):
                continue
            svg = want.get(part.related_part(rid).blob if hasattr(part, "related_part") else part.related_parts[rid].blob)
            if svg:
                add_svg(part, blip, svg)
                n += 1
    doc.save(out)
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("svg")
    m.add_argument("--width-cm", type=float, default=15.0)
    m.add_argument("--dpi", type=int, default=600)
    m.add_argument("--out")
    e = sub.add_parser("embed")
    e.add_argument("file")
    e.add_argument("--out", required=True)
    e.add_argument("pairs", nargs="+")
    a = ap.parse_args()
    if a.cmd == "make":
        print(*make(a.svg, a.width_cm, a.dpi, a.out), sep="\n")
    else:
        n = embed(a.file, a.out, dict(p.rsplit("=", 1) for p in a.pairs))
        print(f"{n} of {len(a.pairs)} pictures now carry a vector version: {a.out}")
        sys.exit(0 if n >= len(a.pairs) else 1)


if __name__ == "__main__":
    main()
