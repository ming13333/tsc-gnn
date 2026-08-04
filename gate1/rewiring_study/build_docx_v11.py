# -*- coding: utf-8 -*-
"""Build manuscript_v11_iscience.docx"""
import re, os
from docx import Document
from docx.shared import Pt, RGBColor, Twips, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
CONTENT_W = 9026; FONT = "Times New Roman"

FIG_MAP = {"1":"figure1_tsc_gnn_conceptual_framework_v4.png","2":"figure2_prediction_benchmark.png",
           "3":"figure3_rewiring_heatmaps.png","4":"figure4_cross_species.png",
           "5":"figure5_drug_reversal.png","6":"figure6_L5_triangulation.png",
           "7":"figure7_evidence_ladder.png","8":"cellchat_rewiring_heatmap.png"}
FIG_EMBED_SEEN = set()

def new_doc():
    doc = Document(); sec = doc.sections[0]
    sec.page_width = Cm(21); sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.54); sec.right_margin = Cm(2.54)
    sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)
    doc.styles["Normal"].font.name = FONT; doc.styles["Normal"].font.size = Pt(11)
    return doc

def srf(run, size=11, bold=False, italic=False, sup=False, sub=False, color=None):
    run.font.name = FONT; run.font.size = Pt(size)
    run.bold = bold; run.italic = italic
    run.font.superscript = sup; run.font.subscript = sub
    if color: run.font.color.rgb = color

TOKEN = re.compile(r"(<sup>.*?</sup>|<sub>.*?</sub>|\*\*\*[^*]*?\*\*\*|\*\*[^*]+\*\*|\*[^*]+\*)")
def parse_inline(text, bold=False, italic=False):
    runs = []; pos = 0
    while pos < len(text):
        m = TOKEN.search(text, pos)
        if not m:
            if text[pos:]: runs.append(("text", text[pos:], bold, italic))
            break
        if m.start() > pos: runs.append(("text", text[pos:m.start()], bold, italic))
        tok = m.group(0)
        if tok.startswith("<sup>"): runs.append(("sup", tok[5:-6], bold, italic))
        elif tok.startswith("<sub>"): runs.append(("sub", tok[5:-6], bold, italic))
        elif tok.startswith("***"): runs.extend(parse_inline(tok[3:-3], True, True))
        elif tok.startswith("**"): runs.extend(parse_inline(tok[2:-2], True, italic))
        elif tok.startswith("*"): runs.extend(parse_inline(tok[1:-1], bold, True))
        pos = m.end()
    return runs

def add_runs(par, text, size=11):
    for item in parse_inline(text):
        kind, val = item[0], item[1]; b = item[2] if len(item)>2 else False; it = item[3] if len(item)>3 else False
        r = par.add_run(val)
        srf(r, size, bold=(b or kind in ("bold","bolditalic")), italic=(it or kind in ("italic","bolditalic")), sup=(kind=="sup"), sub=(kind=="sub"))

def add_title(doc, text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); srf(r, 18, bold=True)

def strip_stars(s):
    s = s.strip()
    if s.startswith("**") and s.endswith("**") and len(s)>4: return s[2:-2]
    return s

def add_heading(doc, text, level):
    p = doc.add_paragraph(); p.style = doc.styles[f"Heading {level}"]
    r = p.add_run(strip_stars(text)); srf(r, {1:14,2:12,3:11}[level], bold=True)

def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),"clear"); shd.set(qn("w:color"),"auto"); shd.set(qn("w:fill"),fill)
    tcPr.append(shd)

def parse_table_row(line):
    s = line.strip()
    if s.startswith("|"): s = s[1:]
    if s.endswith("|"): s = s[:-1]
    return [c.strip() for c in s.split("|")]

def is_sep(line):
    s = line.strip()
    if s.startswith("|"): s = s[1:]
    if s.endswith("|"): s = s[:-1]
    return len([c.strip() for c in s.split("|")])>0 and all(re.match(r"^:?-+:?$",c) for c in [c.strip() for c in s.split("|")])

