# -*- coding: utf-8 -*-
"""B-package pass 2: aggressive trim of manuscript_v8.md -> still manuscript_v8.md.
Goal: main body (Intro->Conclusion) ~4300 words so total (incl refs) <= ~5900 (< 6000 hard ceiling).
Moved methods/results detail appended to supplementary file as ST4/ST5.
"""
import re

MAIN = 'manuscript_v8.md'
SUPP = 'manuscript_v8_supplementary.md'

text = open(MAIN, encoding='utf-8').read()
supp = open(SUPP, encoding='utf-8').read()

def replace_range(start, end_excl, new):
    i = text.index(start)
    j = text.index(end_excl, i + len(start))
    return text[:i] + new + text[j:]

# ---- Introduction (755 -> ~540) ----
new_intro = '''## **Introduction**
Ischemic stroke triggers a temporally orchestrated cascade from acute excitotoxicity and neuroinflammation through subacute repair to chronic remodelling ^1^. Single-cell transcriptomics has resolved the cell types and gene programs of each phase ^2, 3^, yet the *regulatory logic* coupling transcription factors (TFs) to targets across time, *edge-level rewiring*, remains poorly charted.

Several frameworks address related questions: **CellOracle** ^4^ perturbs TF expression on an existing GRN; **SCENIC/SCENIC+** ^5, 6^ infer regulon activity; **NicheNet** ^7^ prioritises ligand–receptor links; **GEARS** ^8^ uses a GNN to predict Perturb-seq outcomes. Extended by scGen ^9^, scPerturb ^10^ and recent benchmarks ^11^, they are evaluated by prediction accuracy, each limited for temporal rewiring: single time point, GRN separated from communication, or a single accuracy score hiding *which* edges changed.

Recent foundation models **scGPT** ^12^ and **scFoundation** ^13^ reach state-of-the-art prediction but their interpretability is limited: the regulatory graph is absent or implicit in attention weights not analysable as directed causal rewiring. Temporal methods **RegVelo** ^14^, **TemporalVAE** ^15^, **RENGE** ^16^ model dynamics but focus on velocity/trajectory, not edge-level causal-graph rewiring. The gap is *interpretable, edge-level temporal GRN rewiring* integrating TF–target coupling with communication and yielding testable outputs.

A GNN on a fixed prior-knowledge GRN yields edge-level rewiring *only if* the graph is causal and the readout interpretable; evaluated solely by accuracy, the advantage is invisible and the method reverts to a shallow predictor that cannot beat a linear baseline ^17^. **We separate accuracy-oriented from interpretability-oriented GNN use; TSC-GNN pursues the latter.**

**TSC-GNN** is a temporal, cell-state-conditioned GNN framework for interpretability. Given multi-timepoint scRNA-seq and a directed causal GRN (DoRothEA ^18^), it builds a time/state-conditioned graph, propagates a virtual perturbation, and reads out *edge-level rewiring* (ΔW) with permutation significance, master-regulator ranking, CellChat ^19^ communication remodelling and a LINCS L1000 ^20^ drug map, validated along a five-level ladder (L1–L5, Table 1; Fig. 7). Ischemic stroke is the proof-of-concept, used to show the recovered programs are coherent, reproducible, conserved and directionally supported. The central contribution: *fixed causal graphs do not necessarily improve prediction, but substantially improve the interpretability of temporal remodelling*. We triangulate directional causal support across three public perturbation modalities (3.7–3.8), with a K562 positive control establishing that support is *context-gated*.
'''

