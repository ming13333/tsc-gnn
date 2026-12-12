"""列出 manuscript_r2_v1.md 的区块结构（行号 + 标题），供 BMC 重构使用。"""
import re

P = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study/manuscript_r2_v1.md"
lines = open(P, encoding="utf-8").read().split("\n")

pat = re.compile(r"^(#{1,4} |\*\*Table [0-9]|\*\*Figure [0-9]|\*\*Table S|\*\*Supplementary Text)")
for i, l in enumerate(lines, 1):
    s = l.strip()
    if pat.match(s):
        print(f"{i:>4}  {s[:95]}")
print("TOTAL LINES", len(lines))
