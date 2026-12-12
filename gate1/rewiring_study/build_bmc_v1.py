"""
⚠️ 一次性重构脚本（2026-12-11 跑过一次）。源文件是 iScience 版 `manuscript_r2_v1.md`，
   而 `manuscript_bmc_v1.md` 之后又被手工改过多轮（数值、图注、署名），**重跑本脚本会用旧源
   覆盖现稿**。manuscript_bmc_v1.md 才是唯一权威，勿重跑；此处仅同步署名块以防误用。

把 manuscript_r2_v1.md 重构为 BMC Bioinformatics Research article 结构。
输出：
  manuscript_bmc_v1.md   主稿
  Supplementary_BMC_v1.md 补充材料
原则：只做结构重排与标题规范化，不改动任何数据与论断；
      两处已知结构缺陷（Table 2 表体缺失、Table 2 标题重复）按台账处理。
"""
import re

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
SRC = BASE + "/manuscript_r2_v1.md"
OUT = BASE + "/manuscript_bmc_v1.md"
SUP = BASE + "/Supplementary_BMC_v1.md"

lines = open(SRC, encoding="utf-8").read().split("\n")


def blk(a, b):
    """1-based inclusive"""
    return lines[a - 1:b]


def head(s):
    """规范化标题：去掉 ** 加粗"""
    m = re.match(r"^(#{1,6})\s*(.*)$", s)
    if not m:
        return s
    return m.group(1) + " " + m.group(2).replace("**", "").strip()


def clean_block(b):
    out = []
    for s in b:
        out.append(head(s) if s.lstrip().startswith("#") else s)
    return out


# ---------- 边界断言 ----------
checks = {
    1: "Decomposing TF",
    11: "## **Abstract**",
    15: "## **Introduction**",
    26: "## **Results**",
    161: "## **Discussion**",
    197: "## **Conclusion",
    199: "## **Resource availability**",
    222: "## References",
    277: "**Figure 1.",
    292: "**Table 2.** Summary of significant rewiring edges",
    293: "### **KEY RESOURCES TABLE**",
    318: "### **EXPERIMENTAL MODEL",
    320: "### **METHOD DETAILS**",
    321: "### **Data sources**",
    382: "### **QUANTIFICATION",
    385: "**Supplementary Figures**",
    392: "**Supplementary Tables**",
    558: "**Supplementary Text**",
}
for ln, frag in checks.items():
    got = lines[ln - 1]
    assert frag in got, f"BOUNDARY MISMATCH at line {ln}: expected {frag!r}, got {got[:60]!r}"
print("[ok] 全部边界断言通过")

# ---------- 各块 ----------
title = blk(1, 5)
keywords = blk(13, 14)
background = blk(15, 25)
results = blk(26, 160)
discussion = blk(161, 196)
conclusion = blk(197, 198)
resource = blk(199, 208)
contrib = blk(209, 211)
funding = blk(212, 213)
ack = blk(214, 215)          # 216 行是旧 AI 声明，弃用
coi = blk(217, 218)
ethics_note = blk(219, 221)
refs = blk(222, 276)
figs = [l for l in blk(277, 291) if not l.lstrip().startswith("![")]
krt = blk(293, 317)
exp_model = blk(318, 319)
methods = blk(321, 383)
supp_figs = blk(385, 391)
supp_tables = blk(392, 557)
supp_text = blk(558, 564)

# ---------- Results 的两处修正 ----------
res = clean_block(results)
# 1) 删掉表体缺失的 Table 2 标题（原第 59 行），并把正文对它的引用去掉
res = [l for l in res if not l.startswith("**Table 2.** Independent single-cohort validation")]
# 2) 原 Table 3 顺延为 Table 2
res = [l.replace("**Table 3.** Sensitivity", "**Table 2.** Sensitivity") for l in res]
# 3) 表标题内重复加粗清理
res = [l.replace("**Table 1.** **What each evidence level supports and does not support.**",
                 "**Table 1.** What each evidence level supports and does not support.") for l in res]
res_txt = "\n".join(res)
res_txt = res_txt.replace("q = 0.96–0.99 (Table 2).", "q = 0.96–0.99.")

