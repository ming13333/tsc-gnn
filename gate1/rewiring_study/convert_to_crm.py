#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert manuscript_v9_crm.md (from Bioinformatics backup) to Cell Reports Methods format."""
import io

PATH = "manuscript_v9_crm.md"

with io.open(PATH, encoding="utf-8") as f:
    lines = f.readlines()

def find(lines, kw):
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("## ") and kw.lower() in s.lower():
            return i
    return None

# Find figure legends (bare bold, no ## prefix)
figleg_i = None
for i, ln in enumerate(lines):
    if ln.strip() == "**Figure Legends**":
        figleg_i = i; break

# Section boundaries (0-based line indices)
IM = find(lines, "Introduction")
ME = find(lines, "Methods")
RS = find(lines, "Results")
DI = find(lines, "Discussion")
CO = find(lines, "Conclusion")
DC = find(lines, "Data and code")
AU = find(lines, "Author Contributions")
FU = find(lines, "Funding")
AC = find(lines, "Acknowledgements")
DI2 = find(lines, "Declaration of interests")
ET = find(lines, "Ethical Statement")
RF = find(lines, "References")

assert all(x is not None for x in [IM,ME,RS,DI,CO,DC,AU,FU,AC,DI2,ET,RF,figleg_i]), \
    f"Missing: IM={IM} ME={ME} RS={RS} DI={DI} CO={CO} DC={DC} AU={AU} FU={FU} AC={AC} DI2={DI2} ET={ET} RF={RF} FL={figleg_i}"

# ---- Build sections ----
pre_title  = "".join(lines[0:IM])
intro      = "".join(lines[IM:ME])
intro_note = '\n*All methods are detailed in the STAR Methods section at the end of this article.*\n\n'
methods    = "".join(lines[ME+1:RS]).strip()  # skip the ## **Methods** header line
results    = "".join(lines[RS:DI])
discussion = "".join(lines[DI:CO])
conclusion = "".join(lines[CO:DC])
refs       = "".join(lines[RF:figleg_i])

# ---- Figure Legends: keep only Fig 1-6 + Table 1 (7 display items) ----
fl_block = lines[figleg_i:]
new_fl = ["**Figure Legends**\n"]
supp_fl = []  # moved to supplementary
skip = False
for ln in fl_block[1:]:  # skip the **Figure Legends** heading
    if "![Figure 7]" in ln or "Figure 7." in ln:
        skip = True; supp_fl.append(ln)
    elif "![Figure 8]" in ln or "Figure 8." in ln:
        skip = True; supp_fl.append(ln)
    elif ln.strip().startswith("![Figure") or ln.strip().startswith("**Figure"):
        skip = False; new_fl.append(ln)
    elif skip:
        supp_fl.append(ln)
    else:
        new_fl.append(ln)

# Remove Table 2 from Tables (in-text) note
tables_note = []
for ln in new_fl:
    if "Table 2" in ln and ("significant edges" in ln.lower() or "in-text" in ln.lower()):
        continue  # skip Table 2 line
    tables_note.append(ln)
# Fix wording: Tables 1 and 2 -> Table 1
for i, ln in enumerate(tables_note):
    ln = ln.replace("Tables 1 and 2 are", "Table 1 is")
    ln = ln.replace("Tables 1 and 2", "Table 1")
    tables_note[i] = ln

new_fl_text = "".join(tables_note)

# ---- Supplementary legends for moved items ----
supp_text = """
## Supplementary Information

![Supplementary Figure S3](figures/cellchat_rewiring_heatmap.png)
**Supplementary Figure S3. Cell-cell communication rewiring across stroke transitions, related to Figure 8.** Heatmap of log2(MCAO/sham) communication score for the 22 ligand-receptor pairs remodelled at both 2 d and 14 d; red = strengthening, blue = weakening. The 24 h point is powered by a second independent cohort (GSE197731), whose 24 h/48 h LR-pair sets and cross-cohort pathway/cell-type convergence are shown in Supplementary Fig. S2.

![Supplementary Figure S4](figures/figure7_evidence_ladder.png)
**Supplementary Figure S4. Five-level evidence ladder (L1-L5) visual summary, related to Figure 7.** Schematic showing the escalation from technical reproducibility (L1) through biological coherence (L2), cross-species convergence (L3), translational convergence (L4), to program-level directional causal support (L5). See Table 1 for numerical details.

**Supplementary Table S11.** Summary of significant rewiring edges per transition. *This table replaces former in-text Table 2.*
"""

