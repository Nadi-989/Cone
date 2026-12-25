# -*- coding: utf-8 -*-
"""Word output helpers: reference template, table formatting, numeric citations."""
import os, re, subprocess
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def resolve_citations(md, REFS):
    """Replace [@key; @key2] by [n, m] in order of first appearance and fill %%REFS%%."""
    order = []

    def rep(m):
        nums = []
        for k in [k.strip().lstrip("@") for k in m.group(1).split(";")]:
            assert k in REFS, k
            if k not in order:
                order.append(k)
            nums.append(order.index(k) + 1)
        return "[" + ", ".join(str(n) for n in sorted(set(nums))) + "]"
    md = re.sub(r"\[(@[^\]]+)\]", rep, md)
    refs = "\n\n".join(f"[{i + 1}] {REFS[k]}" for i, k in enumerate(order))
    return md.replace("%%REFS%%", refs), order


def make_reference(path="ref.docx"):
    """Pandoc's default reference document restyled: Times New Roman, black headings, A4, 2 cm margins."""
    if os.path.exists(path):
        return
    subprocess.run(["pandoc", "-o", path, "--print-default-data-file", "reference.docx"], check=True)
    d = Document(path)
    for st in d.styles:
        try:
            if st.font is not None:
                st.font.name = "Times New Roman"
                rpr = st.element.get_or_add_rPr()
                rf = rpr.find(qn("w:rFonts"))
                if rf is None:
                    rf = OxmlElement("w:rFonts"); rpr.append(rf)
                for att in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                    rf.set(qn(att), "Times New Roman")
                for att in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                    if rf.get(qn(att)) is not None:
                        del rf.attrib[qn(att)]
        except Exception:
            pass

    def setst(name, size, bold=None, before=None, after=None, align=None):
        try:
            st = d.styles[name]
        except KeyError:
            return
        st.font.size = Pt(size)
        if bold is not None:
            st.font.bold = bold
        st.font.color.rgb = RGBColor(0, 0, 0)
        if before is not None:
            st.paragraph_format.space_before = Pt(before)
        if after is not None:
            st.paragraph_format.space_after = Pt(after)
        if align is not None:
            st.paragraph_format.alignment = align
    J = WD_ALIGN_PARAGRAPH.JUSTIFY; C = WD_ALIGN_PARAGRAPH.CENTER
    setst("Normal", 11); setst("Body Text", 11, after=6, align=J); setst("First Paragraph", 11, after=6, align=J)
    setst("Title", 16, True, before=0, after=12, align=C)
    setst("Heading 1", 13, True, before=14, after=6); setst("Heading 2", 12, True, before=10, after=4); setst("Heading 3", 11, True, before=8, after=4)
    setst("Table Caption", 9.5, False, before=8, after=3); setst("Image Caption", 9.5, False, before=3, after=8, align=C)
    setst("Compact", 11, after=3, align=J); setst("Source Code", 8.5)
    for st in d.styles:
        rpr = st.element.find(qn("w:rPr"))
        if rpr is not None:
            col = rpr.find(qn("w:color"))
            if col is not None:
                col.set(qn("w:val"), "000000")
                for att in ("w:themeColor", "w:themeTint", "w:themeShade"):
                    if col.get(qn(att)) is not None:
                        del col.attrib[qn(att)]
    for sec in d.sections:
        sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = sec.bottom_margin = Cm(2.2)
    d.save(path)


def set_cell_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, sz in (("top", "8"), ("bottom", "8"), ("insideH", "2")):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), sz); el.set(qn("w:space"), "0"); el.set(qn("w:color"), "000000")
        borders.append(el)
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblPr.append(borders)


def _mark_size(par, size):
    ppr = par._p.get_or_add_pPr()
    rpr = ppr.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr"); ppr.append(rpr)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)


def _no_border(cell, edge):
    tcpr = cell._tc.get_or_add_tcPr()
    b = tcpr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        va = tcpr.find(qn("w:vAlign"))
        if va is not None:
            va.addprevious(b)
        else:
            tcpr.append(b)
    if b.find(qn(f"w:{edge}")) is None:
        el = OxmlElement(f"w:{edge}"); el.set(qn("w:val"), "nil")
        if edge == "top":
            b.insert(0, el)
        else:
            b.append(el)


def postprocess(path, red=False):
    d = Document(path)
    for r in d.element.body.iter(qn("w:r")):               # text marked as new: red, or ordinary text
        rpr = r.find(qn("w:rPr")); st = rpr.find(qn("w:rStyle")) if rpr is not None else None
        if st is not None and st.get(qn("w:val")) == "NewText":
            rpr.remove(st)
            if red:
                col = OxmlElement("w:color"); col.set(qn("w:val"), "FF0000"); rpr.append(col)
    for t in d.tables:
        ncol = len(t.columns)
        size = 6.5 if ncol >= 9 else (7.5 if ncol >= 7 else 9)
        set_cell_borders(t)
        for ri, row in enumerate(t.rows):
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.space_after = Pt(0); par.paragraph_format.space_before = Pt(0)
                    _mark_size(par, size)          # otherwise empty cells keep the body size and stretch the row
                    for run in par.runs:
                        run.font.size = Pt(size)
                        if ri == 0:
                            run.font.bold = True
        rows = list(t.rows)                        # no rule between the lines that belong to one function
        for ri in range(2, len(rows)):
            if not rows[ri].cells[0].text.strip():
                for cell in rows[ri].cells:
                    _no_border(cell, "top")
                for cell in rows[ri - 1].cells:
                    _no_border(cell, "bottom")
    for par in d.paragraphs[1:6]:                    # author lines between the title and the abstract
        if par.text.startswith("Abstract"):
            break
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for par in d.paragraphs:
        if par.style.name == "Source Code":
            for run in par.runs:
                run.font.size = Pt(8.5); run.font.name = "Courier New"
    for ppr in d.element.body.iter(qn("w:pPr")):       # schema order: the style comes first
        ps = ppr.find(qn("w:pStyle"))
        if ps is not None and ppr[0] is not ps:
            ppr.remove(ps); ppr.insert(0, ps)
    for sec in d.sections:
        sec.header_distance = sec.footer_distance = Cm(1.25); sec.gutter = Cm(0)
    d.save(path)