# 4) 节序修正：原稿把「独立队列验证」整节插在「Temporal rewiring」标题与其正文之间，
#    导致两个标题相邻。把该节移到 Table 1 之后、Level 1 之前。
res_l = res_txt.split("\n")
i_tt = next(i for i, l in enumerate(res_l) if l.startswith("### Temporal rewiring"))
i_iv = next(i for i, l in enumerate(res_l) if l.startswith("### Independent single-cohort"))
i_ap = next(i for i, l in enumerate(res_l) if l.startswith("Applying state-conditioned rewiring"))
i_l1 = next(i for i, l in enumerate(res_l) if l.startswith("### Level 1"))
assert i_tt < i_iv < i_ap < i_l1, (i_tt, i_iv, i_ap, i_l1)
res_l = res_l[:i_tt + 1] + [""] + res_l[i_ap:i_l1] + res_l[i_iv:i_ap] + res_l[i_l1:]
res_txt = "\n".join(res_l)

# ---------- Methods 整理 ----------
m = [head(l) if l.lstrip().startswith("#") else l for l in methods]
m = [l for l in m if not l.startswith("### METHOD DETAILS")]
m = [l.replace("### 2.7 Public TF-perturbation re-analysis", "### Public TF-perturbation re-analysis") for l in m]
m = [l.replace("### QUANTIFICATION AND STATISTICAL ANALYSIS", "### Statistical analysis") for l in m]
methods_txt = "\n".join(m).strip()

# ---------- 摘要（三段，≤350 词）----------
ABSTRACT = """**Background.** Single-cell atlases resolve when and where cells change after injury, but their regulatory interpretation is usually reported at the level of a network or an activity score, without stating which parts of that network the data can support. We present an evidence-graded framework that decomposes transcription-factor (TF)–target coupling change onto a fixed, literature-curated directed prior (DoRothEA) and, at each level of the resulting ladder, states what the numbers establish and what they do not.

**Results.** The coupling statistic ΔW is a differential Pearson correlation restricted to prior edges: a descriptive decomposition of co-expression change, not an inferred causal rewiring. The prior determines which couplings are annotated, not their value. Applied to mouse ischaemic stroke (three cohorts, 24 h to 14 d), the framework recovers an inflammatory–vascular–hypoxic program whose master-regulator rankings reproduce across cohorts (Spearman ρ = 0.48–0.55) and in an independent dataset (ρ = 0.48). Two negative results bound the method. A fixed graph with a linear readout confers no stable predictive advantage over a matched linear baseline (significant in 4 of 90 configurations, all from one seed's combinatorial split, none favouring the baseline). Individual edges do not reproduce: across replicate libraries the edge-level Jaccard is 0.000 and ΔW correlates at ρ = +0.007, and with four sequencing libraries per arm the smallest attainable permutation p is 2/70 = 0.029, so per-edge FDR is unattainable. What survives is a property of the edge set: coupling change is enriched 11.4-fold over the permutation null, and remains enriched 3.3-fold within one endothelial subtype and 9.8-fold within microglia once cell composition is held fixed.

**Conclusions.** External evidence is graded accordingly: cross-species structural conservation and module co-activation in human stroke blood, drug-reversal hypotheses that do not exceed chance (p ≈ 0.33), and program-level directional support that is context-gated. No edge-level inference and no therapeutic target is claimed. A fixed causal graph need not improve perturbation prediction accuracy, yet it makes a per-edge, annotatable and falsifiable quantity reportable; the ladder states that boundary at every level instead of leaving the reader to infer it."""

aw = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.]*", ABSTRACT))
print(f"[ok] 摘要词数 = {aw}")
assert aw <= 350, f"摘要超 350 词：{aw}"

