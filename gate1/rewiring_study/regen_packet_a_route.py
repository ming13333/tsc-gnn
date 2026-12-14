# -*- coding: utf-8 -*-
"""改稿后重生成 review_packet.md 第 4 节行号表与第 5.1 节数值卡（2026-12-14，A 路线）。

行号不手填：按每行「起行文字」在最新稿件里定位，末行取文件末尾。
"""
import re
from pathlib import Path

BASE = Path(r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study")
MS = BASE / "manuscript_bmc_v1.md"
PK = BASE / "review_packet.md"
lines = MS.read_text(encoding="utf-8").split("\n")
N = len(lines)

# (节标签, 起行文字, 一句话)
ROWS = [
    ("Abstract", "## Abstract", "三段式 332 词；主结论=证据分级 + 边集超额审计，非工具"),
    ("Background", "## Background", "GRN 方法综述 → 固定图不增预测 + 边集统计需匹配先验对照 → 声明 TSC-GNN 定位"),
    ("Results（总起）", "## Results", "四种证据标签由设计能力定；审计陈述与发现同权"),
    ("· 预测精度", "### Predictive accuracy", "90 配置：4 显著更优 / 0 更差 / 86 不显著"),
    ("· ΔW 是什么", "### What the coupling statistic", "统计量本身不新，纪律才是贡献"),
    ("· 库级能承载什么", "### What the edge-level estimate", "库为独立单位；边 Jaccard=0；9.14× 为被审计对象；分层全撤"),
    ("· 匹配先验审计", "### Matched-prior and depth controls",
     "400 随机先验 p=0.66；纯深度伪对照 11.48×；深度校正残差 1.16–1.23×；时间对照 1.13×；12v12 仅约 43 边"),
    ("· 时序对比", "### Temporal coupling contrasts describe", "炎症–血管–缺氧程序；TF 排序；14/15 已知卒中 TF"),
    ("· 单队列验证", "### Independent single-cohort", "GSE332910 独立复现；端点检出率高；边缘 TF 排名中游"),
    ("· L1 跨队列", "### Level 1, Cross-cohort", "ρ = 0.48–0.55，p < 1e-15"),
    ("· L3 跨物种", "### Cross-species regulatory", "OR 27 / 16.5 / 4.6；人血 BH-q = 1.1e-8；PAX6 负对照亦激活"),
    ("· L4 药物逆转", "### Drug-perturbation relevance", "LINCS 方向一致，置换 p ≈ 0.33 不显著，无化合物提名"),
    ("· L5 因果支持", "### Program-level directional", "三层三角验证；程序级支持，语境门控"),
    ("· 跨模态合成", "### Cross-modality synthesis", "三层证据图（Fig 6）"),
    ("· 细胞通讯", "### Cell–cell communication remodelling across", "CellChat；22 对 LR 在 2 d 与 14 d 一致"),
    ("· 稳健性", "### Robustness of the rewiring", "21 配置网格 + Table 2；先验/校正/重采样三轴"),
    ("Discussion（总起）", "## Discussion", "与既往生物学、与替代计算方法的关系；新增第四条贡献=审计"),
    ("· 方法学边界", "### A methodological boundary", "90 配置结论与解释力价值"),
    ("· 预测为何失败", "### Why prediction failed", "图未扩大线性假设空间"),
    ("· 边不稳与超额", "### Edge instability and edge-set excess", "边级不稳与边集超额是两种失败模式；随机图 ρ=0.555 警示"),
    ("· 未来方向", "### Future directions", "三条：可学习图 / 深读头 / 换疾病"),
    ("· 局限", "### Limitations of the study", "十段，含时间轴可识别性、先验审计边界、marker 富集撤回"),
    ("Conclusions", "## Conclusions", "两条边界；只剩 TF 排序稳定与审计结论"),
    ("Methods", "## Methods", "—"),
    ("· 数据来源", "### Data sources", "四个小鼠队列（含 GSE332910）+ 人血 + TF-KO + CRISPRi"),
    ("· GRN 构建", "### Gene-regulatory network", "DoRothEA A–C，方向与符号取自先验"),
    ("· TSC-GNN", "### TSC-GNN: state-conditioned", "ΔW 定义、细胞入样与拼接轴、PC 构成校正、置换 FDR、1% 检出过滤、零转移校准"),
    ("· 库级重估", "### Replicate-level re-estimation", "库为单位、Fisher-z 聚合、C(8,4)=70、联合零分布、分层与阈值敏感性"),
    ("· 匹配先验与深度匹配", "### Matched-prior, normalisation", "随机先验构造、配对打乱、三种标准化、thinning、float64"),
    ("· 细胞通讯", "### Cell–cell communication remodelling", "CellChat 参数与 24 h 覆盖限制"),
    ("· 跨物种", "### Cross-species test", "人先验 OR 检验 + 模块共激活"),
    ("· 药物逆转", "### Drug reversal via LINCS", "反向匹配 + 规模匹配置换"),
    ("· 公开扰动", "### Public TF-perturbation", "SigCom / 原生谱系 KO / Replogle CRISPRi"),
    ("· 预测基准", "### Prediction benchmark", "10 种子 × 5 图型 × 2 任务 = 90 配置"),
    ("· 可复现", "### Reproducibility", "代码、种子、冻结规则、2.81 GB 缓存可重算"),
    ("· 命名说明", "### Naming and architectural", "为何保留 TSC-GNN 缩写"),
    ("· 统计分析", "### Statistical analysis", "置换、联合零分布、BH、边级 BH 无拒绝"),
    ("· AI 使用", "### Use of generative AI tools", "BMC 要求的披露子节"),
    ("缩写表", "## List of abbreviations", "—"),
    ("Declarations", "## Declarations", "七子节：伦理/同意/可用性/利益/资助/贡献/致谢"),
    ("References", "## References", "64 条 Vancouver，**投喂时删**"),
    ("图例", "## Figure legends", "Fig 1–9"),
]

starts = []
for lab, head, desc in ROWS:
    exact = [i for i, l in enumerate(lines, 1) if l.strip() == head]
    idx = exact if exact else [i for i, l in enumerate(lines, 1) if l.startswith(head)]
    assert len(idx) >= 1, "找不到 %r" % head
    starts.append(idx[0])

# 单调性：后一行起点必须大于前一行（允许相等仅当同一行不可能）
for k in range(1, len(starts)):
    assert starts[k] > starts[k - 1], "%s 起点 %d 未超过 %s 的 %d" % (
        ROWS[k][0], starts[k], ROWS[k - 1][0], starts[k - 1])

tbl = ["| 节 | 行号 | 起行文字 | 一句话 |", "|---|---|---|---|"]
for k, (lab, head, desc) in enumerate(ROWS):
    a = starts[k]
    b = starts[k + 1] - 1 if k + 1 < len(starts) else N
    tbl.append("| %s | L%d–%d | `%s` | %s |" % (lab, a, b, head, desc))
block = "\n".join(tbl)

pk = PK.read_text(encoding="utf-8")
i0 = pk.index("## 4. 稿件骨架")
i1 = pk.index("## 5.")
head_part = pk[:i0]
tail_part = pk[i1:]
new4 = ("## 4. 稿件骨架（章节 + 行号 + 起行文字 + 一句话）\n\n> 起行文字用于 `check_packet.py` 校验行号是否失效；"
        "不要手改行号，改稿后重跑脚本。\n\n" + block + "\n\n")
PK.write_text(head_part + new4 + tail_part, encoding="utf-8")
print("第 4 节重建：%d 行锚点，末行 L%d" % (len(ROWS), N))

# ---------- 5.1 数值卡 ----------
wc = lambda s: len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.]*", s))
refs_first = next(i for i, l in enumerate(lines, 1) if l.startswith("## References"))
fig_first = next(i for i, l in enumerate(lines, 1) if l.startswith("## Figure legends"))
abs_first = next(i for i, l in enumerate(lines, 1) if l.startswith("## Abstract"))
meth_first = next(i for i, l in enumerate(lines, 1) if l.startswith("## Methods"))
body = wc("\n".join(lines[:refs_first - 1]))
concl = wc("\n".join(lines[abs_first - 1:meth_first - 1]))
n_refs = len(re.findall(r"^\d+\. ", "\n".join(lines[refs_first - 1:fig_first - 1]), re.M))
n_fig = len(re.findall(r"^\*\*Figure \d+", "\n".join(lines), re.M))
n_tab = len(re.findall(r"^\*\*Table \d+", "\n".join(lines), re.M))
abs_txt = "\n".join(l for l in lines[10:20] if l.strip() and not l.startswith("##") and not l.startswith("**Keywords"))
abs_words = wc(abs_txt)

