# -*- coding: utf-8 -*-
"""Build manuscript_v8.docx (main) and manuscript_v8_supplementary.docx from the
v8 markdown sources. Derived from build_docx_v7.py but parameterised and with
heading '**' stripping and separate supplementary output.
"""
import re, os
from docx import Document
from docx.shared import Pt, RGBColor, Twips, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
CONTENT_W = 9026
FONT = "Times New Roman"

FIG_MAP = {
    "1": "figure1_tsc_gnn_conceptual_framework_v4.png",
    "2": "figure2_prediction_benchmark.png",
    "3": "figure3_rewiring_heatmaps.png",
    "4": "figure4_cross_species.png",
    "5": "figure5_drug_reversal.png",
    "6": "figure6_L5_triangulation.png",
    "7": "figure7_evidence_ladder.png",
    "8": "cellchat_rewiring_heatmap.png",
    "S1": "figureS1_pc_correction.png",
    "S2": "supp_fig_s2_cellchat_24h_48h.png",
}
FIG_EMBED_SEEN = set()

def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21); sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.54); sec.right_margin = Cm(2.54)
    sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)
    doc.styles["Normal"].font.name = FONT
    doc.styles["Normal"].font.size = Pt(11)
    return doc

def set_run_font(run, size=11, bold=False, italic=False, sup=False, sub=False, color=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold; run.italic = italic
    run.font.superscript = sup; run.font.subscript = sub
    if color is not None:
        run.font.color.rgb = color

TOKEN = re.compile(r"(<sup>.*?</sup>|<sub>.*?</sub>|\*\*\*[^*]*?\*\*\*|\*\*[^*]+\*\*|\*[^*]+\*|\^(\d+))")
def parse_inline(text, bold=False, italic=False):
    runs = []; pos = 0
    while pos < len(text):
        m = TOKEN.search(text, pos)
        if not m:
            if text[pos:]:
                runs.append(("text", text[pos:], bold, italic))
            break
        if m.start() > pos:
            runs.append(("text", text[pos:m.start()], bold, italic))
        tok = m.group(0)
        if tok.startswith("<sup>"):
            runs.append(("sup", tok[5:-6], bold, italic))
        elif tok.startswith("<sub>"):
            runs.append(("sub", tok[5:-6], bold, italic))
        elif tok.startswith("***"):
            runs.extend(parse_inline(tok[3:-3], bold=True, italic=True))
        elif tok.startswith("**"):
            runs.extend(parse_inline(tok[2:-2], bold=True, italic=italic))
        elif tok.startswith("*"):
            runs.extend(parse_inline(tok[1:-1], bold=bold, italic=True))
        else:
            runs.append(("sup", tok[1:], bold, italic))
        pos = m.end()
    return runs

def add_runs(par, text, size=11):
    for item in parse_inline(text):
        kind, val = item[0], item[1]
        b = item[2] if len(item) > 2 else False
        it = item[3] if len(item) > 3 else False
        r = par.add_run(val)
        set_run_font(r, size, bold=(b or kind in ("bold", "bolditalic")),
                     italic=(it or kind in ("italic", "bolditalic")),
                     sup=(kind == "sup"), sub=(kind == "sub"))

def add_title(doc, text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); set_run_font(r, 18, bold=True)

def strip_stars(s):
    s = s.strip()
    if s.startswith("**") and s.endswith("**") and len(s) > 4:
        return s[2:-2]
    return s

def add_heading(doc, text, level):
    p = doc.add_paragraph()
    p.style = doc.styles[f"Heading {level}"]
    r = p.add_run(strip_stars(text))
    set_run_font(r, {1: 14, 2: 12, 3: 11}[level], bold=True)

def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    tcPr.append(shd)

def parse_table_row(line):
    s = line.strip()
    if s.startswith("|"): s = s[1:]
    if s.endswith("|"): s = s[:-1]
    return [c.strip() for c in s.split("|")]

def is_separator(line):
    s = line.strip()
    if s.startswith("|"): s = s[1:]
    if s.endswith("|"): s = s[:-1]
    cells = [c.strip() for c in s.split("|")]
    return len(cells) > 0 and all(re.match(r"^:?-+:?$", c) for c in cells)

def build_table(doc, rows, size=9):
    ncols = len(rows[0])
    widths = [CONTENT_W // ncols] * ncols
    widths[0] += CONTENT_W - sum(widths)
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for i, row in enumerate(rows):
        for j, celltext in enumerate(row):
            c = t.cell(i, j); c.width = Twips(widths[j]); c.paragraphs[0].text = ""
            para = c.paragraphs[0]; add_runs(para, celltext, size=size)
            if i == 0:
                for r in para.runs: r.bold = True
                shade_cell(c, "D9E2F3")
    doc.add_paragraph()

def flush_table(doc, buf):
    if not buf: return
    tbl_lines = [l for l in buf if l.strip().startswith("|")]
    rows = [parse_table_row(l) for l in tbl_lines]
    rows = [r for idx, r in enumerate(rows) if not is_separator(tbl_lines[idx])]
    if rows: build_table(doc, rows)
    buf.clear()

def figure_png(num):
    fn = FIG_MAP.get(num)
    if fn:
        p = os.path.join(BASE, "figures", fn)
        if os.path.exists(p): return p
    return None

def add_picture_centered(doc, path, width_cm=15):
    doc.add_picture(path, width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

def add_fig_placeholder(doc, num):
    p = doc.add_paragraph()
    r = p.add_run(f"[Figure {num} — figure image to be inserted]")
    set_run_font(r, 10, italic=True, color=RGBColor(0x80, 0x80, 0x80))

def process_lines(doc, lines, main_source=True):
    buf = []; i = 0; n = len(lines)
    while i < n:
        line = lines[i]; stripped = line.strip()
        if stripped.startswith("|"):
            buf.append(line); i += 1; continue
        flush_table(doc, buf)
        if stripped.startswith("!["):
            m = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", stripped)
            if m:
                alt, rel = m.group(1), m.group(2)
                fn = re.search(r"Figure\s+(\d+)", alt); num = fn.group(1) if fn else "?"
                FIG_EMBED_SEEN.add(num)
                full = os.path.join(BASE, rel)
                if os.path.exists(full):
                    try: add_picture_centered(doc, full, 14)
                    except Exception: add_fig_placeholder(doc, num)
                else:
                    p = doc.add_paragraph(); r = p.add_run(f"[Figure {num} — image file not found: {rel}]")
                    set_run_font(r, 10, italic=True, color=RGBColor(0x80, 0x80, 0x80))
                i += 1; continue
        if stripped == "" or stripped == "---":
            i += 1; continue
        if stripped.startswith("$$"):
            inner = stripped
            if not inner.endswith("$$"):
                eq = [inner]; i += 1
                while i < n and not lines[i].strip().endswith("$$"):
                    eq.append(lines[i].strip()); i += 1
                if i < n: eq.append(lines[i].strip()); i += 1
                inner = " ".join(eq)
            inner = inner.strip("$").strip()
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(inner); set_run_font(r, 11, italic=True)
            i += 1; continue
        if stripped.startswith(">"):
            bq = []
            while i < n and lines[i].strip().startswith(">"):
                bq.append(lines[i].strip().lstrip(">").strip()); i += 1
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Pt(0.4)
            add_runs(p, " ".join(bq)); continue
        if stripped.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- "):
                items.append(lines[i].strip()[2:]); i += 1
            for it in items:
                if "Supplementary Figure" in it:
                    m = re.search(r"Supplementary Figure\s+(S\d+)", it)
                    if m:
                        png = figure_png(m.group(1))
                        if png:
                            try: add_picture_centered(doc, png, 11)
                            except Exception: add_fig_placeholder(doc, m.group(1))
                        else: add_fig_placeholder(doc, m.group(1))
                p = doc.add_paragraph(style="List Bullet"); add_runs(p, it)
            continue
        if re.match(r"^\d+\.\s", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s", "", lines[i].strip())); i += 1
            for it in items:
                p = doc.add_paragraph(style="List Number"); add_runs(p, it)
            continue
        if stripped.startswith("#"):
            if stripped.startswith("#### "):
                add_heading(doc, stripped[5:], 3)
            elif stripped.startswith("### "):
                add_heading(doc, stripped[4:], 2)
            elif stripped.startswith("## "):
                add_heading(doc, stripped[3:], 1)
            else:
                add_title(doc, strip_stars(stripped[2:].strip()))
            i += 1; continue
        m = re.match(r"\*\*Figure\s+(\d+)", stripped)
        if m:
            num = m.group(1); png = figure_png(num)
            if png and num not in FIG_EMBED_SEEN:
                try: add_picture_centered(doc, png, 15)
                except Exception: add_fig_placeholder(doc, num)
            elif png is None and num not in FIG_EMBED_SEEN:
                add_fig_placeholder(doc, num)
            p = doc.add_paragraph(); add_runs(p, stripped); i += 1; continue
        p = doc.add_paragraph(); add_runs(p, stripped); i += 1
    flush_table(doc, buf)

def split_sections(lines):
    preamble = []; out = []; cur_head = None; cur_body = []
    for l in lines:
        if re.match(r"^## ", l):
            if cur_head is not None: out.append((cur_head, cur_body))
            cur_head = l[3:].strip(); cur_body = []
        else:
            if cur_head is None: preamble.append(l)
            else: cur_body.append(l)
    if cur_head is not None: out.append((cur_head, cur_body))
    return preamble, out

def build_main():
    global FIG_EMBED_SEEN
    FIG_EMBED_SEEN = set()
    MAIN = os.path.join(BASE, "manuscript_v8.md")
    OUT = os.path.join(BASE, "manuscript_v8.docx")
    doc = new_doc()
    main_text = open(MAIN, encoding="utf-8").read().replace("Wenwu Huang^1,***", "Wenwu Huang^1,**")
    lines = main_text.splitlines()
    preamble, sections = split_sections(lines)
    title_line = next(l for l in preamble if l.startswith("# "))
    add_title(doc, strip_stars(title_line[2:].strip()))
    rest_preamble = [l for l in preamble if not l.startswith("# ")]
    process_lines(doc, rest_preamble)
    refs_body = None
    for head, body in sections:
        if head == "References":
            refs_body = body
        else:
            add_heading(doc, head, 1); process_lines(doc, body)
    if refs_body is not None:
        doc.add_page_break(); add_heading(doc, "References", 1)
        for l in refs_body:
            s = l.strip()
            if not s: continue
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Pt(0.3)
            p.paragraph_format.first_line_indent = Pt(-0.3); add_runs(p, s)
    settings = doc.settings.element
    zoom = settings.find(qn("w:zoom"))
    if zoom is None:
        zoom = OxmlElement("w:zoom"); settings.append(zoom)
    zoom.set(qn("w:percent"), "100")
    doc.save(OUT)
    print("Saved main:", OUT)

def build_supp():
    global FIG_EMBED_SEEN
    FIG_EMBED_SEEN = set()
    SUPP = os.path.join(BASE, "manuscript_v8_supplementary.md")
    OUT = os.path.join(BASE, "manuscript_v8_supplementary.docx")
    doc = new_doc()
    lines = open(SUPP, encoding="utf-8").read().splitlines()
    process_lines(doc, lines)
    settings = doc.settings.element
    zoom = settings.find(qn("w:zoom"))
    if zoom is None:
        zoom = OxmlElement("w:zoom"); settings.append(zoom)
    zoom.set(qn("w:percent"), "100")
    doc.save(OUT)
    print("Saved supp:", OUT)

if __name__ == "__main__":
    build_main()
    build_supp()
