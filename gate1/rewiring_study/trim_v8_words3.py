# -*- coding: utf-8 -*-
"""Third surgical trim pass for manuscript_v8.md.
Bring Bioinformatics-counted portion (excl. abstract+refs, incl. fig legends)
from 6118 down to <=6000 (target ~5975)."""
import sys
SRC = "manuscript_v8.md"
text = open(SRC, encoding="utf-8").read()

REPL = [
    ('''**L4 drug reversal.** Hypothesis-generation, not efficacy prediction: LINCS profiles are non-neuronal cancer cell lines; permutation was not significant (p ≈ 0.3); entirely in silico with no wet-lab confirmation (3.6). The reverse-matched classes (HDAC inhibitors, statins) are independently supported in stroke/neuroprotection literature, so the signal direction is plausible though not significant.''',
     '''**L4 drug reversal.** Hypothesis-generation, not efficacy prediction: LINCS profiles are non-neuronal cancer lines; permutation was not significant (p ≈ 0.3); entirely in silico, no wet-lab confirmation (3.6). The reverse-matched HDAC inhibitors and statins are independently supported in stroke/neuroprotection literature, so the direction is plausible though not significant.'''),

    ('''**L3 species convergence.** Human activation uses peripheral blood (not brain), is cross-sectional (not time-resolved), and lacked deconvolution; SOX10-module activation in blood is not remyelination evidence (3.5b), and PAX6 (brain negative control) was also activated.''',
     '''**L3 species convergence.** Human activation uses peripheral blood (not brain), is cross-sectional and lacked deconvolution; SOX10-module activation in blood is not remyelination evidence (3.5b), and PAX6 (brain negative control) was also activated.'''),

    ('''its own OE signature ranks **3rd of 33,782 (top 0.01 %)** as a mimicker (p = 1.4 × 10⁻⁵) with pronounced self-specificity (self 0.01 % vs best cross 4.98 %; Table S6).''',
     '''its own OE signature ranks **3rd of 33,782 (top 0.01 %)** as a mimicker (p = 1.4 × 10⁻⁵) with pronounced self-specificity (Table S6).'''),

    ('''Pairs span chemokine, complement, ECM–integrin, thrombospondin and cytokine pathways; the 18 linked to master-regulator programs are listed in Table S10. The 24 h point — previously a gap — is now powered by a second cohort (GSE197731); its 24 h / 48 h sets and pathway/cell-type convergence are in Supplementary Fig. S2 (see 3.9).''',
     '''Pairs span chemokine, complement, ECM–integrin, thrombospondin and cytokine pathways; the 18 program-linked pairs are in Table S10. The 24 h point — previously a gap — is now powered by a second cohort (GSE197731); its 24 h / 48 h sets and pathway/cell-type convergence are in Supplementary Fig. S2 (see 3.9).'''),

    ('''For cohort 3, the contralateral hemisphere is the within-animal non-ischaemic control and WT/KO are analysed separately to avoid genotype confound.''',
     '''For cohort 3, the contralateral hemisphere is the within-animal control and WT/KO analysed separately to avoid genotype confound.'''),

    ('''No public cohort covers all stages; we stitched 24 h → 48 h → 2 d → 14 d across cohorts (acute→subacute→repair).''',
     '''No public cohort covers all stages; we stitched 24 h → 48 h → 2 d → 14 d across cohorts.'''),

    ('''In independent human stroke blood (GSE16561; 39 vs 24) ^23^, all three programs were significantly activated (BH-q = 1.1 × 10⁻⁸; stronger than 99.8 % of random gene sets, empirical p = 0.002; Table S3).''',
     '''In independent human stroke blood (GSE16561; 39 vs 24) ^23^, all three programs were significantly activated (BH-q = 1.1 × 10⁻⁸; stronger than 99.8 % of random gene sets (empirical p = 0.002); Table S3).'''),

    ('''The module-level evidence (L2–L5) shows the *aggregate* TF→target program is conserved across cohorts, across species, directionally supported by independent perturbation, and activated in human stroke blood.''',
     '''The module-level evidence (L2–L5) shows the *aggregate* TF→target program is conserved across cohorts, across species, and directionally supported by independent perturbation.'''),

    ('''Cells were annotated by marker-gene argmax against a curated 11-type CNS panel (cohorts 1 and 3) or author labels (cohort 2). ''',
     '''Cells were annotated by marker-gene argmax against a curated 11-type CNS panel or author labels. '''),

    ('''**Repair initiation (24 h→2 d, 28 edges):** an oligodendrocyte surge, *Sox2→Lsamp* (ΔW = +0.86) and *Sox10→Ank3* (ΔW = +0.74), both q < 0.001. ''',
     '''**Repair initiation (24 h→2 d, 28 edges):** *Sox2→Lsamp* (ΔW = +0.86) and *Sox10→Ank3* (ΔW = +0.74), both q < 0.001. '''),

    ('''The framework reports edge-level ΔW (3.3) yet every validation level (L1–L5) operates at the *module* level — a juxtaposition that is itself a finding. ''',
     '''The framework reports edge-level ΔW (3.3) yet every validation level (L1–L5) operates at the *module* level — a finding in itself. '''),

    ('''We therefore treat TSC-GNN as a virtual-perturbation framework built around interpretability; DoRothEA is preferred over an undirected k-NN graph because only the directed graph renders rewiring as an interpretable "whose regulation is enhanced/weakened" statement.''',
     '''We therefore treat TSC-GNN as a virtual-perturbation framework built around interpretability, preferring DoRothEA's directed graph because only it renders rewiring as an interpretable "whose regulation is enhanced/weakened" statement.'''),

    ('''**Figure 1. An evidence-driven framework for recovery-oriented virtual perturbation.** TSC-GNN infers temporally rewired regulatory programs from state-conditioned transcriptional networks and interprets them through a hierarchical evidence framework spanning technical reproducibility (L1), biological recovery (L2), cross-species regulatory convergence (L3), translational hypothesis generation (L4), and context-gated directional causal support (L5), building confidence while explicitly defining scope and limitations.''',
     '''**Figure 1. An evidence-driven framework for recovery-oriented virtual perturbation.** TSC-GNN infers temporally rewired regulatory programs from state-conditioned transcriptional networks and interprets them through a hierarchical evidence framework spanning technical reproducibility (L1), biological recovery (L2), cross-species regulatory convergence (L3), translational hypothesis generation (L4), and context-gated directional causal support (L5).'''),
]

errors=[]
for i,(old,new) in enumerate(REPL):
    c=text.count(old)
    if c!=1: errors.append((i,c,old[:70]))
if errors:
    print("ABORT:")
    for i,c,h in errors: print(f"  idx={i} count={c} {h!r}")
    sys.exit(1)
for old,new in REPL: text=text.replace(old,new,1)
open(SRC,"w",encoding="utf-8").write(text)
print(f"OK: applied {len(REPL)} replacements")
