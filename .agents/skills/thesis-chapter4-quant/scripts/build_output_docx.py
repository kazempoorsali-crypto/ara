# -*- coding: utf-8 -*-
"""
ساخت Chapter4_Analysis.docx — نتایج محاسبه‌شده با ظاهر و چیدمان نرم‌افزار انتخابی.

قاعده‌ای که نقض نمی‌شود: اعداد ورودی این اسکریپت باید از محاسبه واقعی روی داده کاربر آمده
باشند. این اسکریپت فقط لایه نمایش است. سرصفحه فایل صریحاً می‌گوید محاسبه با چه چیزی انجام
شده تا کسی خروجی را با نشست واقعی نرم‌افزار اشتباه نگیرد.

اجرا:
    python3 build_output_docx.py --results results.json --software spss --out outputs/

ساختار results.json: فهرستی از بلوک‌ها
[
  {"kind":"spss_table","caption":"Group Statistics",
   "header":["","N","Mean","Std. Deviation","Std. Error Mean"],
   "rows":[["Male",112,3.41,0.674,0.064],["Female",98,3.66,0.601,0.061]],
   "footnotes":["a. Dependent Variable: satisfaction"]},

  {"kind":"stata_regress","depvar":"satisfaction",
   "nobs":210,"fstat":44.31,"fdf":[1,208],"prob_f":0.0000,
   "r2":0.1757,"r2_adj":0.1717,"root_mse":0.6452,
   "ss_model":18.442,"ss_resid":86.551,"ss_total":104.993,
   "coefs":[{"name":"commitment","b":0.4123,"se":0.0619,"t":6.66,"p":0.000,
             "ci":[0.2903,0.5343]},
            {"name":"_cons","b":1.8442,"se":0.2431,"t":7.59,"p":0.000,
             "ci":[1.3650,2.3234]}]},

  {"kind":"r_lm","formula":"satisfaction ~ commitment",
   "resid_quantiles":[-1.842,-0.431,0.021,0.455,1.913],
   "coefs":[{"name":"(Intercept)","b":1.8442,"se":0.2431,"t":7.586,"p":1.2e-12},
            {"name":"commitment","b":0.4123,"se":0.0619,"t":6.661,"p":2.3e-10}],
   "rse":0.6452,"rse_df":208,"r2":0.1757,"r2_adj":0.1717,
   "fstat":44.31,"fdf":[1,208],"prob_f":1.2e-10},

  {"kind":"raw","title":"ARCH-LM test","text":"..."},
  {"kind":"note","text":"توضیح فارسی بین دو بلوک خروجی"}
]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rtl_docx import RTLDoc  # noqa: E402
from docx.shared import Pt   # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402


def fmt(v, d=3):
    """قالب‌بندی به سبک نرم‌افزارهای آماری: نقطه اعشار لاتین، تهی با نشانگر."""
    if v is None:
        return "[■]"
    if isinstance(v, str):
        return v
    if isinstance(v, int):
        return str(v)
    return f"{v:.{d}f}"


def sig(p):
    """SPSS مقدار کمتر از ۰٫۰۰۰۵ را .000 چاپ می‌کند."""
    if p is None:
        return "[■]"
    return ".000" if p < 0.0005 else f"{p:.3f}".lstrip("0")


def stars(p):
    if p is None:
        return ""
    return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 \
        else "." if p < 0.1 else ""


class OutputDoc:
    def __init__(self, software, engine_note, font="B Nazanin"):
        self.software = software.lower()
        self.d = RTLDoc(font=font, size=12)
        self._header(engine_note)

    def _header(self, engine_note):
        names = {"spss": "IBM SPSS Statistics", "stata": "Stata", "r": "R",
                 "python": "Python", "smartpls": "SmartPLS"}
        self.d.heading(f"خروجی تحلیل — سبک {names.get(self.software, self.software)}",
                       level=1)
        self.d.para(engine_note, first_line_indent=None)
        self.d.para(
            "جدول‌ها و بلوک‌های زیر با چیدمان و قالب گزارش‌دهی همان نرم‌افزار ارائه شده‌اند. "
            "این فایل گزارش نتایج است، نه لاگ یک نشست واقعی نرم‌افزار؛ اسکریپت بازتولید در "
            "کنار همین فایل تحویل داده شده است.", first_line_indent=None)

    # ---------- SPSS ----------

    def spss_table(self, b):
        """جدول سبک Viewer: عنوان بالا، سرستون سایه‌دار، پانویس زیر جدول."""
        p = self.d.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(b.get("caption", ""))
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)

        header = b.get("header", [])
        rows = [[fmt(v) for v in row] for row in b.get("rows", [])]
        t = self.d.doc.add_table(rows=0, cols=len(header))
        t.style = "Table Grid"
        cells = t.add_row().cells
        for i, h in enumerate(header):
            self.d._fill_cell(cells[i], h, bold=True, ltr=True, shade="E8E8E8")
        for row in rows:
            cs = t.add_row().cells
            for i, v in enumerate(row):
                self.d._fill_cell(cs[i], v, ltr=True)
        for note in b.get("footnotes", []):
            np_ = self.d.doc.add_paragraph()
            np_.alignment = WD_ALIGN_PARAGRAPH.LEFT
            np_.paragraph_format.space_after = Pt(0)
            nr = np_.add_run(note)
            nr.font.name = "Times New Roman"
            nr.font.size = Pt(8.5)

    # ---------- Stata ----------

    def stata_regress(self, b):
        n = b.get("nobs")
        f1, f2 = b.get("fdf", [None, None])
        ssm, ssr, sst = b.get("ss_model"), b.get("ss_resid"), b.get("ss_total")
        dfm = f1 if f1 is not None else None
        dfr = f2 if f2 is not None else None
        dft = (dfm + dfr) if (dfm is not None and dfr is not None) else None
        ms = lambda ss, df: fmt(ss / df, 6) if (ss is not None and df) else "[■]"

        L = []
        L.append(f". regress {b.get('depvar','')} "
                 + " ".join(c["name"] for c in b.get("coefs", [])
                            if c["name"] != "_cons"))
        L.append("")
        L.append("      Source |       SS           df       MS      "
                 f"Number of obs   = {fmt(n,0):>9}")
        L.append("-------------+----------------------------------   "
                 f"F({fmt(dfm,0)}, {fmt(dfr,0)}){'':<5}= {fmt(b.get('fstat'),2):>9}")
        L.append(f"       Model | {fmt(ssm,6):>11} {fmt(dfm,0):>8} {ms(ssm,dfm):>11}   "
                 f"Prob > F        = {fmt(b.get('prob_f'),4):>9}")
        L.append(f"    Residual | {fmt(ssr,6):>11} {fmt(dfr,0):>8} {ms(ssr,dfr):>11}   "
                 f"R-squared       = {fmt(b.get('r2'),4):>9}")
        L.append("-------------+----------------------------------   "
                 f"Adj R-squared   = {fmt(b.get('r2_adj'),4):>9}")
        L.append(f"       Total | {fmt(sst,6):>11} {fmt(dft,0):>8} {ms(sst,dft):>11}   "
                 f"Root MSE        = {fmt(b.get('root_mse'),4):>9}")
        L.append("")
        dv = (b.get("depvar") or "")[:12]
        L.append(f"{dv:>12} | Coefficient  Std. err.      t    P>|t|     "
                 "[95% conf. interval]")
        L.append("-------------+----------------------------------------"
                 "------------------------")
        for c in b.get("coefs", []):
            ci = c.get("ci") or [None, None]
            L.append(f"{c['name'][:12]:>12} | {fmt(c.get('b'),7):>11} "
                     f"{fmt(c.get('se'),7):>10} {fmt(c.get('t'),2):>7} "
                     f"{fmt(c.get('p'),3):>8}  {fmt(ci[0],7):>10} {fmt(ci[1],7):>10}")
        L.append("-------------+----------------------------------------"
                 "------------------------")
        self.d.mono_block("\n".join(L), size=8.5)

    # ---------- R ----------

    def r_lm(self, b):
        q = b.get("resid_quantiles", [None] * 5)
        L = []
        L.append("> summary(model)")
        L.append("")
        L.append("Call:")
        L.append(f"lm(formula = {b.get('formula','')})")
        L.append("")
        L.append("Residuals:")
        L.append("     Min       1Q   Median       3Q      Max ")
        L.append("".join(f"{fmt(v,4):>9}" for v in q))
        L.append("")
        L.append("Coefficients:")
        L.append("             Estimate Std. Error t value Pr(>|t|)    ")
        for c in b.get("coefs", []):
            pv = c.get("p")
            ptxt = "< 2e-16" if (pv is not None and pv < 2e-16) else (
                f"{pv:.2e}" if (pv is not None and pv < 0.001) else fmt(pv, 5))
            L.append(f"{c['name']:<12} {fmt(c.get('b'),5):>8} {fmt(c.get('se'),5):>10} "
                     f"{fmt(c.get('t'),3):>7} {ptxt:>8} {stars(pv)}")
        L.append("---")
        L.append("Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1")
        L.append("")
        L.append(f"Residual standard error: {fmt(b.get('rse'),4)} on "
                 f"{fmt(b.get('rse_df'),0)} degrees of freedom")
        L.append(f"Multiple R-squared:  {fmt(b.get('r2'),4)},\tAdjusted R-squared:  "
                 f"{fmt(b.get('r2_adj'),4)} ")
        f1, f2 = b.get("fdf", [None, None])
        pf = b.get("prob_f")
        pft = f"{pf:.3e}" if (pf is not None and pf < 0.001) else fmt(pf, 4)
        L.append(f"F-statistic: {fmt(b.get('fstat'),2)} on {fmt(f1,0)} and "
                 f"{fmt(f2,0)} DF,  p-value: {pft}")
        self.d.mono_block("\n".join(L), size=8.5)

    # ---------- عمومی ----------

    def raw(self, b):
        if b.get("title"):
            p = self.d.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(b["title"])
            r.bold = True
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
        self.d.mono_block(b["text"], size=b.get("size", 8.5))

    def note(self, b):
        self.d.para(b["text"])

    def build(self, blocks, out, filename="Chapter4_Analysis.docx"):
        handlers = {"spss_table": self.spss_table, "stata_regress": self.stata_regress,
                    "r_lm": self.r_lm, "raw": self.raw, "note": self.note}
        for i, b in enumerate(blocks):
            k = b.get("kind")
            if k not in handlers:
                raise ValueError(f"بلوک {i} نوع ناشناخته دارد: {k}")
            handlers[k](b)
        os.makedirs(out, exist_ok=True)
        path = os.path.join(out, filename)
        self.d.save(path)
        return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--software", required=True,
                    choices=["spss", "stata", "r", "python", "smartpls"])
    ap.add_argument("--out", default="outputs")
    ap.add_argument("--engine-note", default=None,
                    help="یک جمله که می‌گوید محاسبه با چه چیزی انجام شد")
    ap.add_argument("--font", default="B Nazanin")
    a = ap.parse_args()

    note = a.engine_note or (
        "محاسبات روی داده‌های ارائه‌شده توسط پژوهشگر و با کتابخانه‌های آماری پایتون "
        "(statsmodels، scipy) اجرا شده است.")
    blocks = json.load(open(a.results, encoding="utf-8"))
    od = OutputDoc(a.software, note, font=a.font)
    path = od.build(blocks, a.out)
    print(f"ساخته شد: {path}")


if __name__ == "__main__":
    main()