# ---- 2.1 (306 -> ~230) ----
new_21 = '''### **2.1 Data sources**
We used three mouse MCAO scRNA-seq cohorts: **GSE174574** ^21^ (3 MCAO 24 h + 3 sham, 57,528 cells, BEAM pseudotime); **GSE225948** ^3^ (2 d/14 d, brain and blood); **GSE197731** ^22^ (Kim et al., *Redox Biol* 2022; 8 samples, 24 h/48 h, WT and Prdx1-KO, ipsi-/contra-lateral — a second 24 h cohort plus the only 48 h point). Human stroke blood: **GSE16561** ^23^ (39 vs 24). Public TF-KO: **GSE269122** ^24^ (Sox10 oligodendrocyte-cKO, 4/4) and **GSE273163** ^25^ (Cebpb het-KO Kupffer, 3/3). Single-cell CRISPRi: Replogle 2022 ^26^ K562 (11,258 perturbations, 585 NTCs; Figshare 20029387). No public cohort covers all stages; we stitched 24 h → 48 h → 2 d → 14 d across cohorts (acute→subacute→repair). Count matrices were library-size normalised (×10⁴) and log1p in a fixed conda environment (numpy 2.2.6 / scipy 1.15.3 / pandas 2.3.3), retaining cell-type composition per cell; per-cohort processing was identical (Supplementary Text S4).
'''

# ---- 2.3 (293 -> ~210) ----
new_23 = '''### **2.3 TSC-GNN: state-conditioned edge rewiring**
For each directed edge *e* = (TF *u* → target *v*) and time *t*, the within-state Pearson coupling is *r_{e,t} = corr(x_u^{(t)}, x_v^{(t)})* over cells in state/time *t*; the rewiring effect for *t₁→t₂* is *ΔW_{e,t₁→t₂} = r_{e,t₂} − r_{e,t₁}* (positive = coupling enhancement). We residualize *x_u, x_v* against the top 10 PCs to remove compositional axes (both raw and PC-corrected ΔW reported). For each transition we permute time labels (n_perm = 200, seed = 2) to build a per-edge null and a two-sided p-value; for larger edge sets we recommend more permutations or the analytical approximation (2.9). We apply Benjamini–Hochberg FDR per transition and a permutation pooled-FDR (standardising |ΔW| by null SD, pooling z-scores), reporting edges at pooled q < 0.05. For each TF we compute a state-affinity vector over a n = 4,000-cell subsample; edges in the top 50 % by |A_aff| are retained as state-conditioned for testing.
'''

# ---- 2.7 (180 -> ~110) ----
new_27 = '''### **2.7 Public TF-perturbation re-analysis**
Native-lineage bulk KO: for each TF we computed mean log₂FC of its DoRothEA target program, OR and Fisher p for bottom-quartile enrichment, and rank among all TF programs. SigCom LINCS: we queried `l1000_xpr` (CRISPR-KD, 140,603) and `l1000_oe` (33,782) with each TF's human DoRothEA program (≤500 targets). Replogle K562: from the h5ad (backed mode) we parsed perturbation rows by obs.index, baseline-corrected against NTC mean (`np.nan_to_num`), and tested target down-shift (Mann–Whitney U, Fisher OR, rank among 332 programs). Full query and parsing details are in Supplementary Text S4.
'''

# ---- 2.10 (188 -> ~140) ----
new_210 = '''### **2.10 Naming and architectural rationale**
TSC-GNN operates on a **fixed, literature-curated causal graph** (DoRothEA, 2.2) and reads out ΔW through a **linear** decoder (2.3); it does **not** train message-passing with learnable embeddings. This is intentional: 3.2 shows a fixed graph plus linear readout already supplies the interpretability sought, and 3.1 shows it confers no consistent prediction advantage (4/90). A message-passing GNN would add uninterpretable parameters while, per our benchmark, gaining no accuracy — trading away the only contribution. The "graph" denotes the **structured causal substrate** on which a virtual perturbation is propagated and decomposed, not an end-to-end learned GNN, distinguishing TSC-GNN from prediction GNNs such as GEARS ^8^.
'''

