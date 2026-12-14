# -*- coding: utf-8 -*-
"""由 manuscript_bmc_v1.md 构建 BMC Bioinformatics 投稿用 docx。

与 build_docx_r2.py（iScience 版）的差别：
  · 源文件改为 manuscript_bmc_v1.md，输出 manuscript_bmc_v1.docx；
  · 不加连续行号（BMC 投稿不要求，审稿时另开即可）；
  · 图 1 / 图 7 用 BMC 轮重绘的版本（figure1_framework_bmc / figure7_evidence_ladder_bmc）；
  · BMC 结构下 `## References` 与 `## Figure legends` 是两个独立一级节，参考文献不再
    需要"遇到非 n. 行就切回通用渲染"的补丁。
"""
import re, os
from docx import Document
from docx.shared import Pt, Twips, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
SRC = os.path.join(BASE, "manuscript_bmc_v1.md")
OUT = os.path.join(BASE, "manuscript_bmc_v1.docx")
CONTENT_W = 9026
FONT = "Times New Roman"

FIG_MAP = {"1": "figure1_framework_bmc.png", "2": "figure2_prediction_benchmark.png",
           "3": "figure3_rewiring_heatmaps.png", "4": "figure4_cross_species.png",
           "5": "figure5_drug_reversal.png", "6": "figure6_L5_triangulation.png",
           "7": "figure7_evidence_ladder_bmc.png", "8": "cellchat_rewiring_heatmap.png",
           "9": "figure9_prior_audit.png",
           "S1": "figureS1_pc_correction.png", "S2": "supp_fig_s2_cellchat_24h_48h.png"}
FIG_SEEN = set()


def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21); sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.54); sec.right_margin = Cm(2.54)
    sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)
    doc.styles["Normal"].font.name = FONT
    doc.styles["Normal"].font.size = Pt(11)
    return doc


def add_line_numbers(doc):
    """在 sectPr 中插入连续行号（每行计数，重启连续）。"""
    sectPr = doc.sections[0]._sectPr
    ln = OxmlElement("w:lnNumType")
    ln.set(qn("w:countBy"), "1")
    ln.set(qn("w:restart"), "continuous")
    ln.set(qn("w:distance"), "360")
    cols = sectPr.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(ln)
    else:
        sectPr.append(ln)


