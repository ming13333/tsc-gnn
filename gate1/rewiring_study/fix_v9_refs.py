#!/usr/bin/env python3
"""Fix references and add Table 1 grid to v9 CRM manuscript."""
import io

PATH = "manuscript_v9_crm.md"
with io.open(PATH, encoding="utf-8") as f:
    text = f.read()

# Replacements
reps = [
    ("(Fig. 3A\u2013D; Table 2)", "(Fig. 3A\u2013D; Supplementary Table S11)"),
    ("(L1\u2013L5, Table 1; Fig. 7)", "(L1\u2013L5, Table 1)"),
    ("(Table 1; Fig. 7)", "(Table 1)"),
    ("Fig. 7", "Supplementary Figure S4"),
    ("Fig. 8", "Supplementary Figure S3"),
]

for old, new in reps:
    if old in text:
        text = text.replace(old, new)

# Ensure any remaining "Table 2" is only in supplementary context
# But "Table 2" in the STAR Methods Quantification section refers to a text section

# Insert Table 1 grid after 3.3
marker = "so the corrected estimate is the more reliable measure.\n### **3.4 Level 1"
assert marker in text, f"Can't find insertion point!"

table1_grid = """so the corrected estimate is the more reliable measure.

**Table 1. Five-level evidence ladder (L1\u2013L5)**

| Level | Goal | Design / Evidence Source | Evidence Type | Key Result |
|---|---|---|---|---|
| **L1** Technical reproducibility | Master-regulator ranking stability | Rewiring re-derived independently on two cohorts; Spearman \u03c1 vs integrated | Computational reproduction | \u03c1 = 0.48\u20130.55 (p < 1 \u00d7 10\u207b\u00b9\u2075); edge-level not reproduced (Jaccard \u2248 0) |
| **L2** Biological recovery | Recovery of established stroke-repair biology | Target-program enrichment + stress-artifact negative control (Fos) | Known-biology concordance | Sox10/Sox2/Sox9 drive top rewiring; 14/15 known stroke TFs recovered; OR 15\u2013110 |
| **L3** Cross-species regulatory convergence | Mouse programs conserved in human GRN and engaged in human stroke? | Orthogonal projection to human DoRothEA + activation in GSE16561 blood | Cross-species structural + transcriptional convergence | SOX10\u2192myelin OR = 27 (p = 0.0005); CEBPB OR = 16.5 (p = 0.024); GATA2 OR = 4.6 (p = 0.047); blood activation BH-q = 1.1 \u00d7 10\u207b\u2078 |
| **L4** Translational hypothesis generation | Drugs reversing the injury signature | L1000CDS2 reverse-match of robust 24 h signature | Perturbation-direction concordance | Vorinostat, trichostatin A, mevastatin, rosuvastatin; permutation p = 0.33 (n.s.) \u2192 hypothesis generation |
| **L5** Directional causal support | Program direction supported by independent perturbation? | Native-lineage KO (L5a) + LINCS OE (L5b) + K562 sc-CRISPRi (L5c) triangulation | Independent directional perturbation | L5a: Sox10 rank 46/412, Cebpb rank 149/404; L5b: GATA2 OE rank 3/33,782; L5c: context-gated null with K562 positives (MYC rank 19/332) |

\n### **3.4 Level 1"""

text = text.replace(marker, table1_grid)

with io.open(PATH, "w", encoding="utf-8") as f:
    f.write(text)

# Verify
for tag in ["Fig. 7", "Fig. 8"]:
    c = text.count(tag)
    print(f"  {tag}: {c} (should be 0)")
# "Table 2" might appear in methods text as "Table 2" reference - that's OK (it's in Quantification)
print(f"  Table 1 grid present: {'| **L1**' in text}")
print(f"  STAR Methods present: {'STAR Methods' in text}")
print("WRITTEN")