# ---- 3.3 (302 -> ~240) ----
new_33 = '''### **3.3 Temporal rewiring recovers biologically coherent, established stroke programs**
Across the four transitions, **8, 28, 19 and 36 edges** were significant (pooled q < 0.05) for sham→24 h, 24 h→2 d, 2 d→14 d and sham→14 d respectively (Fig. 3A–D; Table 2). **Acute onset (sham→24 h, 8 edges):** weak but consistent damage/inflammatory coupling (e.g. *Tbx21→Cxcr3*, ΔW = −0.21). **Repair initiation (24 h→2 d, 28 edges):** an oligodendrocyte surge, *Sox2→Lsamp* (ΔW = +0.86) and *Sox10→Ank3* (ΔW = +0.74), both q < 0.001. **Active remyelination (2 d→14 d, 19 edges):** the canonical myelin edge *Sox10→Plp1* strengthens (ΔW = +0.51, q < 0.001); *Hey2→Acta2* (ΔW = +0.59) marks vessel-wall remodelling. **Inflammation resolution (sham→14 d, 36 edges):** *Sox9→Hapln1* (ΔW = +0.79) and *Sox10→Plp1* (ΔW = +0.42) couple with repair.

The recovered master regulators aligned with established post-stroke repair biology ^22, 28, 29^: **Sox10, Sox2 and Sox9** drove the strongest rewiring and the top remyelination edge *Sox10→Plp1*. As a negative control, under q < 0.1 the *only* TF reproduced across all three analyses was **Fos**, an AP-1 stress-response gene ^30^, surfaced as a stress-artifact control. Targets of significant edges were enriched for oligodendrocyte (OR 36–61), neuron (OR 110) and microglia (OR 15) markers; 14/15 known stroke-relevant TFs appeared, and 69–79 % (pooled 74 %) of significant edges preserved direction after PC correction, confirming the signal is not a compositional artefact (Supplementary Fig. S1). PC correction can flip direction (e.g. *Sox10→Ank3*: raw −0.38 → +0.73), so the corrected estimate is the more reliable measure.
'''

# ---- 3.5 (364 -> ~250) ----
new_35 = '''### **3.5 Cross-species regulatory convergence of recovered programs**
**Scope disclosure.** The orthogonal-projection test (3.5a) asks whether the mouse-recovered TF's program is *conserved in the structure of the human GRN*; the activation test (3.5b) asks whether the programs are *transcriptionally engaged in independent human stroke data*. Together they upgrade L3 from structural conservation to **cross-species regulatory convergence** — the same programs that rewire in mouse are (i) conserved in human GRN architecture and (ii) co-activated in independent patient samples — *functional*, not *biological*, validation (the bulk cohort is peripheral blood, cross-sectional).

**3.5a–b Structural and transcriptional convergence.** We took the 12-TF cross-cohort core module (recovered in ≥2 of 3 analyses; **Sox10** in all three) and orthogonally projected each TF onto its human DoRothEA target set, testing enrichment of *myelin/oligodendrocyte* ^28, 31^ and *neuroinflammation* ^32, 33^ reference sets against 2,000 size-matched random human TF permutations. Three links were significantly conserved (Table S2): **SOX10→human myelin** (overlapping *PLP1, MBP, MAG, MPZ, PMP22, GJC2, PDGFRA*), **CEBPB→neuroinflammation** (*IL1B, IL6, TNF, CCL3, CCL5, NOS2, PTGS2, STAT3*) and **GATA2→neuroinflammation** (*TLR2, TLR4, NFKB1, NFKBIA* and CCL/CXCL). AR/ERG/NR2F2/PAX5/RUNX3/SOX9 and SOX2/E2F1/GATA3 showed no tissue-specific enrichment (expected for broadly targeting TFs; Supplementary Text S1).

In independent human stroke blood (GSE16561; 39 vs 24) ^23^, all three programs were significantly activated (BH-q = 1.1 × 10⁻⁸; stronger than 99.8 % of random gene sets, empirical p = 0.002; Table S3). A brain-enriched negative control (**PAX6**, 344 targets) was *also* activated (p = 4.5 × 10⁻⁸), so the signal partly reflects generalised transcriptional reprogramming and leukocyte-composition shift. We read L3 as orthogonal cross-species convergence: the programs are among co-activated modules in human stroke and their direction (inflammatory axes up) is concordant with mouse rewiring. SOX10-module activation in blood is *not* remyelination evidence (3.5a); deconvolution was not performed and the blood, cross-sectional design limits brain-intrinsic inference (Fig. 4).
'''

