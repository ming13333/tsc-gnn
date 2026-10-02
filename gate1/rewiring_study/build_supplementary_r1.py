# -*- coding: utf-8 -*-
"""build_supplementary_r1.py — 组装返修版补充材料

产出：
  supplementary_R1.md            （可检查的中间源）
  manuscript_R1_supplementary.docx（提交用补充材料）

组成：Table S1–S11 + Supplementary Text S1–S4 + Supplementary Figure S1–S2
修正 v8 的三处缺陷：
  1. S1/S2 图在 v8 里各被插入两次 → 本版每图只插一次
  2. Table S10 的表题错位在表格之后 → 本版表题在表前
  3. Supplementary Text S4 被丢在图片之后 → 本版与 S1–S3 并列
另外：补充材料为提交件，**不保留 <mark> 高亮**（高亮只用于返修稿正文标示改动）。
"""
import os
import re
import importlib.util

import docx

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)

# 复用 build_docx_r1 的排版机制（不触发其 build()）
spec = importlib.util.spec_from_file_location("bdr", os.path.join(BASE, "build_docx_r1.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

SRC_MD = os.path.join(BASE, "manuscript_r1_revised.md")
V8 = os.path.join(BASE, "manuscript_v8_supplementary.docx")
MD_OUT = os.path.join(BASE, "supplementary_R1.md")
DOCX_OUT = os.path.join(BASE, "manuscript_R1_supplementary.docx")

md = open(SRC_MD, encoding="utf-8").read()

# ── 1. 表格段（S1–S11）：从 **Supplementary Tables** 到 **Supplementary Text** ──
tables = md.split("**Supplementary Tables**", 1)[1].split("**Supplementary Text**", 1)[0].strip()

# ── 2. 图段：从 **Supplementary Figures** 到 **Supplementary Tables** ──
#    原 md 里图注写成 "- **Supplementary Figure S1.** …"（列表符号），
#    且有空 bullet "-" 行；提交件应去掉这些标记。
figures = md.split("**Supplementary Figures**", 1)[1].split("**Supplementary Tables**", 1)[0].strip()
_fig_lines = []
for _l in figures.split("\n"):
    _s = _l.strip()
    if _s == "-":            # 空 bullet，丢弃
        continue
    if _s.startswith("- "):
        _s = _s[2:].strip()
    _fig_lines.append(_s)
figures = "\n".join(_fig_lines).strip()

# ── 3. 四段 Supplementary Text：从 v8 抽取（含标题与正文） ──
d8 = docx.Document(V8)
P8 = [p.text.strip() for p in d8.paragraphs]
TEXT_SPEC = [(25, [26]), (27, [28]), (29, [30]), (38, [39, 40, 41])]
texts_blocks = []
for head_i, body_is in TEXT_SPEC:
    head = P8[head_i]
    head = head.replace(" (formerly Table 10)", "").replace(" (formerly Table 11)", "")
    blk = [f"**{head}**", ""]
    for bi in body_is:
        blk.append(P8[bi])
        blk.append("")
    texts_blocks.append("\n".join(blk).strip())
texts = "\n\n".join(texts_blocks)

# ── 4. 拼装 ──
TITLE = ("Supplementary Materials for: Recovering Temporal Regulatory Rewiring: "
         "An Interpretable Graph-Based Virtual Perturbation Framework Applied to Ischemic Stroke")
CONTENTS = """**Contents.** Tables S1\u2013S11; Supplementary Text S1\u2013S4; Supplementary Figures S1\u2013S2."""

sup_md = "\n\n".join([
    "# " + TITLE,
    CONTENTS,
    "## Supplementary Tables",
    tables,
    "## Supplementary Text",
    texts,
    "## Supplementary Figures",
    figures,
]) + "\n"

# 去掉 <mark>（提交件不带高亮）
sup_md = sup_md.replace("<mark>", "").replace("</mark>", "")
sup_md.encode("utf-8")  # 编码自检
with open(MD_OUT, "w", encoding="utf-8", newline="") as f:
    f.write(sup_md)
print("Saved:", MD_OUT)

# ── 5. 构建 docx ──
doc = B.new_doc()
lines = sup_md.split("\n")
B.add_title(doc, B.strip_stars(lines[0][2:].strip()))
B.process_lines(doc, lines[1:])
doc.save(DOCX_OUT)
print("Saved:", DOCX_OUT)

# ── 6. 自检 ──
d = docx.Document(DOCX_OUT)
resid = 0
for p in d.paragraphs:
    for r in p.runs:
        if "<mark>" in r.text or "</mark>" in r.text:
            resid += 1
for tb in d.tables:
    for row in tb.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    if "<mark>" in r.text or "</mark>" in r.text:
                        resid += 1
imgs = len([n for n in docx.Document(DOCX_OUT).part.package.parts if "media" in n.partname])
print(f"  paragraphs: {len(d.paragraphs)}  tables: {len(d.tables)}  图片: {imgs}  mark 残留: {resid}")
heads = [p.text.strip() for p in d.paragraphs
         if p.text.strip().startswith(("Table S", "Supplementary Text S", "Supplementary Figure S"))]
print("  条目顺序:")
for h in heads:
    print("    -", h[:88])
