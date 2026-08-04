#!/usr/bin/env python3
"""Convert v10 to v11 in complete iScience format.
Changes:
  1. References: ^N^ -> [N] format
  2. Data & Code Availability: 3 bullet points
  3. Add Highlights before Abstract
  4. Limitations of the study as a separate section after Discussion
  5. Remove duplicate Resource Availability from STAR Methods
"""
import io, re

PATH_IN  = "manuscript_v10_iscience.md"
PATH_OUT = "manuscript_v11_iscience.md"

with io.open(PATH_IN, encoding="utf-8") as f:
    text = f.read()

print(f"IN:  {len(text)} chars, {len(text.split())} ws words")
# ============================================================
# 1. REFERENCE FORMAT: ^N^ -> [N], ^N,M^ -> [N,M], ^N–M^ -> [N–M]
# ============================================================
ref_pat = re.compile(r'\^(\d+(?:\s*[,–-]\s*\d+)*)\^')

def ref_replace(m):
    nums = m.group(1)
    return '[' + re.sub(r'\s+', '', nums) + ']'

text = ref_pat.sub(ref_replace, text)

# Also check for any remaining ^ patterns (should be none)
stray = re.findall(r'\^[0-9]', text)
if stray:
    print(f"  WARNING: stray ref patterns: {stray[:5]}")

# ============================================================
# 2. DATA & CODE AVAILABILITY: 3 bullet points
# ============================================================
# Find the section in both main text Resource Availability AND STAR Methods

# iScience format requires bullet points in main text's Data and Code Availability
old_dc = """### **Data and Code Availability**
**Data.** All primary omics data are publicly available and were re-analysed without generating new sequencing. [dataset] GSE174574, mouse stroke scRNA-seq (24 h MCAO + sham), GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE174574; [dataset] GSE197731, mouse stroke scRNA-seq (24 h/48 h, WT/KO), GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE197731; [dataset] GSE225948, mouse stroke scRNA-seq (2 d/14 d), GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225948; [dataset] GSE16561, human stroke peripheral-blood bulk RNA-seq, GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE16561; [dataset] GSE269122, Sox10 oligodendrocyte conditional knockout, GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE269122; [dataset] GSE273163, Cebpb heterozygous knockout, GEO, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE273163; [dataset] Replogle et al. 2022, K562 genome-scale CRISPRi, Figshare, https://figshare.com/articles/dataset/20029387.

**Code.** The full TSC-GNN pipeline is implemented in Python 3 and released under an MIT licence. Source code and analysis scripts are publicly available at https://github.com/ming13333/tsc-gnn and archived on Zenodo (DOI: 10.5281/zenodo.21289784). The repository includes a conda environment file, a per-run SHA-256 manifest, and a worked example.

Any additional information required to reanalyse the data is available from the Lead Contact upon request."""

new_dc = """### Data and Code Availability
- \u2022 Single-cell RNA-seq data have been deposited at GEO: GSE174574, GSE197731, GSE225948. Human bulk RNA-seq data are available at GEO: GSE16561. Public TF knockout data: GSE269122 (Sox10 cKO), GSE273163 (Cebpb Hete KO). K562 CRISPRi data are available at Figshare: 20029387. Accession numbers are listed in the Key Resources Table.
- \u2022 All original code has been deposited at Zenodo (DOI: 10.5281/zenodo.21289784) and is publicly available at https://github.com/ming13333/tsc-gnn as of the date of publication.
- \u2022 Any additional information required to reanalyze the data reported in this paper is available from the lead contact upon request."""

assert old_dc in text, "Cannot find old Data & Code Availability section!"
text = text.replace(old_dc, new_dc)

# Also update the STAR Methods duplicate (brief version)
old_dc_star = """### Data and Code Availability
The complete data and code availability statement is provided in the main text under **Resource Availability**."""
new_dc_star = """### Data and Code Availability
The data and code availability statement is provided in the main text under Resource Availability; a summary is provided above."""
if old_dc_star in text:
    text = text.replace(old_dc_star, new_dc_star)

# ============================================================
# 3. ADD HIGHLIGHTS (before Abstract)
# ============================================================
abstract_marker = "## **Abstract**"
assert abstract_marker in text, "Cannot find Abstract!"

highlights = """**Highlights**
- \u2022 TSC-GNN recovers temporal edge-level regulatory rewiring (\u0394W) from scRNA-seq data using a fixed directed causal graph with permutation significance across four stroke transitions.
- \u2022 A five-level evidence ladder (L1\u2013L5) establishes cross-cohort reproducibility, biological coherence, cross-species convergence, translational hypotheses, and context-gated directional causal support without wet-lab validation.
- \u2022 The prediction\u2013interpretability trade-off is empirically bounded: a fixed graph with a linear readout confers no stable predictive advantage (4 of 90 configurations) yet enables edge-level mechanistic decomposition inaccessible to linear or foundation-model baselines.

## **Abstract**"""

