# -*- coding: utf-8 -*-
"""
ساخت فایل Word فصل چهارم از یک فایل مشخصات JSON.

شماره‌گذاری جدول، شکل و معادله را خودکار و پیوسته انجام می‌دهد، پس جهش شماره رخ نمی‌دهد.
سلول‌های تهی را می‌شمارد و در پایان گزارش می‌کند تا هیچ خانه خالی از چشم پنهان نماند.

اجرا:
    python3 build_chapter4_docx.py --spec chapter4_spec.json --out outputs/

ساختار chapter4_spec.json:
{
  "font": "B Nazanin",            # یا B Mitra / B Lotus
  "size": 13,
  "chapter_no": 4,
  "title": "فصل چهارم: تجزیه و تحلیل داده‌ها",
  "filename": "فصل چهارم.docx",
  "blocks": [
    {"type": "heading", "level": 2, "text": "۴-۱. مقدمه"},
    {"type": "para", "text": "متن پیوسته ..."},
    {"type": "table", "caption": "آماره‌های توصیفی متغیرها",
     "header": ["متغیر", "میانگین", "انحراف معیار"],
     "rows": [["رضایت شغلی", 3.412, 0.674]],
     "ltr_cols": [], "source": "منبع: یافته‌های پژوهش"},
    {"type": "figure", "path": "outputs/figures/شکل 4-1.png",
     "caption": "توزیع فراوانی سطح تحصیلات", "width_cm": 12},
    {"type": "equation", "text": "Y = b0 + b1X + e"},
    {"type": "output", "software": "stata", "text": ". regress y x\n..."},
    {"type": "pagebreak"}
  ]
}

اگر caption شماره نداشته باشد، شماره خودکار پیش آن گذاشته می‌شود («جدول ۴-۱. …»).
اگر خودتان شماره نوشته باشید، دست‌نخورده می‌ماند و شمارنده هم جلو می‌رود.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rtl_docx import RTLDoc, fa_num  # noqa: E402

EMPTY = "[■ داده موجود نیست]"


class Builder:
    def __init__(self, spec):
        self.spec = spec
        self.ch = spec.get("chapter_no", 4)
        self.doc = RTLDoc(font=spec.get("font", "B Nazanin"),
                          size=spec.get("size", 13))
        self.n_table = 0
        self.n_figure = 0
        self.n_eq = 0
        self.empty_cells = []   # (شماره جدول، سرستون، سطر)
        self.numbering = []     # برای گزارش پیوستگی شماره‌ها

    # ---------- کمکی ----------

    def _label(self, kind, caption, counter):
        """اگر عنوان از قبل شماره داشته باشد دست نمی‌زند."""
        prefix = {"table": "جدول", "figure": "شکل"}[kind]
        if caption.strip().startswith(prefix):
            self.numbering.append((kind, counter, caption.strip()))
            return caption
        num = f"{fa_num(self.ch)}-{fa_num(counter)}"
        full = f"{prefix} {num}. {caption}"
        self.numbering.append((kind, counter, full))
        return full

    # ---------- بلوک‌ها ----------

    def heading(self, b):
        self.doc.heading(b["text"], level=b.get("level", 2))

    def para(self, b):
        self.doc.para(b["text"], bold=b.get("bold", False))

    def table(self, b):
        self.n_table += 1
        cap = self._label("table", b.get("caption", ""), self.n_table)
        header = b.get("header")
        rows = b.get("rows", [])
        # شمارش سلول‌های تهی پیش از نوشتن
        for ri, r in enumerate(rows):
            for ci, v in enumerate(r):
                if v is None or v == "" or v == EMPTY or v == "[■]":
                    name = header[ci] if header and ci < len(header) else f"ستون {ci+1}"
                    self.empty_cells.append((self.n_table, name, ri + 1))
        self.doc.table(rows, header=header, caption=cap,
                       source=bool(b.get("source", True)),
                       widths=b.get("widths"),
                       ltr_cols=b.get("ltr_cols"))
        if isinstance(b.get("source"), str):
            pass  # منبع پیش‌فرض نوشته شد؛ برای متن سفارشی از بلوک para استفاده کنید

    def figure(self, b):
        self.n_figure += 1
        cap = self._label("figure", b.get("caption", ""), self.n_figure)
        path = b["path"]
        if not os.path.exists(path):
            self.doc.para(f"[■ فایل شکل یافت نشد: {path}]", bold=True)
            self.empty_cells.append((f"شکل {self.n_figure}", "فایل تصویر", path))
            return
        self.doc.figure(path, cap, width_cm=b.get("width_cm", 13))

    def equation(self, b):
        self.n_eq += 1
        num = b.get("number") or f"{fa_num(self.ch)}-{fa_num(self.n_eq)}"
        p = self.doc._rtl_para()
        p.paragraph_format.first_line_indent = None
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.doc._rtl_run(p, f"({num})    ")
        self.doc._rtl_run(p, b["text"], italic=True, font="Times New Roman")

    def output(self, b):
        sw = b.get("software", "").lower()
        if sw:
            names = {"spss": "SPSS", "stata": "Stata", "r": "R",
                     "python": "Python", "smartpls": "SmartPLS"}
            self.doc.para(f"خروجی نرم‌افزار {names.get(sw, sw)}:",
                          first_line_indent=None)
        self.doc.mono_block(b["text"], size=b.get("size", 9))

    def pagebreak(self, b):
        self.doc.page_break()

    # ---------- اجرا ----------

    def run(self, outdir):
        os.makedirs(outdir, exist_ok=True)
        if self.spec.get("title"):
            self.doc.heading(self.spec["title"], level=1)
        handlers = {"heading": self.heading, "para": self.para, "table": self.table,
                    "figure": self.figure, "equation": self.equation,
                    "output": self.output, "pagebreak": self.pagebreak}
        for i, b in enumerate(self.spec.get("blocks", [])):
            t = b.get("type")
            if t not in handlers:
                raise ValueError(f"بلوک {i} نوع ناشناخته دارد: {t}")
            handlers[t](b)
        name = self.spec.get("filename", "فصل چهارم.docx")
        path = os.path.join(outdir, name)
        self.doc.save(path)
        return path

    def report(self):
        lines = [f"جدول: {self.n_table} | شکل: {self.n_figure} | معادله: {self.n_eq}"]
        # پیوستگی شماره‌ها
        for kind, prefix in (("table", "جدول"), ("figure", "شکل")):
            seq = [c for k, c, _ in self.numbering if k == kind]
            if seq and seq != list(range(1, len(seq) + 1)):
                lines.append(f"هشدار: شماره‌های {prefix} پیوسته نیست: {seq}")
        if self.empty_cells:
            lines.append(f"سلول‌های خالی: {len(self.empty_cells)}")
            for t, col, r in self.empty_cells[:40]:
                lines.append(f"  - جدول {t}، ستون «{col}»، سطر {r}")
            if len(self.empty_cells) > 40:
                lines.append(f"  ... و {len(self.empty_cells) - 40} مورد دیگر")
        else:
            lines.append("سلول خالی وجود ندارد.")
        return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", default="outputs")
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    b = Builder(spec)
    path = b.run(a.out)
    print(f"ساخته شد: {path}")
    print(b.report())
    # گزارش یکپارچگی را هم روی دیسک بگذار تا در تحویل بیاید
    rep = os.path.join(a.out, "گزارش یکپارچگی.md")
    with open(rep, "a", encoding="utf-8") as f:
        f.write("\n## بازرسی ساخت فصل\n\n" + b.report() + "\n")
    print(f"گزارش: {rep}")


if __name__ == "__main__":
    main()