# ---------- Declarations ----------
DECL = """## Declarations

### Ethics approval and consent to participate

This study is a computational re-analysis of publicly available, previously published datasets and involved no human participants, human specimens or animals. Institutional review board approval and animal care and use approval were therefore not required. All animal experiments in the original studies were conducted under protocols approved by the respective institutional animal care and use committees, as stated in the original publications. Human blood samples in GSE16561 were collected under institutional ethics approval as described by the original authors.

### Consent for publication

Not applicable.

### Availability of data and materials

The datasets supporting the conclusions of this article are available in the NCBI Gene Expression Omnibus repository under accession numbers GSE174574, GSE197731 and GSE225948 (mouse single-cell RNA-seq), GSE16561 (human stroke whole-blood bulk RNA-seq), GSE269122 (Sox10 conditional knockout) and GSE273163 (Cebpb heterozygous knockout). The K562 genome-scale CRISPRi data are available at Figshare (20029387). All original code has been deposited at Zenodo (DOI: 10.5281/zenodo.21289784) and is publicly available at https://github.com/ming13333/tsc-gnn. This study generated no new materials. Further information is available from the corresponding author on reasonable request.

### Competing interests

The authors declare that they have no competing interests.

### Funding

The authors received no specific funding for this work.

### Authors' contributions

W.H. conceived and supervised the study. M.L. designed the computational framework, implemented the pipeline, carried out the data analysis, validated the reproducibility pipeline, and prepared the figures and tables. Both authors wrote the manuscript, read it critically, and approved the final version. M.L. is the corresponding author and is responsible for all correspondence and for data and code availability.

Using the CRediT taxonomy: **Conceptualization**, W.H.; **Methodology**, M.L.; **Software**, M.L.; **Formal analysis**, M.L.; **Data curation**, M.L.; **Validation**, M.L.; **Visualization**, M.L.; **Writing – original draft**, W.H., M.L.; **Writing – review & editing**, W.H., M.L.; **Supervision, project administration**, W.H.

### Acknowledgements

The authors thank colleagues at the Department of Neurosurgery, Lishui Central Hospital, the Fifth Affiliated Hospital of Wenzhou Medical University, for helpful discussions. Ming Luo (lm962272@gmail.com) is the corresponding author and is responsible for all correspondence and for data and code availability.
"""

# ---------- AI 使用披露（放入 Methods 末尾）----------
AI_SECTION = """### Use of generative AI tools

Generative AI tools were used in a supportive capacity only. {TOOL} was used to (i) revise language for readability and grammatical consistency in author-written text; (ii) suggest section ordering and heading wording; (iii) assist in writing and debugging Python scripts for metadata harmonisation, ΔW computation, permutation testing, robustness scans and figure generation; (iv) cross-check bibliographic metadata against Crossref records; and (v) discuss alternative statistical formulations, including the form of the permutation statistic, the aggregation order of Fisher-z transformed correlations and multiplicity control, as well as possible strategies for responding to reviewer comments.

All analytical decisions were made by the authors. All scripts were executed, debugged and validated by the authors, and every numerical result reported here derives from the authors' own runs on the deposited data; numerical conservation was checked across manuscript revisions. No text, table, figure or reference entry was generated from a prompt and used without author verification. No generative image tools were used: all figures were produced by analysis scripts or drawn as vector schematics. The authors take full responsibility for the content of the manuscript.""".replace(
    "{TOOL}", "A large language model assistant (WorkBuddy, version 5.3.8)"
)

# ---------- List of abbreviations ----------
ABBR = """## List of abbreviations

ΔW, differential TF–target coupling change; BH, Benjamini–Hochberg; cKO, conditional knockout; EC, endothelial cell; ECM, extracellular matrix; FDR, false discovery rate; GEO, Gene Expression Omnibus; GNN, graph neural network; GRN, gene-regulatory network; KO, knockout; LINCS, Library of Integrated Network-based Cellular Signatures; LR, ligand–receptor; MCAO, middle cerebral artery occlusion; MWU, Mann–Whitney U; OE, overexpression; PC, principal component; scRNA-seq, single-cell RNA sequencing; TF, transcription factor; WT, wild type."""

# ---------- Title page ----------
TITLEPAGE = """# Decomposing TF–Target Coupling Change in Single-Cell Data: A Fixed-Prior Framework with Evidence Grading, Applied to Ischemic Stroke

**Wenwu Huang^1^, Ming Luo^1^**

^1^ Department of Neurosurgery, Lishui Central Hospital, the Fifth Affiliated Hospital of Wenzhou Medical University, Lishui 323000, Zhejiang, China

**ORCID:** Wenwu Huang, 0009-0008-8080-8777; Ming Luo, 0009-0005-4834-179X

**Corresponding author:** Ming Luo, Department of Neurosurgery, Lishui Central Hospital, the Fifth Affiliated Hospital of Wenzhou Medical University, Lishui 323000, Zhejiang, China. Email: lm962272@gmail.com"""

