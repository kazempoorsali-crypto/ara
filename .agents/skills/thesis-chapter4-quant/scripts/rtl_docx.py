# -*- coding: utf-8 -*-
"""
ابزارهای مشترک ساخت سند Word راست‌به‌چپ فارسی.

python-docx به‌تنهایی راست‌به‌چپ درست تولید نمی‌کند. سه چیز لازم است و این ماژول هر سه را
اعمال می‌کند: w:bidi در پاراگراف، w:rtl در ران همراه با فونت complex-script، و
w:bidiVisual در جدول. بدون فونت cs، ورد فارسی را با فونت لاتین رندر می‌کند و متن به‌هم
می‌ریزد.

تراز: ورد در پاراگراف bidi چپ و راست را جابه‌جا می‌خواند. مقدار LEFT یعنی «لبهٔ شروع» که در فارسی
سمت راست است و RIGHT متن را به سمت چپ می‌برد. برای راست‌چین از START استفاده کنید، نه RIGHT.

استفاده:
    from rtl_docx import RTLDoc
    d = RTLDoc(font="B Nazanin", size=13)
    d.heading("۴-۱. بررسی پیش‌فرض‌ها", level=2)
    d.para("متن پیوسته فارسی ...")
    d.table(rows, header=["متغیر", "میانگین"], caption="جدول ۴-۱. آماره‌های توصیفی")
    d.save("outputs/فصل چهارم.docx")
"""
import os

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from figure_hq import add_svg
from layout_check import repair

START = WD_ALIGN_PARAGRAPH.LEFT  # در پاراگراف bidi یعنی سمت راست صفحه

PERSIAN_DIGITS = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")


def fa_num(value, decimals=3):
    """عدد را با ارقام فارسی و ممیز فارسی برمی‌گرداند. None را به نشانگر خالی تبدیل می‌کند."""
    if value is None or value == "":
        return "[■]"
    if isinstance(value, (int,)) and not isinstance(value, bool):
        return str(value).translate(PERSIAN_DIGITS)
    if isinstance(value, float):
        return f"{value:.{decimals}f}".translate(PERSIAN_DIGITS)
    return str(value).translate(PERSIAN_DIGITS)


def fa_p(p):
    """سطح معناداری را به قرارداد گزارش‌دهی تبدیل می‌کند."""
    if p is None:
        return "[■]"
    return "۰٫۰۰۱>" if p < 0.001 else f"{p:.3f}".translate(PERSIAN_DIGITS)


def _set(el, tag, **attrs):
    child = OxmlElement(tag)
    for k, v in attrs.items():
        child.set(qn(k), v)
    el.append(child)
    return child


