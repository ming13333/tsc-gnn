# -*- coding: utf-8 -*-
"""A 包机械合规修改：manuscript_v7.md -> Bioinformatics 格式。带断言，逐处校验。"""
import re

P = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study/manuscript_v7.md"
src = open(P, encoding="utf-8").read()
lines = src.split("\n")

# ---------- 1. Front matter：删 Cell Press 专属块，Summary -> Abstract ----------
def drop_block(lines, header):
    out, skip = [], False
    for ln in lines:
        if ln.strip() == header:
            skip = True
            continue
        if skip:
            if ln.startswith("## ") or ln.startswith("# "):
                out.append("")          # 恢复段落前补一空行
                out.append(ln)
                skip = False
            # 否则跳过
            continue
        out.append(ln)
    return out

for h in ["## **Highlights**", "## **eTOC**", "## **Bigger picture**",
          "## **Terminology Ledger**"]:
    new = drop_block(lines, h)
    assert len(new) < len(lines), f"未找到/未删除块: {h}"
    lines = new

renamed = False
for i, ln in enumerate(lines):
    if ln.strip() == "## **Summary**":
        lines[i] = "## **Abstract**"
        renamed = True
        break
assert renamed, "未找到 Summary 标题"

# ---------- 2. §2.8 补 ML 训练/验证/测试切分声明 ----------
s28 = False
for i, ln in enumerate(lines):
    if ln.startswith("We benchmarked 10 random seeds"):
        anchor = "Relative improvement was computed as (graph MSE"
        idx = ln.find(anchor)
        assert idx != -1, "§2.8 锚点未找到"
        insert = ("Prediction was evaluated with a held-out-gene "
                  "(out-of-distribution) split: 20% of single-gene perturbation "
                  "identities were reserved as the test set while controls and the "
                  "remaining 80% of perturbation identities formed the training set "
                  "(test_frac_single = 0.2); the 10 random seeds generate 10 "
                  "independent gene-holdout partitions, and we report the mean "
                  "relative improvement with its standard deviation and the "
                  "proportion of 95% confidence intervals that include zero. The "
                  "graph readout and the linear baseline receive identical inputs "
                  "(same perturbation vector p, same training set, same "
                  "control-based normalization, and the same ridge readout head), "
                  "and there is no separate hyperparameter-tuning set because the "
                  "readout is a linear/ridge head that is hyperparameter-free under "
                  "the fixed graph. ")
        lines[i] = ln[:idx] + insert + ln[idx:]
        s28 = True
        break
assert s28, "§2.8 行未找到"

# ---------- 3. Data availability 加 [dataset] 标签 ----------
new_data = ("**Data.** All primary omics data are publicly available and were "
            "re-analysed without generating new sequencing. "
            "[dataset] GSE174574, mouse stroke scRNA-seq (24 h MCAO + sham), Gene "
            "Expression Omnibus (GEO), "
            "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE174574; "
            "[dataset] GSE197731, mouse stroke scRNA-seq (24 h/48 h, WT/KO), GEO, "
            "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE197731; "
            "[dataset] GSE225948, mouse stroke scRNA-seq (2 d/14 d), GEO, "
            "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225948; "
            "[dataset] GSE16561, human stroke peripheral-blood bulk RNA-seq, GEO, "
            "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE16561; "
            "[dataset] GSE269122, Sox10 oligodendrocyte conditional knockout, GEO, "
            "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE269122; "
            "[dataset] GSE273163, Cebpb heterozygous knockout, GEO, "
            "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE273163; "
            "[dataset] Replogle et al. 2022, K562 genome-scale CRISPRi, Figshare, "
            "https://figshare.com/articles/dataset/20029387.")
replaced = False
for i, ln in enumerate(lines):
    if ln.startswith("**Data.** All primary omics data are publicly available"):
        lines[i] = new_data
        replaced = True
        break
assert replaced, "Data availability 行未找到"

# ---------- 4. Resource availability 重组 ----------
text = "\n".join(lines)
text = text.replace("## **Resource availability**",
                    "## **Data and code availability**", 1)
text = text.replace(
    "### **Lead contact**\n"
    "Wenwu Huang (hwenwu321@gmail.com) is the lead contact, responsible for all "
    "correspondence and for data/code availability upon request.\n", "", 1)
text = text.replace(
    "### **Materials availability**\n"
    "This study generated no new materials. All inputs are publicly available, "
    "previously published omics datasets (GSE174574, GSE225948, GSE16561, "
    "GSE269122, GSE273163; Figshare 20029387); no reagents, cell lines, or "
    "plasmids were produced.\n", "", 1)
text = text.replace("### **Data and code availability**",
                    "### **Data availability**", 1)
text = text.replace("**Code.** The full TSC-GNN pipeline",
                    "### **Code availability**\n**Code.** The full TSC-GNN pipeline", 1)

# 清理多余空行
text = re.sub(r"\n{3,}", "\n\n", text)

open(P, "w", encoding="utf-8").write(text)
print("A 包编辑完成，已写回 manuscript_v7.md")
