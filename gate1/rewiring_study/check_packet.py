"""校验 review_packet.md 与 manuscript_bmc_v1.md 是否仍然一致。

检查三件事：
1. 第 4 节每一行的“起行文字”是否确实出现在所标行号处（行号失效即报错）；
2. 第 5.1 节的词数、图表数、文献数与源文件实测值是否一致；
3. 第 7 节引用的文件是否存在。

用法：python check_packet.py
退出码 0 = 全部通过；1 = 有失效项（此时不要投喂，先重跑本脚本修包）。
"""
import re
import sys
from pathlib import Path

BASE = Path(r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study")
PKT = BASE / "review_packet.md"
MS = BASE / "manuscript_bmc_v1.md"

fails = []
ok = 0


def note(cond, msg):
    global ok
    if cond:
        ok += 1
    else:
        fails.append(msg)
        print("  FAIL:", msg)


lines = MS.read_text(encoding="utf-8").split("\n")
text = "\n".join(lines)
packet = PKT.read_text(encoding="utf-8")

# ---------- 1. 第 4 节行号校验 ----------
print("[1] 第 4 节行号")
row = re.compile(r"^\|\s*([^|]+?)\s*\|\s*L(\d+)[–\-](\d+)\s*\|\s*`([^`]+)`\s*\|", re.M)
n_rows = 0
for m in row.finditer(packet):
    sec, a, b, head = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    n_rows += 1
    note(b <= len(lines), f"{sec}: 终止行 {b} 超出文件长度 {len(lines)}")
    note(lines[a - 1].startswith(head.split("(")[0].strip()),
         f"{sec}: L{a} 应以 {head!r} 开头，实际 {lines[a-1][:40]!r}")
note(n_rows >= 40, f"第 4 节只解析到 {n_rows} 行，疑似表格被破坏")
print(f"  {n_rows} 行已解析")

# ---------- 2. 第 5.1 节数字校验 ----------
print("[2] 第 5.1 节数字")


def wc(a, b):
    s = "\n".join(lines[a - 1:b])
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.]*", s))


refs_first = next(i for i, l in enumerate(lines, 1) if l.startswith("## References"))
meth_first = next(i for i, l in enumerate(lines, 1) if l.startswith("## Methods"))
abs_first = next(i for i, l in enumerate(lines, 1) if l.startswith("## Abstract"))
# 范围按节标题动态取，改稿后行号漂移不会静默通过
body = wc(1, refs_first - 1)
concl = wc(abs_first, meth_first - 1)
refs_last = next(i for i, l in enumerate(lines, 1) if l.startswith("## Figure legends")) - 1
n_refs = len(re.findall(r"^\d+\. ", "\n".join(lines[refs_first - 1:refs_last]), re.M))
n_fig = len(re.findall(r"^\*\*Figure \d+", text, re.M))
n_tab = len(re.findall(r"^\*\*Table \d+", text, re.M))

abstract = "\n".join(l for l in lines[10:20]
                     if l.strip() and not l.startswith("##")
                     and not l.startswith("**Keywords"))
abs_words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.]*", abstract))

checks = [
    ("正文词数", f"{body:,}", body),
    ("Abstract→Conclusions 词数", f"{concl:,}", concl),
    ("参考文献条数", str(n_refs), n_refs),
    ("图数", str(n_fig), n_fig),
    ("表数", str(n_tab), n_tab),
    ("摘要词数", str(abs_words), abs_words),
]
for label, stated, actual in checks:
    note(stated in packet, f"第 5.1 节未出现 {label}={stated}（实测 {actual}）")
    if label in ("正文词数", "Abstract→Conclusions 词数"):
        note(int(stated.replace(",", "")) == actual,
             f"{label} 包内 {stated} ≠ 实测 {actual}")
    elif label != "摘要词数":
        note(int(stated) == actual, f"{label} 包内 {stated} ≠ 实测 {actual}")
    else:
        stated_n = re.search(r"摘要 (\d+) 词", packet)
        note(stated_n is not None and int(stated_n.group(1)) == actual,
             f"摘要词数：包内 {stated_n.group(1) if stated_n else '缺失'} ≠ 实测 {actual}")

# ---------- 3. 第 7 节路径校验 ----------
print("[3] 第 7 节引用文件")
for rel in ["Supplementary_BMC_v1.md", "Cover_Letter_BMC_2026-12-11.md",
            "AI使用披露_BMC_2026-12-11.md", "RULES.md"]:
    p = (BASE.parent.parent / rel) if rel == "RULES.md" else (BASE / rel)
    note(p.exists(), f"缺失：{p}")
for rel in ["../w3_ec_robustness/W3_robustness.csv",
            "../w2_sample_level/W2_summary.txt",
            "../w2_sample_level/FROZEN_RULES.md",
            "../w3_ec_robustness/W3_FROZEN_RULES.md"]:
    note((BASE / rel).resolve().exists(), f"缺失：{rel}")

# ---------- 汇总 ----------
print(f"\n通过 {ok} 项，失败 {len(fails)} 项")
if fails:
    print("包已失效：先修 review_packet.md 第 4/5 节，再投喂。")
    sys.exit(1)
print("一致性校验全部通过。")