pk = PK.read_text(encoding="utf-8")
old_a = re.search(r"- 正文（L1–\d+）\*\*[\d,]+ 词\*\*；Abstract→Conclusions（L\d+–\d+）\*\*[\d,]+ 词\*\*；参考文献 [^\n]*", pk)
assert old_a, "5.1 第一行未匹配"
pk = pk[:old_a.start()] + ("- 正文（L1–%d）**%s 词**；Abstract→Conclusions（L%d–%d）**%s 词**；参考文献 %s 条"
                           % (refs_first - 1, format(body, ","), abs_first, meth_first - 1,
                              format(concl, ","), n_refs)) + pk[old_a.end():]

old_b = re.search(r"- \d+ 图 / \d+ 表 / \d+ 文献 / \d+ 个一级章节；\*\*摘要 \d+ 词\*\*", pk)
assert old_b, "5.1 第二行未匹配"
pk = pk[:old_b.start()] + ("- %d 图 / %d 表 / %d 文献 / %d 个一级章节；**摘要 %d 词**"
                           % (n_fig, n_tab, n_refs,
                              len(re.findall(r"^## ", "\n".join(lines), re.M)), abs_words)) + pk[old_b.end():]
PK.write_text(pk, encoding="utf-8")
print("5.1 更新：正文 %s / A→C %s / 文献 %d / 图 %d / 表 %d / 摘要 %d"
      % (format(body, ","), format(concl, ","), n_refs, n_fig, n_tab, abs_words))