# ---- 3.7 (416 -> ~300) ----
new_37 = '''### **3.7 Program-level directional causal support from public TF perturbation**
**Scope disclosure.** L5 addresses the central caveat that *the graph is never perturbed*, by re-analysing **public, independent** TF loss-of-function RNA-seq at the **program level**: whether the recovered target program is enriched among genes that go *down* when the TF is knocked out. This is **directional causal support**, explicitly **not** edge-level validation (edges do not reproduce across cohorts) and **not** causality within stroke (the perturbation data are non-stroke). Target programs come from the same mouse DoRothEA GRN (2.2), so the test is non-circular.

**3.7a Native-lineage bulk KO (L5a).** In Sox10 oligodendrocyte-cKO (GSE269122 ^24^), the recovered Sox10 program is the most down-enriched among candidates (rank 46/412; specificity gradient Sox10 < Cebpb < Gata2 < Sox2), consistent with "remove an activator → its targets fall" (Table S4). In Cebpb heterozygous Kupffer-cell KO (GSE273163 ^25^), the Cebpb program is again most down-enriched with clean specificity against the non-perturbed Sox10 program (rank 149/404; OR↓ 1.20, p = 0.022; Table S5); the heterozygous 3-vs-3 design makes this confirmatory. Cross-dataset, the Sox10 program is specifically down only where Sox10 is perturbed (rank 46 vs 278; Supplementary Text S2).

**3.7b SigCom LINCS (L5b).** Querying `l1000_xpr` (140,603 CRISPR-KD) and `l1000_oe` (33,782 OE) with each TF's human DoRothEA program, the strongest result is **GATA2 overexpression**: its own OE signature ranks **3rd of 33,782 (top 0.01 %)** as a mimicker (p = 1.4 × 10⁻⁵) with pronounced self-specificity (self 0.01 % vs best cross 4.98 %; Table S6). In the CRISPR-KO library all three TFs' own KO signatures rank in the top ~1 % of reversers (SOX10 0.90 %, CEBPB 0.46 %, GATA2 1.17 %), directionally correct but not self-specific, likely diluted by the cancer-cell-line context. SOX10 OE showed mixed directionality and no CEBPB OE signature exists.

**3.7c Replogle 2022 K562 sc-CRISPRi (L5c).** Re-analysing a genome-scale K562 CRISPRi screen ^26^ (11,258 perturbations, 585 NTCs; Figshare 20029387), the test returned a **null** in this off-context line: none of the three TFs' target programs was significantly down-shifted (Table S7). SOX10's locus is absent from K562; CEBPB and GATA2 confirm on-target knockdown (self-Z −0.43, −0.19) yet their target programs' mean Z are +0.007 and +0.004 (p = 0.84, 0.18). This informs rather than contradicts: it demarcates the **context boundary** of program-level causal support.
'''

