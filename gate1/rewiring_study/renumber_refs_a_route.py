# -*- coding: utf-8 -*-
"""插入 6 条方法学文献并按首次出现顺序全文重编号（58 → 64）。

保证：①每个编号都在正文首次出现时分配；②正文编号严格递增、无缺号；③参考文献表按新编号重排。
"""
import re
from pathlib import Path

MS = Path(r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study/manuscript_bmc_v1.md")
text = MS.read_text(encoding="utf-8")

NEW = {
    "NEW1": "Zimmerman KD, Espeland MA, Langefeld CD. A practical solution to the pseudoreplication problem in "
            "single-cell studies. Nat Commun. 2021;12:738.",
    "NEW2": "Squair BW, Gautier C, Köhler D, Narendra V, Fagni F, Zande B, et al. Confronting false discoveries in "
            "single-cell differential expression. Nat Commun. 2021;12:5692.",
    "NEW3": "Hafemeister C, Satija R. Normalization and variance stabilization of single-cell RNA-seq data using "
            "regularized negative binomial regression. Genome Biol. 2019;20:296.",
    "NEW4": "Townes FW, Hicks SC, Aryee MJ, Irizarry RA. Feature selection and dimension reduction for single-cell "
            "RNA-seq based on a multinomial model. Genome Biol. 2019;20:295.",
    "NEW5": "Luecken MD, Theis FJ. Current best practices in single-cell RNA-seq analysis: a tutorial. Mol Syst Biol. "
            "2019;15:e8746.",
    "NEW6": "Yang S, Corbett SE, Gong Y, Johnson KA, Yooseph S, Vandelinder V, et al. Decontamination of ambient RNA "
            "in single-cell RNA-seq with DecontX. Genome Biol. 2020;21:57.",
}

# ---------- 插入引用锚点（必须唯一） ----------
anchors = [
    ("which overstates the evidence.", "which overstates the evidence ^NEW1, NEW2^."),
    ("library-size normalization (×(10⁴)) followed by log1p, in a fixed conda environment",
     "library-size normalization (×(10⁴)) followed by log1p ^NEW3, NEW5^, in a fixed conda environment"),
    ("(iii) log1p(counts / total counts × 10⁴).", "(iii) log1p(counts / total counts × 10⁴) ^NEW4^."),
    ("ambient RNA, cell-state composition within a class, and doublet structure are not separately controlled here",
     "ambient RNA ^NEW6^, cell-state composition within a class, and doublet structure are not separately "
     "controlled here"),
]
for old, new in anchors:
    n = text.count(old)
    assert n == 1, "锚点 %d 次：%r" % (n, old[:60])
    text = text.replace(old, new)

# ---------- 切分 ----------
i_refs = text.index("## References")
i_fig = text.index("## Figure legends")
head, refblock, tail = text[:i_refs], text[i_refs:i_fig], text[i_fig:]

old_entries = {}
for line in refblock.split("\n"):
    m = re.match(r"^(\d+)\. (.+)$", line.strip())
    if m:
        old_entries[int(m.group(1))] = m.group(2)
assert len(old_entries) == 58, "解析到 %d 条旧文献" % len(old_entries)

CIT = re.compile(r"\^(\d[\d,\s]*?|NEW\d(?:,\s*NEW\d)*)\^")


def tokens(s):
    return [t.strip() for t in s.split(",")]


order, mapping = [], {}
for m in CIT.finditer(head):
    for t in tokens(m.group(1)):
        if t not in mapping:
            mapping[t] = len(order) + 1
            order.append(t)
assert len(order) == 64, "首次出现顺序共 %d 个引用" % len(order)
assert all(old_entries[int(t)] for t in order if not t.startswith("NEW"))


def rewrite(m):
    nums = sorted(mapping[t] for t in tokens(m.group(1)))
    return "^" + ", ".join(str(n) for n in nums) + "^"


new_head = CIT.sub(rewrite, head)

new_entries = []
for i, t in enumerate(order, 1):
    new_entries.append("%d. %s" % (i, NEW[t] if t.startswith("NEW") else old_entries[int(t)]))

new_refblock = "## References\n\n" + "\n".join(new_entries) + "\n\n"
out = new_head + new_refblock + tail
MS.write_text(out, encoding="utf-8")

# ---------- 自检 ----------
h = out[:out.index("## References")]
seen, last = [], 0
for m in CIT.finditer(h):
    for t in tokens(m.group(1)):
        v = int(t)
        if v not in seen:
            assert v == last + 1, "首次出现顺序断裂：见到 %d，期望 %d" % (v, last + 1)
            last = v
            seen.append(v)
print("引用总数 %d，首次出现序列 1..%d 连续" % (len(mapping), last))
print("参考文献条数", len(new_entries))
print("新增条目：")
for i, t in enumerate(order, 1):
    if t.startswith("NEW"):
        print("  %d ← %s" % (i, t))