def build_table(doc, rows, size=9):
    ncols = len(rows[0]); widths = [CONTENT_W//ncols]*ncols; widths[0]+=CONTENT_W-sum(widths)
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for i, row in enumerate(rows):
        for j, ct in enumerate(row):
            c = t.cell(i,j); c.width = Twips(widths[j]); c.paragraphs[0].text = ""
            add_runs(c.paragraphs[0], ct, size=size)
            if i==0:
                for r in c.paragraphs[0].runs: r.bold = True
                shade_cell(c, "D9E2F3")
    doc.add_paragraph()

def flush_table(doc, buf):
    if not buf: return
    tbl = [l for l in buf if l.strip().startswith("|")]
    rows = [parse_table_row(l) for l in tbl]
    rows = [r for idx,r in enumerate(rows) if not is_sep(tbl[idx])]
    if rows: build_table(doc, rows)
    buf.clear()

def figure_png(num):
    fn = FIG_MAP.get(num)
    if fn:
        p = os.path.join(BASE,"figures",fn)
        if os.path.exists(p): return p
    return None

def apc(doc, path, w=15):
    doc.add_picture(path, width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

def process_lines(doc, lines):
    buf = []; i = 0; n = len(lines)
    while i < n:
        line = lines[i]; stripped = line.strip()
        if stripped.startswith("|"):
            buf.append(line); i+=1; continue
        flush_table(doc, buf)
        if stripped.startswith("!["):
            m = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", stripped)
            if m:
                fn = re.search(r"Figure\s+(\d+)", m.group(1))
                if fn:
                    png = figure_png(fn.group(1))
                    if png:
                        try: apc(doc, png, 14)
                        except: pass
            i+=1; continue
        if stripped == "" or stripped == "---": i+=1; continue
        if stripped.startswith("#"):
            if stripped.startswith("#### "): add_heading(doc, stripped[5:], 3)
            elif stripped.startswith("### "): add_heading(doc, stripped[4:], 2)
            elif stripped.startswith("## "): add_heading(doc, stripped[3:], 1)
            else: add_title(doc, strip_stars(stripped[2:].strip()))
            i+=1; continue
        m = re.match(r"\*\*Figure\s+(\d+)", stripped)
        if m:
            num = m.group(1)
            if num not in FIG_EMBED_SEEN:
                png = figure_png(num)
                if png:
                    try: apc(doc, png, 15)
                    except: pass
            p = doc.add_paragraph(); add_runs(p, stripped); i+=1; continue
        p = doc.add_paragraph(); add_runs(p, stripped); i+=1
    flush_table(doc, buf)

def split_secs(lines):
    pre=[]; out=[]; ch=None; cb=[]
    for l in lines:
        if re.match(r"^## ", l):
            if ch is not None: out.append((ch,cb))
            ch = l[3:].strip(); cb = []
        else:
            if ch is None: pre.append(l)
            else: cb.append(l)
    if ch is not None: out.append((ch,cb))
    return pre,out

def build():
    MAIN = os.path.join(BASE,"manuscript_v11_iscience.md")
    OUT  = os.path.join(BASE,"manuscript_v11_iscience.docx")
    doc = new_doc()
    text = open(MAIN,encoding="utf-8").read()
    lines = text.splitlines()
    preamble, sections = split_secs(lines)
    title_line = next(l for l in preamble if l.startswith("# "))
    add_title(doc, strip_stars(title_line[2:].strip()))
    rest = [l for l in preamble if not l.startswith("# ")]
    process_lines(doc, rest)
    refs_body = None; star_body = None
    for head, body in sections:
        hc = head.lower().strip("*")
        if hc == "references": refs_body = body
        elif hc == "star methods": star_body = body
        else: add_heading(doc, head, 1); process_lines(doc, body)
    if refs_body is not None:
        doc.add_page_break(); add_heading(doc, "References", 1)
        for l in refs_body:
            s = l.strip()
            if not s: continue
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.3)
            p.paragraph_format.first_line_indent = Cm(-0.3); add_runs(p, s)
    if star_body is not None: process_lines(doc, star_body)
    settings = doc.settings.element
    zoom = settings.find(qn("w:zoom"))
    if zoom is None:
        zoom = OxmlElement("w:zoom"); settings.append(zoom)
    zoom.set(qn("w:percent"),"100")
    doc.save(OUT)
    print("Saved:", OUT)
    d = Document(OUT)
    print(f"  paragraphs: {len(d.paragraphs)}  tables: {len(d.tables)}")

if __name__ == "__main__":
    build()