# ---- 3.9 (319 -> ~240) ----
new_39 = '''### **3.9 Cell–cell communication remodelling across stroke transitions**
The edge-level GRN rewiring (3.3) captures intracellular TF–target coupling; cell–cell communication captures the parallel ligand–receptor layer through which CNS cell types coordinate the stroke response, recovered from all three cohorts. Of 117 curated high-confidence mouse LR pairs, 194 LR–transition records (143 significant) span four time points — 24 h, 48 h, 2 d, 14 d — across three cohorts (Fig. 8; Supplementary Fig. S2). Remodelling concentrates in inflammatory, chemokine, complement, ECM and cytokine axes, with microglia and macrophages as dominant senders and receivers (e.g. Ccl2→Ccr2, Cxcl10→Cxcr3, Tnf→Tnfrsf1a, C1qa→C1qb), mirroring the immune activation captured by the GRN layer.

Adding GSE197731 turns the previously under-powered 24 h point into a cross-cohort node (38 significant LR pairs in its WT arm) and supplies the only 48 h time point (42 significant pairs). Direct LR-pair replication between the two 24 h cohorts is null (Jaccard = 0.00): with only 2 significant pairs in GSE174574 versus 38 in GSE197731, overlap is bounded at ≈0.05 even under perfect agreement; we assess cross-cohort consistency at pathway and cell-type resolution, where Thrombospondin signalling and Pericyte→Pericyte communication converge (a power artefact, not non-reproducibility; Supplementary Fig. S2).

**Cross-time consistency.** Of the 61 GSE225948-derived significant records, **22 LR pairs were remodelled at both 2 d and 14 d** (Fig. 8) — a reproducible feature of the stroke time course. **Integration with master-regulator programs.** Linking these to the three recovered master regulators, **51 of 61 (84 %) significantly remodelled records have their ligand or receptor in the Sox10, Cebpb or Gata2 target set** (Table S10); 18 pairs are both cross-transition consistent and program-linked. Ligand–receptor remodelling thus acts as the upstream intercellular signal whose downstream intracellular targets are coordinated by the same master regulators that drive edge-level ΔW — two angles on one stroke response. The Prdx1-KO genotype layer and per-pair temporal direction reversals are detailed in Supplementary Fig. S2 and Table S10.
'''

# ---- 4.4 Limitations (506 -> ~360) ----
new_44 = '''### **4.4 Limitations**
**Time axis.** The longitudinal axis is stitched across three cohorts (2.1), non-uniformly sampled (the 3–7 d window absent; 48 h unique to GSE197731) with a batch×time confound; discrete ΔW between stitched segments is not a continuous rate, and cross-cohort edge comparison is limited by differing gene spaces (6,897 / 8,736 / 7,041 genes).

**CellChat temporal resolution.** The communication layer inherits the stitched axis but was sparsely covered at 24 h in the original two-cohort design (GSE174574 yielded only 3 LR records, 2 significant), so no 24 h claim was made and all 22 cross-time-consistent pairs came from 2 d ↔ 14 d. **This gap is closed by GSE197731**, powering both 24 h (38 significant WT pairs) and 48 h (42 pairs); the 24 h window is now supported by two cohorts. Direct LR-pair replication between the two 24 h cohorts is null (Jaccard = 0.00, a power artefact bounded at ≈0.05), so we assess consistency at pathway/cell-type level (Thrombospondin, Pericyte→Pericyte converge; 3.9, Supplementary Fig. S2). The early 24 h inflammatory wave is still richer in GSE197731 than GSE174574, so the two 24 h cohorts are complementary, and 48 h is unique to GSE197731.

**L4 drug reversal.** Hypothesis-generation, not efficacy prediction: LINCS profiles are non-neuronal cancer cell lines; permutation was not significant (p ≈ 0.3); entirely in silico with no wet-lab confirmation (3.6). The reverse-matched classes (HDAC inhibitors, statins) are independently supported in stroke/neuroprotection literature, so the signal direction is plausible though not significant.

**L5 causal support.** A *re-analysis of public, non-stroke perturbation data at the program level*; it supports directionality but is not causal validation within stroke, not edge-level, and not a test of the framework's specific edges (3.7). SigCom LINCS gives orthogonal support for GATA2 (OE rank 3/33,782, self-specific) and correct reverser direction for all three CRISPR KOs, but lacks TF-level self-specificity in the KO library and showed mixed SOX10 OE directionality; the K562 null is reported as a context boundary, not a refutation, with a positive-control ceiling (even GATA1 shows on-target knockdown without coherent regulon response).

**L3 species convergence.** Human activation uses peripheral blood (not brain), is cross-sectional (not time-resolved), and lacked deconvolution; SOX10-module activation in blood is not remyelination evidence (3.5b), and PAX6 (brain negative control) was also activated.

**Model capacity and reproducibility.** All analyses use a fixed DoRothEA graph with a linear readout; a learnable graph or non-linear deep readout could change the conclusions, and we constrain to this regime to isolate graph-structure contribution. Reproducibility uses a `mygene` Ensembl-to-symbol mapping (Internet on first run; a pre-computed cache is provided as Table S4 so the pipeline runs fully offline); the `bbb_gnn` conda environment pins dependencies and the manifest includes cache SHA-256. The pipeline is released as a GitHub repo with a Binder-ready notebook.

**External validity.** Demonstrated in a single disease (ischaemic stroke); generality to other temporal-rewiring domains remains to be tested.
'''