# ---------- 拼装 ----------
kw_line = "**Keywords:** " + keywords[1].strip() if len(keywords) > 1 else ""
bg = "\n".join(clean_block(background)).replace("## Introduction", "## Background", 1)

parts = []
parts.append(TITLEPAGE)
parts.append("\n## Abstract\n\n" + ABSTRACT)
parts.append("\n" + kw_line)
parts.append("\n" + bg.strip())
parts.append("\n## Results\n\n" + res_txt.split("## Results", 1)[1].lstrip("\n"))
parts.append("\n" + "\n".join(clean_block(discussion)).strip())
parts.append("\n" + "\n".join(clean_block(conclusion)).replace("## Conclusion", "## Conclusions").strip())
parts.append("\n## Methods\n\n" + methods_txt)
parts.append("\n" + AI_SECTION)
parts.append("\n" + ABBR)
parts.append("\n" + DECL)
parts.append("\n" + "\n".join(refs).strip())
parts.append("\n## Figure legends\n\n" + "\n".join(figs).strip())

main = "\n".join(parts).replace("\n\n\n", "\n\n")

# ---------- 悬空编号与语法清理（STAR 小节编号在 BMC 版不存在）----------
fixes = [
    ("reports edge-level ΔW (3.3) yet", "reports edge-level ΔW yet"),
    ("consistency check (3.9, 4.4);", "consistency check;"),
    ("the analytical approximation described in 2.9",
     'the analytical approximation described under "Statistical analysis"'),
    ("a directed causal TF→target graph, direction and sign (activation/repression) are taken",
     "a directed causal TF→target graph; direction and sign (activation/repression) are taken"),
]
for a, b in fixes:
    n = main.count(a)
    assert n == 1, f"替换目标出现 {n} 次: {a[:50]}"
    main = main.replace(a, b)

open(OUT, "w", encoding="utf-8").write(main)

# ---------- 补充材料 ----------
def tidy(b):
    out = []
    for l in b:
        s = l.rstrip()
        if s.strip() in ("**Supplementary Figures**", "**Supplementary Tables**", "**Supplementary Text**"):
            continue
        if s.strip() in ("-", "- ", ""):
            continue
        out.append(s)
    return out


S12_S13 = """**Replicate-level re-analysis of GSE225948.** Dataset: brain samples, young arm (8–10 weeks). The 2 d comparison is 4 sham libraries versus 4 stroke libraries; each library pools 4–5 hemispheres, so the independent unit is the library, not the cell. All rules were fixed before any value was inspected (frozen rule files deposited with the code). Statistics: per-library Pearson r → artanh → equal-weight group mean → ΔW_z = mean(stroke) − mean(sham); exact permutation of library labels (C(8,4) = 70 allocations, observed included, two-sided); the smallest attainable p is 2/70 = 0.0286, so Benjamini–Hochberg cannot return q < 0.05 for an edge set of this size.

---

"""

v2p = BASE + "/Supplementary_Tables_S12_S13_v2.md"
v2 = open(v2p, encoding="utf-8").read().split("\n")
s12_body = [l for l in v2[8:] if l.strip() != "---"]
s12_body_txt = "\n".join(s12_body).strip()

sup_parts = [
    "# Supplementary material — Decomposing TF–Target Coupling Change in Single-Cell Data\n",
    "\n## Supplementary Figures\n\n" + "\n".join(tidy(supp_figs)),
    "\n## Supplementary Tables\n\n" + "\n".join(tidy(supp_tables)) + "\n\n" + S12_S13 + s12_body_txt,
    "\n## Supplementary Text\n\n" + "\n".join(tidy(supp_text)),
]
open(SUP, "w", encoding="utf-8").write("\n".join(sup_parts))

# ---------- 报告 ----------
print(f"[ok] 主稿 -> {OUT}")
print(f"[ok] 补充材料 -> {SUP}")
print(f"主稿行数 {len(main.splitlines())}, 字符 {len(main)}")
print(f"补充材料行数 {len(open(SUP, encoding='utf-8').read().splitlines())}")
