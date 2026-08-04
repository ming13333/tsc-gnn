# -*- coding: utf-8 -*-
"""Fourth trim pass for manuscript_v8.md. Target <=6000 (incl fig legends)."""
import sys
SRC = "manuscript_v8.md"
text = open(SRC, encoding="utf-8").read()

REPL = [
    ('''**Tables (in-text)**
**Table 1.** Five-level evidence ladder (L1–L5): design, evidence type, and strength. *[in-text, 3.3; visual summary: Fig. 7]*
**Table 2.** Summary of significant rewiring edges per transition. *[in-text, 3.3]*
Tables 1 and 2 are presented in the main text. Supplementary Tables S1–S10 (S1–S8: detailed evidence-ladder statistics; S9: cross-modality perturbation support map, formerly Table 10; S10: core remodelled ligand–receptor pairs, formerly Table 11) and Supplementary Figures S1–S2 are provided in the Supplementary Materials.''',
     '''**Tables (in-text)**
**Table 1.** Five-level evidence ladder (L1–L5): design, evidence type, and strength. *[in-text, 3.3; visual summary: Fig. 7]* **Table 2.** Summary of significant rewiring edges per transition. *[in-text, 3.3]* Tables 1–2 are in the main text; Supplementary Tables S1–S10 and Figures S1–S2 are in the Supplementary Materials.'''),

    ('''We residualize *x_u, x_v* against the top 10 PCs to remove compositional axes (both raw and PC-corrected ΔW reported).''',
     '''We residualize *x_u, x_v* against the top 10 PCs (raw and PC-corrected ΔW reported).'''),

    ('''Under a fixed causal graph and a linear decoder, graph topology adds **little predictive power** beyond linear models: the scoping benchmark (3.1) — 90 configurations in which the graph beat the linear baseline in only four cases (one seed's combinatorial split) and never underperformed, confidence intervals otherwise spanning zero and reinforced by the external GEARS Perturb-seq set — pins this to the *fixed-graph / linear-readout* regime, not an engineering failure.''',
     '''Under a fixed causal graph and a linear decoder, graph topology adds **little predictive power** beyond linear models: the scoping benchmark (3.1) — 90 configurations in which the graph beat the linear baseline in only four cases (one seed's combinatorial split) and never underperformed, confidence intervals otherwise spanning zero — pins this to the *fixed-graph / linear-readout* regime, not an engineering failure.'''),

    ('''**Structural enrichment.** For each mouse-recovered TF we projected its DoRothEA target set onto the human orthologs (via HGNC). Enrichment of literature-curated myelin/oligodendrocyte and neuroinflammation reference sets was tested by the hypergeometric test with 2,000 size-matched random human TF permutations.''',
     '''**Structural enrichment.** For each mouse-recovered TF we projected its DoRothEA target set onto the human orthologs (via HGNC). Enrichment of myelin/oligodendrocyte and neuroinflammation reference sets was tested by the hypergeometric test with 2,000 size-matched random permutations.'''),

    ('''Native-lineage bulk KO: for each TF we computed mean log₂FC of its DoRothEA target program, OR and Fisher p for bottom-quartile enrichment, and rank among all TF programs.''',
     '''Native-lineage bulk KO: for each TF we computed mean log₂FC, OR and Fisher p for bottom-quartile enrichment, and rank among all TF programs.'''),

    ('''A permutation background (20 random size-matched signatures, unique-drug counting) returned a mean of **2.75 ± 1.37** hits (max 5); the observed 4 did **not** exceed chance (**empirical p ≈ 0.3**). ''',
     '''A permutation background (20 random signatures) returned a mean of **2.75 ± 1.37** hits (max 5); the observed 4 did **not** exceed chance (**empirical p ≈ 0.3**). '''),
]

errors=[]
for i,(old,new) in enumerate(REPL):
    c=text.count(old)
    if c!=1: errors.append((i,c,old[:70]))
if errors:
    print("ABORT:"); 
    for i,c,h in errors: print(f"  idx={i} count={c} {h!r}")
    sys.exit(1)
for old,new in REPL: text=text.replace(old,new,1)
open(SRC,"w",encoding="utf-8").write(text)
print(f"OK: applied {len(REPL)} replacements")
