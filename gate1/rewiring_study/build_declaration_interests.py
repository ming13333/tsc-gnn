# -*- coding: utf-8 -*-
"""Build Declaration_of_Interests_iScience.docx per iScience/Cell Press journal policy.
Source: https://www.cell.com/iscience/information-for-authors/journal-policies (Competing interests for authors)
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study/Declaration_of_Interests_iScience.docx"
FONT = "Times New Roman"

doc = Document()
sec = doc.sections[0]
sec.left_margin = Cm(2.54); sec.right_margin = Cm(2.54)
sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)
st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(11)

def run(p, text, size=11, bold=False, italic=False):
    r = p.add_run(text); r.bold = bold; r.italic = italic
    r.font.name = FONT; r.font.size = Pt(size)
    return r

def para(text="", size=11, bold=False, italic=False, space_after=6):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if text:
        run(p, text, size, bold, italic)
    return p

def heading(text):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4); p.paragraph_format.space_before = Pt(8)
    r = p.add_run(text); r.bold = True; r.font.name = FONT; r.font.size = Pt(12)
    return p

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    tcPr.append(shd)

# ---- Title ----
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(t, "Declaration of Interests", size=14, bold=True)
para("iScience (Cell Press) \u2014 submitted alongside the manuscript", size=9, italic=True, space_after=10)

# ---- Standard statement (verbatim per policy) ----
heading("Declaration")
para("The authors declare no competing interests.", bold=True, space_after=8)
para("This statement is provided in both (i) this standalone form, submitted alongside the "
     "manuscript for all article types, and (ii) a \u201cdeclaration of interests\u201d section in the "
     "text of the manuscript, as required by iScience/Cell Press policy.", size=10, space_after=10)

# ---- Per-author disclosure table (covers all enumerated categories) ----
heading("Per-author disclosure")
para("Financial and non-financial interests reported below follow the categories enumerated in the "
     "iScience Competing interests for authors policy. All items are marked \u201cNone declared.\u201d",
     size=10, space_after=4)

rows = [
    ["Author", "Financial interests", "Non-financial interests", "Immediate family members\u2019 relevant interests", "Declaration"],
    ["Ming Luo", "None declared", "None declared", "None declared", "No competing interests"],
    ["Yimin Mei", "None declared", "None declared", "None declared", "No competing interests"],
    ["Wangyang Ye", "None declared", "None declared", "None declared", "No competing interests"],
    ["Wenwu Huang", "None declared", "None declared", "None declared", "No competing interests"],
]
ncols = 5
tbl = doc.add_table(rows=len(rows), cols=ncols)
tbl.style = "Table Grid"; tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
widths = [Cm(3.0), Cm(3.4), Cm(3.4), Cm(3.6), Cm(2.6)]
for j, w in enumerate(widths):
    for i in range(len(rows)):
        tbl.cell(i, j).width = w
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        c = tbl.cell(i, j); c.text = ""
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(val); r.font.name = FONT; r.font.size = Pt(9)
        if i == 0:
            r.bold = True; shade(c, "D9E2F3")
doc.add_paragraph()

# ---- Categories that would require disclosure (policy reference) ----
heading("Categories requiring disclosure (for verification)")
para("Per policy, authors must disclose any financial or non-financial interest that could affect "
     "(or appear to affect) objectivity or the work. Examples to report if present:", size=10, space_after=3)
for item in [
    "Stocks or shares in companies with interests related to the submitted work",
    "Consulting fees from companies with related interests",
    "Professional affiliations not listed in the author list",
    "Advisory positions and board memberships (including a journal advisory board when publishing in that journal)",
    "Patent applications and/or registrations related to the contribution",
    "Relevant financial interests of immediate family members (spouses and dependent children, per the PHS definition)",
]:
    p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run(p, item, size=10)
para("")
para("Disclosure thresholds (guideline): (1) any affiliation associated with a payment or financial "
     "benefit exceeding $10,000 p.a. or 5% ownership of a company; (2) research funding by a company "
     "with related interests. Diversified mutual funds, 401(k)s, and investment trusts need not be "
     "disclosed. Primary affiliations belong on the title page and funding sources in the "
     "acknowledgments; neither is repeated here.", size=10, space_after=6)

# ---- Signature block ----
heading("Author certification")
para("By signing below, each author certifies that the above declaration is complete and accurate.", size=10, space_after=4)
for name in ["Ming Luo", "Yimin Mei", "Wangyang Ye", "Wenwu Huang"]:
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(10)
    run(p, f"{name}: ______________________________    Date: ____________", size=10)

doc.save(OUT)
print("Saved:", OUT)