text = text.replace(abstract_marker, highlights)

# =============================================================
# 4. LIMITATIONS OF THE STUDY: split from Discussion 4.4
# =============================================================
# Current: ## **Discussion** → 4.1 → 4.2 → 4.3 → 4.4 Limitations → 4.5 Future directions → ## **Conclusion**
# Target:  ## **Discussion** → 4.1 → 4.2 → 4.3 → 4.5 (Future directions merged) ... then separate ## Limitations of the study

# Find the Discussion through Conclusion block
disc_start = "## **Discussion**"
disc_idx = text.index(disc_start)
after_disc = text[disc_idx + len(disc_start):]

# Find Conclusion
concl_marker = "\n## **Conclusion**"
concl_idx = after_disc.index(concl_marker)
disc_section = after_disc[:concl_idx]
after_concl = after_disc[concl_idx + len(concl_marker):]

# Find 4.4 Limitations subsection
lim_marker = "### **4.4 Limitations**"
assert lim_marker in disc_section, "Cannot find 4.4 Limitations!"
lim_idx = disc_section.index(lim_marker)

# Find 4.5 Future directions
fut_marker = "### **4.5 Future directions**"
fut_idx = disc_section.index(fut_marker) if fut_marker in disc_section else len(disc_section)

# Extract Discussion text (4.1 + 4.2 + 4.3 + Future directions)
disc_content = disc_section[:lim_idx]
future_content = disc_section[fut_idx:] if fut_marker in disc_section else ""

# Extract Limitations text (4.4 content, excluding the heading)
lim_content = disc_section[lim_idx + len(lim_marker):fut_idx].strip()

# Build new Discussion: 4.1 + 4.2 + 4.3 + Future
new_disc = disc_content + future_content

# Build new Limitations section
new_lim = """## **Discussion**
""" + new_disc.strip() + """

## **Limitations of the study**
""" + lim_content.strip()

# Replace old Discussion+Conclusion with new Discussion+Limitations
# The old block from ## **Discussion** to just before ## **Resource Availability**
old_block = disc_start + after_disc[:concl_idx + len(concl_marker)]
new_block = new_lim + """

## **Conclusion**

TSC-GNN demonstrates that a fixed causal graph read out by a linear decoder does not beat linear models at prediction \u2014 that boundary is the starting point. What the graph provides is interpretability: edge-level rewiring (\u0394W) with permutation significance, module-level master-regulator ranking, cell\u2013cell communication remodelling, and drug-repurposing hypotheses \u2014 a complete path from virtual perturbation to program-level, context-gated causal support. The five-level evidence ladder (L1\u2013L5, Table 1) establishes cross-cohort reproducibility, biological coherence, cross-species convergence, translational convergence, and context-gated directional causal support, candidly exposing each level\u2019s boundaries. The honest negative prediction result and the context-dependent causal-support gradient are a more durable contribution than another incrementally more accurate predictor.
"""

assert old_block in text, "Cannot find old Discussion+Conclusion block!"
text = text.replace(old_block, new_block)

# =============================================================
# 5. REMOVE DUPLICATE RESOURCE AVAILABILITY FROM STAR METHODS
# =============================================================
# The STAR Methods currently has:
#   ### RESOURCE AVAILABILITY (with Lead Contact / Materials / Data subheadings)
# Replace with a brief pointer
old_star_ra = """### RESOURCE AVAILABILITY

#### Lead Contact
Further information and requests for resources and reagents should be directed to and will be fulfilled by the Lead Contact, [INSERT NAME] ([INSERT EMAIL]).

#### Materials Availability
This study did not generate new unique reagents.

#### Data and Code Availability
The data and code availability statement is provided in the main text under Resource Availability; a summary is provided above.

"""
new_star_ra = ""
if old_star_ra in text:
    text = text.replace(old_star_ra, new_star_ra)

# =============================================================
# VERIFY + SAVE
# =============================================================
print(f"  Highlights added: {'Highlights' in text}")
print(f"  Ref format [N]: {'[18]' in text}")
print(f"  Bullet D&C: {'\u2022 Single-cell' in text}")
print(f"  Limitations section: {'Limitations of the study' in text}")
print(f"  STAR RA removed: {'RESOURCE AVAILABILITY' in text.split('STAR Methods')[1] if 'STAR Methods' in text else False}")

with io.open(PATH_OUT, "w", encoding="utf-8") as f:
    f.write(text)

import re as re2
wc = len(text.split())
figs = len(re2.findall(r'!\[Figure [0-9]\]', text))
print(f"\nOUT: {len(text)} chars, {wc} ws words, {figs} figures")
print(f"  written to {PATH_OUT}")