# ---- apply ----
text = replace_range('## **Introduction**', '## **Methods**', new_intro)
text = replace_range('### **2.1 Data sources**', '### **2.2 Gene-regulatory network construction**', new_21)
text = replace_range('### **2.3 TSC-GNN: state-conditioned edge rewiring**', '### **2.4 Cell–cell communication remodelling**', new_23)
text = replace_range('### **2.7 Public TF-perturbation re-analysis**', '### **2.8 Prediction benchmark**', new_27)
text = replace_range('### **2.10 Naming and architectural rationale**', '## **Results**', new_210)
text = replace_range('### **3.3 Temporal rewiring recovers biologically coherent, established stroke programs**', '### **3.4 Level 1, Cross-cohort master-regulator reproducibility**', new_33)
text = replace_range('### **3.5 Cross-species regulatory convergence of recovered programs**', '### **3.6 Drug-perturbation relevance via LINCS**', new_35)
text = replace_range('### **3.7 Program-level directional causal support from public TF perturbation**', '### **3.8 Cross-modality synthesis of gene-level perturbation support**', new_37)
text = replace_range('### **3.9 Cell–cell communication remodelling across stroke transitions**', '## **Discussion**', new_39)
text = replace_range('### **4.4 Limitations**', '### **4.5 Future directions**', new_44)

# ---- append moved detail to supplementary ----
ST4 = '''**Supplementary Text S4. Extended methods detail (related to 2.1, 2.3, 2.7).**
**Pre-processing.** Count matrices were loaded and processed with library-size normalization (×(10⁴)) followed by log1p, in a fixed conda environment (`bbb_gnn`; numpy 2.2.6 / scipy 1.15.3 / pandas 2.3.3). Cell-type composition was retained per cell for composition correction; each cohort was processed under an identical protocol.
**Permutation test and multiple testing (2.3).** For each transition we permute the time labels (n_perm = 200, seed = 2) and recompute ΔW to build a null per edge; the per-edge two-sided p-value is *p_e = (1 + #{perm: |ΔWⁿᵘˡˡ_e| ≥ |ΔWᵒᵇˢ_e|})/(n_perm+1)*. We choose n_perm = 200 as a balance between computational cost (≈25 min per transition on a single CPU) and the minimum achievable p-value (0.005), adequate for typical edge counts (≤36 significant edges per transition). For datasets with substantially more tested edges, we recommend increasing n_perm or switching to the analytical approximation (2.9). The permutation pooled-FDR standardizes each edge's |ΔW| by its null standard deviation, pools null z-scores across edges and permutations, and computes q-values without depending on p-resolution.
**SigCom LINCS query (2.7).** The `database` parameter was passed as the string library name; for each TF we submitted its human DoRothEA target program (up to 500 targets). **Replogle parsing (2.7).** var IDs (Ensembl) were mapped to gene symbols via `mygene` (querymany, species = human); for each TF we (i) extracted its own perturbation row(s); (ii) computed NTC baseline-mean with `np.nan_to_num` to neutralise gemgroup-Z infs; (iii) computed effect = perturbation mean − NTC mean; (iv) tested target-gene down-shift with Mann–Whitney U (one-sided, alternative = "less"), Fisher OR on bottom-quartile, and rank among all 332 candidate programs.

'''

if 'Supplementary Text S4' not in supp:
    supp = supp.rstrip() + '\n\n' + ST4
    open(SUPP, 'w', encoding='utf-8').write(supp)

open(MAIN, 'w', encoding='utf-8').write(text)

# ---- verify ----
assert 'We separate accuracy-oriented from interpretability-oriented' in text
assert 'pooled q < 0.05' in text
print('pass2 applied; main=%d bytes' % len(text))