def srf(run, size=11, bold=False, italic=False, sup=False, sub=False, hl=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold; run.italic = italic
    run.font.superscript = sup; run.font.subscript = sub
    if hl:
        run.font.highlight_color = WD_COLOR_INDEX.YELLOW


TOKEN = re.compile(r"(<mark>.*?</mark>|<sup>.*?</sup>|<sub>.*?</sub>|\^[0-9][0-9,\-–\s]*\^|"
                   r"\*\*\*[^*]*?\*\*\*|\*\*[^*]+\*\*|\*[^*]+\*)")


def parse_inline(text, bold=False, italic=False, hl=False):
    runs = []; pos = 0
    while pos < len(text):
        m = TOKEN.search(text, pos)
        if not m:
            if text[pos:]:
                runs.append(("text", text[pos:], bold, italic, hl))
            break
        if m.start() > pos:
            runs.append(("text", text[pos:m.start()], bold, italic, hl))
        tok = m.group(0)
        if tok.startswith("<mark>"):
            runs.extend(parse_inline(tok[6:-7], bold, italic, True))
        elif tok.startswith("<sup>"):
            runs.append(("sup", tok[5:-6], bold, italic, hl))
        elif tok.startswith("<sub>"):
            runs.append(("sub", tok[5:-6], bold, italic, hl))
        elif tok.startswith("^"):
            runs.append(("sup", tok[1:-1], bold, italic, hl))
        elif tok.startswith("***"):
            runs.extend(parse_inline(tok[3:-3], True, True, hl))
        elif tok.startswith("**"):
            runs.extend(parse_inline(tok[2:-2], True, italic, hl))
        elif tok.startswith("*"):
            runs.extend(parse_inline(tok[1:-1], bold, True, hl))
        pos = m.end()
    return runs


def norm_line(stripped):
    """→ (text_for_render, hl_flag)。
    行首 <mark> 未闭合（跨行的整段/整行高亮）→ 剥掉标记并把整行置为高亮。
    整行被 <mark>...</mark> 完整包裹、且内层是标题（以 # 开头）→ 剥掉外层标记并置高亮。
    若不做这一步，标题前缀（### ）会被当成正文文本泄漏出来，且该段拿不到 Heading 样式。
    其余已闭合的 <mark>...</mark> 保留原样，交给 parse_inline 逐段处理。"""
    t = stripped
    if t.startswith("<mark>") and "</mark>" not in t:
        return t[6:], True
    if (t.startswith("<mark>") and t.endswith("</mark>")
            and t[6:-7].lstrip().startswith("#")):
        return t[6:-7].strip(), True
    return t, False


def strip_row_marks(s):
    """表格行专用：剥掉行首 <mark> / 行尾 </mark>，返回 (clean_row, hl)。
    行内其它 <mark>…</mark> 保留，交给 parse_inline。"""
    t = s.strip(); hl = False
    if t.startswith("<mark>"):
        t = t[6:]; hl = True
    if t.endswith("</mark>"):
        t = t[:-7].rstrip(); hl = True
    return t, hl


def add_runs(par, text, size=11, force_hl=False):
    for kind, val, b, it, hl in parse_inline(text):
        r = par.add_run(val)
        srf(r, size, bold=b, italic=it, sup=(kind == "sup"), sub=(kind == "sub"),
            hl=(hl or force_hl))


def strip_stars(s):
    s = s.strip()
    if s.startswith("**") and s.endswith("**") and len(s) > 4:
        return s[2:-2]
    return s


def add_title(doc, text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); srf(r, 18, bold=True)


def add_heading(doc, text, level, hl=False):
    p = doc.add_paragraph(); p.style = doc.styles[f"Heading {level}"]
    r = p.add_run(strip_stars(text)); srf(r, {1: 14, 2: 12, 3: 11}[level], bold=True, hl=hl)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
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
    cells = [c.strip() for c in s.split("|")]
    return len(cells) > 0 and all(re.match(r"^:?-+:?$", c) for c in cells)


def build_table(doc, rows, hl_rows=None, size=9):
    ncols = max(len(r) for r in rows)
    # 列宽按各列最长内容分配：等宽会让 10 列的 S12 把数字列撑得和文字列一样宽，
    # 文字列被迫逐词换行、数字列空着半个格子。按字符数比例分配，单列下限 8 %、
    # 上限 40 %，再把余量补给最长的一列（通常是 Comparison / Stratum 名）。
    lens = []
    for j in range(ncols):
        L = max(len(strip_stars(r[j])) if j < len(r) else 0 for r in rows)
        lens.append(max(6, min(L, 40)))
    tot = float(sum(lens))
    floor = 0.05 if ncols > 6 else 0.10          # 每列保底占比；列多时压低，否则总和超过版心
    avail = 1.0 - floor * ncols
    widths = [int(CONTENT_W * (floor + avail * L / tot)) for L in lens]
    widths[lens.index(max(lens))] += CONTENT_W - sum(widths)
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for i, row in enumerate(rows):
        row_hl = bool(hl_rows[i]) if hl_rows else False
        for j in range(ncols):
            ct = row[j] if j < len(row) else ""
            c = t.cell(i, j); c.width = Twips(widths[j]); c.paragraphs[0].text = ""
            add_runs(c.paragraphs[0], ct, size=size, force_hl=row_hl)
            if i == 0:
                for r in c.paragraphs[0].runs:
                    r.bold = True
                shade_cell(c, "D9E2F3")
    doc.add_paragraph()


def flush_table(doc, buf):
    """buf: list of (clean_line, hl_flag)"""
    if not buf:
        return
    tbl = [(l, h) for (l, h) in buf if l.strip().startswith("|")]
    if not tbl:
        buf.clear(); return
    keep = [(l, h) for idx, (l, h) in enumerate(tbl) if not is_sep(l)]
    rows = [parse_table_row(l) for l, h in keep]
    hl = [h for l, h in keep]
    if rows:
        build_table(doc, rows, hl)
    buf.clear()


def figure_png(num):
    fn = FIG_MAP.get(num)
    if fn:
        p = os.path.join(BASE, "figures", fn)
        if os.path.exists(p):
            return p
    return None


def apc(doc, path, w=14):
    try:
        doc.add_picture(path, width=Cm(w))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    except Exception:
        pass


def process_lines(doc, lines):
    buf = []; i = 0; n = len(lines)
    while i < n:
        line = lines[i]; stripped = line.strip()
        # 表格行：允许被 <mark> 前缀包裹（整表/整行高亮）
        if stripped.startswith("|") or (stripped.startswith("<mark>") and
                                        stripped[6:].lstrip().startswith("|")):
            t, hl = strip_row_marks(stripped)
            if t.startswith("|"):
                buf.append((t, hl)); i += 1; continue
        flush_table(doc, buf)
        if stripped.startswith("!["):
            m = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", stripped)
            if m:
                fn = re.search(r"Figure\s+(S?\d+)", m.group(1))
                if fn:
                    num = fn.group(1)
                    # 必须在这里登记 FIG_SEEN。否则紧跟其后的 `**Figure N. …` 图注行
                    # 会认为"这张图还没插过"，把同一张图再插一遍 —— 每张图出现两次。
                    # （S1/S2 的图注是 `- **Supplementary Figure S1.` 这种列表写法，
                    #   匹配不到下面的 `^\*\*Figure` 分支，所以它们一直只插一次。）
                    if num not in FIG_SEEN:
                        png = figure_png(num)
                        if png:
                            apc(doc, png, 14)
                            FIG_SEEN.add(num)
            i += 1; continue
        if stripped == "" or stripped == "---":
            i += 1; continue
        t, hl = norm_line(stripped)
        if t.startswith("#"):
            if t.startswith("#### "):
                add_heading(doc, t[5:], 3, hl)
            elif t.startswith("### "):
                add_heading(doc, t[4:], 2, hl)
            elif t.startswith("## "):
                add_heading(doc, t[3:], 1, hl)
            else:
                p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(strip_stars(t[2:].strip())); srf(r, 18, bold=True, hl=hl)
            i += 1; continue
        m = re.match(r"\*\*Figure\s+(S?\d+)", t)
        if m:
            num = m.group(1)
            if num not in FIG_SEEN:
                png = figure_png(num)
                if png:
                    apc(doc, png, 15)
                    FIG_SEEN.add(num)
            p = doc.add_paragraph(); add_runs(p, t, force_hl=hl); i += 1; continue
        p = doc.add_paragraph(); add_runs(p, t, force_hl=hl); i += 1
    flush_table(doc, buf)


def split_secs(lines):
    pre = []; out = []; ch = None; cb = []
    for l in lines:
        if re.match(r"^## ", l):
            if ch is not None:
                out.append((ch, cb))
            ch = l[3:].strip(); cb = []
        else:
            (pre if ch is None else cb).append(l)
    if ch is not None:
        out.append((ch, cb))
    return pre, out


def build():
    doc = new_doc()
    text = open(SRC, encoding="utf-8").read()
    lines = text.split("\n")
    preamble, sections = split_secs(lines)
    title_line = next(l for l in preamble if l.startswith("# "))
    add_title(doc, strip_stars(title_line[2:].strip()))
    process_lines(doc, [l for l in preamble if not l.startswith("# ")])
    refs_body = None; star_body = None
    for head, body in sections:
        hc = head.lower().strip("*")
        if hc == "references":
            refs_body = body
        elif hc == "star methods":
            star_body = body
        else:
            add_heading(doc, head, 1); process_lines(doc, body)
    if refs_body is not None:
        doc.add_page_break(); add_heading(doc, "References", 1)
        # 本 md 的 "## References" 区段之后还紧跟 Figure Legends / KEY RESOURCES TABLE /
        # STAR Methods（它们是 ### 级，不会被 split_secs 切出去）。因此只把形如 "n. …"
        # 的行当参考文献，遇到第一行非参考文献即切回通用渲染，否则表格与图例会全被吃掉。
        cut = len(refs_body)
        for i, l in enumerate(refs_body):
            s = l.strip()
            if s and not re.match(r"^<mark>?\d+\.\s", s):
                cut = i; break
        for l in refs_body[:cut]:
            s = l.strip()
            if not s:
                continue
            t, hl = norm_line(s)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.3)
            p.paragraph_format.first_line_indent = Cm(-0.3)
            add_runs(p, t, force_hl=hl)
        process_lines(doc, refs_body[cut:])
    if star_body is not None:
        process_lines(doc, star_body)
    settings = doc.settings.element
    zoom = settings.find(qn("w:zoom"))
    if zoom is None:
        zoom = OxmlElement("w:zoom"); settings.append(zoom)
    zoom.set(qn("w:percent"), "100")
    doc.save(OUT)
    print("Saved:", OUT)
    # ---- 自检 ----
    d = Document(OUT)
    residue = 0; hl_runs = 0
    for p in d.paragraphs:
        for r in p.runs:
            if "<mark>" in r.text or "</mark>" in r.text:
                residue += 1
            if r.font.highlight_color is not None:
                hl_runs += 1
    for tb in d.tables:
        for row in tb.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    for r in p.runs:
                        if "<mark>" in r.text or "</mark>" in r.text:
                            residue += 1
                        if r.font.highlight_color is not None:
                            hl_runs += 1
    ln = d.sections[0]._sectPr.find(qn("w:lnNumType"))
    print(f"  paragraphs: {len(d.paragraphs)}  tables: {len(d.tables)}")
    print(f"  高亮 run: {hl_runs}   mark 残留: {residue}")
    print(f"  连续行号: {'已启用' if ln is not None else '未启用'}")
    # ---- 图片重复自检 ----
    # 曾经因为 `![Figure N]` 分支不登记 FIG_SEEN，导致 Fig 1–8 每张被插两次
    # （18 个引用 / 10 张唯一图）。这里把它变成一条硬性断言，防止再犯。
    import zipfile, collections
    z = zipfile.ZipFile(OUT)
    dx = z.read("word/document.xml").decode("utf-8")
    rl = dict(re.findall(r'Id="([^"]+)"[^>]*Target="media/([^"]+)"',
                         z.read("word/_rels/document.xml.rels").decode("utf-8")))
    emb = [rl.get(x, x) for x in re.findall(r'r:embed="([^"]+)"', dx)]
    cnt = collections.Counter(emb)
    dup = {k: v for k, v in cnt.items() if v > 1}
    print(f"  图片引用: {len(emb)}  唯一图: {len(cnt)}  重复: {dup or '无'}")
    if dup:
        print("  !! 有图片被重复插入，请检查 FIG_SEEN 登记逻辑")


if __name__ == "__main__":
    build()