class RTLDoc:
    def __init__(self, font="B Nazanin", size=13, mono="Consolas"):
        self.font_name = font
        self.size = size
        self.mono = mono
        self.doc = Document()
        self._setup_styles()
        self._setup_section()

    # ---------- پیکربندی پایه ----------

    def _setup_styles(self):
        st = self.doc.styles["Normal"]
        st.font.name = self.font_name
        st.font.size = Pt(self.size)
        rpr = st.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        # هر سه اسلات: لاتین، پیچیده و شرق آسیا
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), self.font_name)
        pf = st.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(6)

    def _setup_section(self):
        sec = self.doc.sections[0]
        sec.right_margin = Cm(3.0)
        sec.left_margin = Cm(2.5)
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sp = sec._sectPr
        _set(sp, "w:bidi")  # جهت کل سکشن راست‌به‌چپ

    # ---------- اجزای متن ----------

    def _rtl_para(self, align=WD_ALIGN_PARAGRAPH.JUSTIFY, style=None):
        p = self.doc.add_paragraph(style=style)
        ppr = p._p.get_or_add_pPr()
        _set(ppr, "w:bidi")
        p.alignment = align
        return p

    def _rtl_run(self, para, text, bold=False, italic=False, size=None,
                 font=None, color=None):
        run = para.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.size = Pt(size or self.size)
        name = font or self.font_name
        run.font.name = name
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs"):
            rfonts.set(qn(attr), name)
        _set(rpr, "w:rtl")   # ران راست‌به‌چپ
        _set(rpr, "w:szCs", **{"w:val": str(int((size or self.size) * 2))})
        if bold:
            _set(rpr, "w:bCs")
        if italic:
            _set(rpr, "w:iCs")
        if color:
            run.font.color.rgb = RGBColor.from_string(color)
        return run

    def para(self, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False,
             size=None, first_line_indent=Cm(0.7)):
        """پاراگراف پیوسته فارسی. متن علمی بولت ندارد."""
        p = self._rtl_para(align=align)
        if first_line_indent:
            p.paragraph_format.first_line_indent = first_line_indent
        self._rtl_run(p, text, bold=bold, size=size)
        return p

    def heading(self, text, level=2):
        sizes = {1: self.size + 5, 2: self.size + 3, 3: self.size + 1, 4: self.size}
        p = self._rtl_para(align=WD_ALIGN_PARAGRAPH.CENTER if level == 1 else START)
        _set(p._p.get_or_add_pPr(), "w:outlineLvl", **{"w:val": str(level - 1)})
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.keep_with_next = True
        self._rtl_run(p, text, bold=True, size=sizes.get(level, self.size))
        return p

    def caption(self, text, above=True):
        """عنوان جدول (بالا) یا شکل (پایین)، وسط‌چین و پررنگ."""
        p = self._rtl_para(align=WD_ALIGN_PARAGRAPH.CENTER)
        p.paragraph_format.space_before = Pt(8 if above else 4)
        p.paragraph_format.space_after = Pt(4 if above else 8)
        p.paragraph_format.keep_with_next = above
        p.paragraph_format.first_line_indent = None
        self._rtl_run(p, text, bold=True, size=self.size - 1)
        return p

    def source_note(self, text="منبع: یافته‌های پژوهش"):
        p = self._rtl_para(align=START)
        p.paragraph_format.space_after = Pt(10)
        p.paragraph_format.first_line_indent = None
        self._rtl_run(p, text, size=self.size - 2)
        return p

    def equation(self, latex_or_text, number):
        """معادله با شماره فصل، مثل (۴-۱). متن ساده؛ برای OMML از ورد استفاده کنید."""
        p = self._rtl_para(align=WD_ALIGN_PARAGRAPH.CENTER)
        p.paragraph_format.first_line_indent = None
        self._rtl_run(p, f"({fa_num(number)})    ", size=self.size)
        self._rtl_run(p, latex_or_text, italic=True, font="Times New Roman")
        return p

    def mono_block(self, text, size=9):
        """بلوک خروجی نرم‌افزار: چپ‌به‌راست، تک‌فاصله، تا ستون‌ها نشکند."""
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_after = Pt(2)
        pf.space_before = Pt(2)
        run = p.add_run(text)
        run.font.name = self.mono
        run.font.size = Pt(size)
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs"):
            rfonts.set(qn(attr), self.mono)
        return p

    # ---------- جدول ----------

    def table(self, rows, header=None, caption=None, source=True,
              widths=None, ltr_cols=None):
        """
        rows: فهرست فهرست‌ها (رشته یا عدد؛ None به [■] تبدیل می‌شود)
        ltr_cols: اندیس ستون‌هایی که باید چپ‌به‌راست بمانند (نماد لاتین، کد)
        """
        if caption:
            self.caption(caption, above=True)
        ncols = len(header) if header else len(rows[0])
        table = self.doc.add_table(rows=0, cols=ncols)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        # جدول راست‌به‌چپ: ستون اول در سمت راست قرار می‌گیرد
        tblpr = table._tbl.tblPr
        _set(tblpr, "w:bidiVisual")

        ltr_cols = set(ltr_cols or [])

        if header:
            cells = table.add_row().cells
            for i, h in enumerate(header):
                self._fill_cell(cells[i], h, bold=True,
                                align=WD_ALIGN_PARAGRAPH.CENTER,
                                ltr=(i in ltr_cols), shade="D9D9D9")
            table.rows[0]._tr.get_or_add_trPr().append(
                OxmlElement("w:tblHeader"))  # تکرار سرستون در صفحه بعد

        for r in rows:
            cells = table.add_row().cells
            for i, val in enumerate(r):
                txt = val if isinstance(val, str) else fa_num(val)
                if val is None:
                    txt = "[■ داده موجود نیست]"
                self._fill_cell(cells[i], txt,
                                align=WD_ALIGN_PARAGRAPH.CENTER,
                                ltr=(i in ltr_cols))

        if widths:
            for i, w in enumerate(widths):
                for row in table.rows:
                    row.cells[i].width = Cm(w)

        if source:
            self.source_note()
        return table

    def _fill_cell(self, cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER,
                   ltr=False, shade=None):
        cell.text = ""
        p = cell.paragraphs[0]
        ppr = p._p.get_or_add_pPr()
        if not ltr:
            _set(ppr, "w:bidi")
        p.alignment = align
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        if ltr:
            run = p.add_run(str(text))
            run.font.name = "Times New Roman"
            run.font.size = Pt(self.size - 2)
            run.bold = bold
        else:
            self._rtl_run(p, str(text), bold=bold, size=self.size - 1)
        if shade:
            _set(cell._tc.get_or_add_tcPr(), "w:shd",
                 **{"w:val": "clear", "w:color": "auto", "w:fill": shade})

    # ---------- شکل ----------

    def figure(self, image_path, caption, width_cm=15):
        p = self._rtl_para(align=WD_ALIGN_PARAGRAPH.CENTER)
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.line_spacing = 1.0
        pic = p.add_run().add_picture(image_path, width=Cm(width_cm))
        vector = os.path.splitext(image_path)[0] + ".embed.svg"
        if os.path.exists(vector):  # نسخهٔ برداری: در ورد و PDF تیز می‌ماند
            blip = next(pic._inline.iter(qn("a:blip")))
            add_svg(self.doc.part, blip, vector)
        self.caption(caption, above=False)
        self.source_note()
        return p

    def page_break(self):
        self.doc.add_page_break()

    def save(self, path):
        self.doc.save(path)
        # تراز، جهت پرانتز و نقطه، ممیز، علامت منفی و ترتیب ویژگی‌ها را یک‌جا مرتب می‌کند
        repair(path, path)
        return path