# ---- Resource Availability (Cell Press format) ----
resource_avail = """## **Resource Availability**

### **Lead Contact**
Further information and requests for resources and reagents should be directed to and will be fulfilled by the Lead Contact, [INSERT NAME] ([INSERT EMAIL]).

### **Materials Availability**
This study did not generate new unique reagents.

### **Data and Code Availability**
**Data.** All primary omics data are publicly available and were re-analysed without generating new sequencing. [dataset] GSE174574, mouse stroke scRNA-seq (24 h MCAO + sham), GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE174574; [dataset] GSE197731, mouse stroke scRNA-seq (24 h/48 h, WT/KO), GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE197731; [dataset] GSE225948, mouse stroke scRNA-seq (2 d/14 d), GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225948; [dataset] GSE16561, human stroke peripheral-blood bulk RNA-seq, GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE16561; [dataset] GSE269122, Sox10 oligodendrocyte conditional knockout, GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE269122; [dataset] GSE273163, Cebpb heterozygous knockout, GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE273163; [dataset] Replogle et al. 2022, K562 genome-scale CRISPRi, Figshare, https://figshare.com/articles/dataset/20029387.

**Code.** The full TSC-GNN pipeline is implemented in Python 3 and released under an MIT licence. Source code and analysis scripts are publicly available at https://github.com/ming13333/tsc-gnn and archived on Zenodo (DOI: 10.5281/zenodo.21289784). The repository includes a conda environment file, a per-run SHA-256 manifest, and a worked example.

Any additional information required to reanalyse the data is available from the Lead Contact upon request.
"""

# ---- Keep existing post-text sections ----
auth_contrib = "".join(lines[AU:FU])
funding      = "".join(lines[FU:AC])
ack          = "".join(lines[AC:DI2])
decl         = "".join(lines[DI2:ET])
ethics       = "".join(lines[ET:RF])

# AI declaration - extract from ack if present, or add
ai_decl = ""
if "generative AI" not in ack and "generative ai" not in ack.lower():
    ai_decl = """
## **Declaration of Generative AI and AI-Assisted Technologies**
During the preparation of this manuscript, the authors used WorkBuddy (powered by Deepseek-V4-Flash) for assisting in literature citation matching, reference formatting, and generation of illustrative figures. The authors have reviewed and edited all output and take full responsibility for the content of this publication. No generative AI system was used to generate, interpret, or fabricate scientific data, results, or conclusions; all data processing, statistical analyses, and their interpretation were performed and verified by the authors.
"""

# ---- STAR Methods ----
star_methods = f"""
## STAR Methods

### KEY RESOURCES TABLE

| REAGENT or RESOURCE | SOURCE | IDENTIFIER |
|---|---|---|
| **Deposited Data** | | |
| GSE174574 (mouse MCAO 24h scRNA-seq) | GEO | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE174574 |
| GSE197731 (mouse tMCAO 24h/48h scRNA-seq) | GEO | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE197731 |
| GSE225948 (mouse stroke 2d/14d scRNA-seq) | GEO | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225948 |
| GSE16561 (human stroke bulk RNA-seq) | GEO | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE16561 |
| GSE269122 (Sox10 cKO bulk RNA-seq) | GEO | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE269122 |
| GSE273163 (Cebpb Hete KO bulk RNA-seq) | GEO | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE273163 |
| Replogle et al. 2022 (K562 CRISPRi) | Figshare | https://figshare.com/articles/dataset/20029387 |
| **Software and Algorithms** | | |
| Python 3.13 | Python Software Foundation | https://python.org |
| numpy 2.2.6 | NumPy | https://numpy.org |
| scipy 1.15.3 | SciPy | https://scipy.org |
| pandas 2.3.3 | pandas | https://pandas.pydata.org |
| anndata 0.11.4 | anndata | https://anndata.readthedocs.io |
| mygene | mygene | https://pypi.org/project/mygene/ |
| DoRothEA regulons (mouse, human) | Garcia-Alonso et al. 2019 ^18^ | https://dorothea.opentargets.io |
| CellChatDB (mouse) | Jin et al. 2021 ^19^ | https://github.com/sqjin/CellChat |
| L1000CDS2 API | L1000CDS2 ^20^ | https://maayanlab.cloud/L1000CDS2 |
| SigCom LINCS API | SigCom LINCS ^27^ | https://sigcom-lincs-api.cloud |
| TSC-GNN pipeline | This paper | https://github.com/ming13333/tsc-gnn |

### RESOURCE AVAILABILITY

#### Lead Contact
Further information and requests for resources and reagents should be directed to and will be fulfilled by the Lead Contact, [INSERT NAME] ([INSERT EMAIL]).

#### Materials Availability
This study did not generate new unique reagents.

#### Data and Code Availability
The complete data and code availability statement is provided in the main text under **Resource Availability**.

### EXPERIMENTAL MODEL AND SUBJECT DETAILS

All animal data used in this study derive from publicly available datasets generated from C57BL/6J mice. GSE174574 used adult male mice (8-10 weeks). GSE197731 used adult mice (sex not specified in the original publication, Kim et al. 2022). GSE225948 used aged mice (per-sample sex not specified in the public count matrices). All animal experiments in the original studies were conducted under protocols approved by their respective institutional animal care and use committees, as stated in the original publications. All human data are from public peripheral blood samples (GSE16561, 39 stroke, 24 control) collected under institutional ethics approval as described by the original authors.

### METHOD DETAILS

""" + methods + """

### QUANTIFICATION AND STATISTICAL ANALYSIS

Statistical analyses were performed in Python (3.13) using numpy, scipy, and pandas. Details of specific tests are provided in each Method Detail subsection: permutation tests for edge-level rewiring significance (2.3), Benjamini-Hochberg and permutation-pooled FDR for multiple testing correction (2.3), hypergeometric tests for structural enrichment with 2,000 size-matched random permutations (2.5), Mann-Whitney U with Cliff's delta for module activation and CRISPRi target down-shift (2.5, 2.7), Fisher's exact test for bottom-quartile enrichment (2.7), and empirical permutation for drug-reversal enrichment (2.6). The prediction benchmark reports mean relative improvement across 10 random seeds with 95% confidence intervals; the proportion of CIs including zero is used to assess significance (2.8). All p-values are two-sided unless stated otherwise. Sample sizes for each analysis are specified in the respective Method Detail subsections. No statistical methods were used to predetermine sample sizes; the sample sizes are those of the publicly available datasets. Randomization was implemented through fixed random seeds (2.9) for all permutation, cross-validation, and benchmark procedures.
"""

# ---- Assemble final document ----
final = (
    pre_title
    + intro
    + intro_note
    + results
    + discussion
    + conclusion
    + resource_avail
    + ai_decl
    + auth_contrib
    + funding
    + ack
    + decl
    + ethics
    + "\n"
    + refs
    + new_fl_text
    + star_methods
    + supp_text
)

with io.open(PATH, "w", encoding="utf-8") as f:
    f.write(final)

print("WRITTEN manuscript_v9_crm.md")
print(f"  total lines: {len(final.splitlines())}")
print(f"  total chars: {len(final)}")
import re
wc = len(re.findall(r"[A-Za-z0-9_\u00d7\u00d7\-\+/]+", final))
print(f"  regex word count (approximate): {wc}")
