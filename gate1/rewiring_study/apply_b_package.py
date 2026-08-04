# -*- coding: utf-8 -*-
"""B-package: condense manuscript_v7.md -> manuscript_v8.md (+ separate supplementary file).
Surgical slice-and-replace so all untouched sections (numbers) are preserved verbatim.
"""
import re

SRC = 'manuscript_v7.md'
MAIN_OUT = 'manuscript_v8.md'
SUPP_OUT = 'manuscript_v8_supplementary.md'

text = open(SRC, encoding='utf-8').read()

def replace_range(start, end_excl, new):
    i = text.index(start)
    j = text.index(end_excl, i + len(start))
    return text[:i] + new + text[j:]

# ---------- 2.4 Cell-cell communication (condense 422 -> ~200) ----------
new_24 = '''### **2.4 Cell–cell communication remodelling**
Cell–cell communication is inferred from the same cohorts as GRN rewiring (2.3) so the ligand–receptor (LR) layer relates directly to edge-level ΔW. Cells were annotated by marker-gene argmax against a curated 11-type CNS panel (cohorts 1 and 3) or author labels (cohort 2). For cohort 3, the contralateral hemisphere is the within-animal non-ischaemic control and WT/KO are analysed separately to avoid genotype confound. We used a curated high-confidence mouse LR set (n = 117, a CellChatDB ^19^ subset prioritising secretory/surface and CNS–stroke pathways). For each condition and sender→receiver pair we computed a CellChat-style communication probability as the product of mean ligand and mean receptor expression, gated by the expressing-cell fraction (MIN_FRAC = 0.10). Because the environment lacks R, CellChat's scoring was re-implemented in numpy and checked against its published definition ^19^. Rewiring was contrasted ischaemic vs control per cohort and time point (24 h, 48 h, 2 d, 14 d), reporting log₂(score_ischaemic/score_control). Cohort- and genotype-level detail and cross-cohort 24 h consistency are in 3.9 and Supplementary Fig. S2.
'''

# ---------- 3.3 (condense 515 -> ~330) ----------
new_33 = '''### **3.3 Temporal rewiring recovers biologically coherent, established stroke programs**
Applying state-conditioned rewiring across the four transitions recovered a coherent, literature-aligned recovery program. At pooled q < 0.05, **8, 28, 19 and 36 edges** were significant for sham→24 h, 24 h→2 d, 2 d→14 d and sham→14 d respectively (Fig. 3A–D; Table 2). The recovered program is evaluated along the five-level evidence ladder (L1–L5, Table 1; Fig. 7), which escalates from technical reproducibility to independent public-perturbation causal support.

**Acute onset (sham→24 h, 8 edges):** weak but directionally consistent damage/inflammatory coupling (e.g. *Tbx21→Cxcr3*, ΔW = −0.21). **Repair initiation (24 h→2 d, 28 edges):** an oligodendrocyte-commitment surge, *Sox2→Lsamp* (ΔW = +0.86) and *Sox10→Ank3* (ΔW = +0.74), both q < 0.001. **Active remyelination (2 d→14 d, 19 edges):** the canonical myelin edge *Sox10→Plp1* strengthens markedly (ΔW = +0.51, q < 0.001); *Hey2→Acta2* (ΔW = +0.59) marks vessel-wall remodelling. **Inflammation resolution (sham→14 d, 36 edges):** *Sox9→Hapln1* (ΔW = +0.79) and *Sox10→Plp1* (ΔW = +0.42) couple with repair.

The recovered master regulators aligned with established post-stroke repair biology ^22, 28, 29^: **Sox10, Sox2 and Sox9** drove the strongest rewiring and the top remyelination edge *Sox10→Plp1*. As a negative control, under q < 0.1 the *only* TF reproduced across all three analyses was **Fos**, an immediate-early/AP-1 stress-response gene ^30^, surfaced as a stress-artifact control. Targets of significant edges were enriched for oligodendrocyte (OR 36–61), neuron (OR 110) and microglia (OR 15) markers; 14/15 known stroke-relevant TFs appeared, and 69–79 % (pooled 74 %) of significant edges preserved direction after PC composition correction, confirming the signal is not a compositional artefact (Supplementary Fig. S1). PC correction can flip direction (e.g. *Sox10→Ank3*: raw −0.38 → +0.73), so the corrected estimate is the more reliable measure.
'''

# ---------- 3.5a + 3.5b (condense 436 -> ~200) ----------
new_35ab = '''**3.5a–b Structural and transcriptional convergence.** We took the 12-TF cross-cohort core module (recovered in ≥2 of 3 analyses; **Sox10** in all three) and orthogonally projected each TF onto its human DoRothEA target set, testing enrichment of *myelin/oligodendrocyte* ^28, 31^ and *neuroinflammation* ^32, 33^ reference sets by hypergeometric test against 2,000 size-matched (0.5–2× target-count) random human TF permutations. Three links were significantly conserved (Table S2): **SOX10→human myelin** (overlapping *PLP1, MBP, MAG, MPZ, PMP22, GJC2, PDGFRA*), **CEBPB→neuroinflammation** (*IL1B, IL6, TNF, CCL3, CCL5, NOS2, PTGS2, STAT3*) and **GATA2→neuroinflammation** (*TLR2, TLR4, NFKB1, NFKBIA* and CCL/CXCL chemokines). AR/ERG/NR2F2/PAX5/RUNX3/SOX9 and SOX2/E2F1/GATA3 showed no tissue-specific enrichment (expected for broadly targeting TFs; Supplementary Text S1).

In independent human stroke blood (GSE16561; 39 stroke vs 24 controls, RMA-normalized) ^23^, all three programs were significantly activated (BH-q = 1.1 × 10⁻⁸; stronger than 99.8 % of size-matched random gene sets, empirical p = 0.002; Table S3). A brain-enriched negative control (**PAX6**, 344 targets) was *also* activated (p = 4.5 × 10⁻⁸), so the signal partly reflects generalised transcriptional reprogramming and the post-stroke leukocyte-composition shift. We therefore read L3 as **orthogonal cross-species regulatory convergence**: the programs are among co-activated modules in human stroke and their direction (inflammatory axes up-regulated) is concordant with the mouse rewiring (3.3). SOX10-module activation in blood is *not* direct evidence of oligodendrocyte remyelination (3.5a); cell-composition deconvolution was not performed and the blood, cross-sectional design limits brain-intrinsic temporal inference (Fig. 4).
'''

# ---------- 3.6 (condense 366 -> ~210) ----------
new_36 = '''### **3.6 Drug-perturbation relevance via LINCS**
As a translational demonstration we converted the 24 h stroke injury program into a disease signature dominated by the acute inflammatory/injury axis (SPP1, CCL4, LGALS3, CD14, C5AR1, TNF, …); the myelin-regeneration axis is recovered independently by the rewiring analysis (3.3–3.5). The signature was derived from the DoRothEA gene space (a regulatory-program-filtered differential expression, not the full transcriptome).

We built a single-cohort **main** signature (up100/dn100) and a **robust** consensus intersected across both cohorts (up28/dn17); the robust signature is primary, the main a single-cohort noise control echoing the L1 reproducibility theme. The robust signature returned **four literature-supported agents** via L1000CDS2 reverse-match ^20^: **vorinostat** and **trichostatin A** (HDAC inhibitors) and **mevastatin** and **rosuvastatin** (statins), whose anti-inflammatory and pro-myelin/neuroprotective relevance aligns with the 24 h signature and the independently recovered remyelination program (Sox10→Plp1), a cross-level convergence (Fig. 5).

A permutation background (20 random size-matched signatures, unique-drug counting) returned a mean of **2.75 ± 1.37** hits (max 5); the observed 4 did **not** exceed chance (**empirical p ≈ 0.3**). A preliminary duplicate-counting scheme had spuriously suggested p = 0.048; we corrected this and do **not** claim significant enrichment. Vorinostat's cross-cell-line consistency (n_hits = 6) proved an L1000 background effect (present in 53 % of random runs, max n_hits = 16).
'''

# ---------- 3.7a + 3.7b + 3.7c (condense 593 -> ~300) ----------
new_37abc = '''**3.7a Native-lineage bulk KO (L5a).** In Sox10 oligodendrocyte-cKO (GSE269122 ^24^), the recovered Sox10 target program is the most down-enriched among candidates (rank 46/412; specificity gradient Sox10 < Cebpb < Gata2 < Sox2), consistent with "remove an activator → its targets fall" (Table S4). In Cebpb heterozygous Kupffer-cell KO (GSE273163 ^25^), the Cebpb program is again most down-enriched with clean specificity against the non-perturbed Sox10 program (rank 149/404; OR↓ 1.20, p = 0.022; Table S5); the heterozygous 3-vs-3 design makes this confirmatory. Cross-dataset, the Sox10 program is specifically down only where Sox10 is perturbed (rank 46 vs 278; Supplementary Text S2).

**3.7b SigCom LINCS (L5b).** Querying `l1000_xpr` (140,603 CRISPR-KD) and `l1000_oe` (33,782 OE) signatures ^27^ with each TF's human DoRothEA program (≤500 targets), the strongest result is **GATA2 overexpression**: its own OE signature ranks **3rd of 33,782 (top 0.01 %)** as a mimicker (p = 1.4 × 10⁻⁵) with pronounced self-specificity (self 0.01 % vs best cross 4.98 %; Table S6). In the CRISPR-KO library all three TFs' own KO signatures rank in the top ~1 % of reversers (SOX10 0.90 %, CEBPB 0.46 %, GATA2 1.17 %), directionally correct but not self-specific, likely diluted by the cancer-cell-line context. SOX10 OE showed mixed directionality and no CEBPB OE signature exists.

**3.7c Replogle 2022 K562 sc-CRISPRi (L5c).** Re-analysing a genome-scale K562 CRISPRi screen ^26^ (11,258 perturbations, 585 NTCs; Figshare 20029387), the test returned a **null** in this off-context line: none of the three TFs' target programs was significantly down-shifted (Table S7). SOX10's locus is absent from K562; CEBPB and GATA2 confirm on-target knockdown (self-Z −0.43, −0.19) yet their target programs' mean Z are +0.007 and +0.004 (p = 0.84, 0.18). This informs rather than contradicts: it demarcates the **context boundary** of program-level causal support.
'''

# ---------- 3.8 (condense 769 -> ~260; Table 10 -> Supp) ----------
new_38 = '''### **3.8 Cross-modality synthesis of gene-level perturbation support**
Levels 5b and 5c interrogate the recovered TF→target programs with two independent public gene-perturbation modalities differing in resolution and *what they measure*, yielding an insight neither delivers alone: **directional causal support is context-gated, and the two modalities dissociate "signature mimicry" from "regulon response."**

The signature-matching modality (SigCom LINCS) tests transcriptome-*scale* similarity: does perturbing the TF produce a signature that globally mimics/opposes its target module? The regulon-response modality (Replogle K562 sc-CRISPR) tests membership-*resolved* response: do the exact annotated targets move under endogenous knockdown? Ordered by biological context appropriateness (native lineage → correct-direction generic → off-context cancer line), support decays monotonically (Table S9): native-lineage KO positive, correct-direction OE self-specific (GATA2), off-context CRISPRi null.

Three findings follow. **(1) Convergent context-gating:** two orthogonal resources (LINCS, Replogle) independently fail to give TF-specific, brain-relevant support, whereas native-lineage KO does, excluding the trivial explanation that target programs are recoverable from *any* perturbation. **(2) Mimicry ≠ regulon response:** GATA2's OE signature is the 3rd-strongest mimicker yet its exact targets do not move under K562 CRISPRi (rank 139/332, p = 0.18); only the membership-resolved test adjudicates, and it is null off-context. **(3) Calibrated power:** K562-internal positives (MYC rank 19/332, BCL11A 29/332) prove the null is not a pipeline artefact, while even in-context GATA1 shows no coherent DoRothEA-regulon down-shift, bounding how strongly any module-level test can be read. The gradient matches what an interpretable-structure framework predicts: the graph encodes *context-specific regulatory hypotheses*, not a transferable predictor (Fig. 6).
'''

# ---------- 3.9 (condense 1109 -> ~280; Table 11 -> Supp) ----------
new_39 = '''### **3.9 Cell–cell communication remodelling across stroke transitions**
The edge-level GRN rewiring (3.3) captures intracellular TF–target coupling; cell–cell communication captures the parallel ligand–receptor layer through which CNS cell types coordinate the stroke response, recovered from all three cohorts. Of 117 curated high-confidence mouse LR pairs, 194 LR–transition records (143 significant) span four time points — 24 h, 48 h, 2 d, 14 d — across three cohorts (Fig. 8; Supplementary Fig. S2). Remodelling concentrates in inflammatory, chemokine, complement, ECM and cytokine axes, with microglia and macrophages as dominant senders and receivers (e.g. Ccl2→Ccr2, Cxcl10→Cxcr3, Tnf→Tnfrsf1a, C1qa→C1qb), mirroring the immune activation captured by the GRN layer.

Adding GSE197731 turns the previously under-powered 24 h point into a cross-cohort node (38 significant LR pairs in its WT arm) and supplies the only 48 h time point (42 significant pairs). Direct LR-pair replication between the two 24 h cohorts is null (Jaccard = 0.00): with only 2 significant pairs in GSE174574 versus 38 in GSE197731, overlap is bounded at ≈0.05 even under perfect agreement; we therefore assess cross-cohort consistency at pathway and cell-type resolution, where Thrombospondin signalling and Pericyte→Pericyte communication converge (a power artefact, not non-reproducibility; Supplementary Fig. S2).

**Cross-time consistency.** Of the 61 GSE225948-derived significant records, **22 LR pairs were remodelled at both 2 d and 14 d** (Fig. 8) — a reproducible feature of the stroke time course. **Integration with master-regulator programs.** Linking these to the three recovered master regulators, **51 of 61 (84 %) significantly remodelled records have their ligand or receptor in the Sox10, Cebpb or Gata2 target set** (Table S10); 18 pairs are both cross-transition consistent and program-linked. Ligand–receptor remodelling thus acts as the upstream intercellular signal whose downstream intracellular targets are coordinated by the same master regulators that drive edge-level ΔW — two angles on one stroke response. The Prdx1-KO genotype layer and per-pair temporal direction reversals are detailed in Supplementary Fig. S2 and Table S10.
'''

# ---------- 4.3 (condense 331 -> ~230) ----------
new_43 = '''### **4.3 Edge instability as a biological finding, not a limitation**
The framework reports edge-level ΔW (3.3) yet every validation level (L1–L5) operates at the *module* level — a juxtaposition that is itself a finding. Individual edges (e.g. *Sox10→Ank3*, ΔW = +0.74) are precise enough to direct attention and rank master regulators but do **not** reproduce across cohorts (Jaccard ≈ 0; direction agreement ≈ 0.52, at chance; 3.4). The module-level evidence (L2–L5) shows the *aggregate* TF→target program is conserved across cohorts, across species, directionally supported by independent perturbation, and activated in human stroke blood. The asymmetry — **edges are dataset-specific; programs are robust** — mirrors a recognised network-biology principle ^36, 37^, and we report the Jaccard ≈ 0 as the empirical basis and a caution that single-edge GRN claims are dataset-specific hypotheses, not universal discoveries. TSC-GNN thus belongs to the module-level hypothesis-generation paradigm (SCENIC, NicheNet) rather than earlier edge-level causality claims that failed adoption ^18, 36, 38^.

***Why programs survive.*** Three properties explain program stability despite edge instability ^39-43^: **network degeneracy** (multiple edge configurations converge on one outcome), **functional redundancy** among co-regulators (Sox10, Sox2, Sox9 and Olig2 share myelin targets), and **attractor dynamics** (the GRN relaxes to stable states reconstituted through different wiring). The program is buffered by architecture rather than pinned to individual edges — an implication a single-accuracy-number predictor cannot surface.
'''

# ---------- 4.4 Limitations (condense 914 -> ~460) ----------
new_44 = '''### **4.4 Limitations**
**Time axis.** The longitudinal axis is stitched across three cohorts (2.1), non-uniformly sampled (the 3–7 d window absent; 48 h unique to GSE197731) with a batch×time confound; discrete ΔW between stitched segments is not a continuous rate, and cross-cohort edge comparison is limited by differing gene spaces (6,897 / 8,736 / 7,041 genes).

**CellChat temporal resolution.** The communication layer inherits the stitched axis but was sparsely covered at 24 h in the original two-cohort design (GSE174574 yielded only 3 LR records, 2 significant), so no 24 h claim was made and all 22 cross-time-consistent pairs came from 2 d ↔ 14 d. **This gap is closed by GSE197731**, powering both 24 h (38 significant WT pairs) and 48 h (42 pairs); the 24 h window is now supported by two cohorts. Direct LR-pair replication between the two 24 h cohorts is null (Jaccard = 0.00, a power artefact bounded at ≈0.05), so we assess consistency at pathway/cell-type level (Thrombospondin, Pericyte→Pericyte converge; 3.9, Supplementary Fig. S2). The early 24 h inflammatory wave is still richer in GSE197731 than GSE174574, so the two 24 h cohorts are complementary, and 48 h is unique to GSE197731.

**L4 drug reversal.** Hypothesis-generation, not efficacy prediction: LINCS profiles are non-neuronal cancer cell lines; permutation was not significant (p ≈ 0.3); entirely in silico with no wet-lab confirmation (3.6). The reverse-matched classes (HDAC inhibitors, statins) are independently supported in stroke/neuroprotection literature, so the signal direction is plausible though not significant.

**L5 causal support.** A *re-analysis of public, non-stroke perturbation data at the program level*; it supports directionality but is not causal validation within stroke, not edge-level, and not a test of the framework's specific edges (3.7). SigCom LINCS gives orthogonal support for GATA2 (OE rank 3/33,782, self-specific) and correct reverser direction for all three CRISPR KOs, but lacks TF-level self-specificity in the KO library and showed mixed SOX10 OE directionality; the K562 null is reported as a context boundary, not a refutation, with a positive-control ceiling (even GATA1 shows on-target knockdown without coherent regulon response).

**L3 species convergence.** Human activation uses peripheral blood (not brain), is cross-sectional (not time-resolved), and lacked deconvolution; SOX10-module activation in blood is not remyelination evidence (3.5b), and PAX6 (brain negative control) was also activated.

**Model capacity and reproducibility.** All analyses use a fixed DoRothEA graph with a linear readout; a learnable graph or non-linear deep readout could change the conclusions, and we constrain to this regime to isolate graph-structure contribution. Reproducibility uses a `mygene` Ensembl-to-symbol mapping (Internet on first run; a pre-computed cache is provided as Table S4 so the pipeline runs fully offline); the `bbb_gnn` conda environment pins dependencies (numpy 2.2.6, scipy 1.15.3, pandas 2.3.3) and the manifest includes cache SHA-256. The pipeline is released as a GitHub repo with a Binder-ready notebook, with a conda-forge package planned.

**External validity.** Demonstrated in a single disease (ischaemic stroke); generality to other temporal-rewiring domains remains to be tested.
'''

# ---- apply section replacements ----
text = replace_range('### **2.4 Cell–cell communication remodelling**', '### **2.5 Cross-species test**', new_24)
text = replace_range('### **3.3 Temporal rewiring recovers biologically coherent, established stroke programs**', '### **3.4 Level 1, Cross-cohort master-regulator reproducibility**', new_33)
text = replace_range('#### **3.5a Structural convergence in the human GRN**', '### **3.6 Drug-perturbation relevance via LINCS**', new_35ab)
text = replace_range('### **3.6 Drug-perturbation relevance via LINCS**', '### **3.7 Program-level directional causal support from public TF perturbation**', new_36)
text = replace_range('#### **3.7a Native-lineage bulk KO (L5a)**', '### **3.8 Cross-modality synthesis of gene-level perturbation support**', new_37abc)
text = replace_range('### **3.8 Cross-modality synthesis of gene-level perturbation support**', '### **3.9 Cell–cell communication remodelling across stroke transitions**', new_38)
text = replace_range('### **3.9 Cell–cell communication remodelling across stroke transitions**', '## **Discussion**', new_39)
text = replace_range('### **4.3 Edge instability as a biological finding, not a limitation**', '### **4.4 Limitations**', new_43)
text = replace_range('### **4.4 Limitations**', '### **4.5 Future directions**', new_44)

# ---- remove embedded Supplementary Materials (S1-S8) to supp, keep References ----
i = text.index('**Supplementary Materials**')
j = text.index('**References**')
supp_tables_text = text[i:j]
text = text[:i] + text[j:]

# ---- fix in-text Table 11 -> Table S10 reference in Fig 8 legend (kept verbatim) ----
text = text.replace('the 18 linked to master-regulator programs are listed in Table 11.',
                    'the 18 linked to master-regulator programs are listed in Table S10.')

# ---- replace tail Tables(in-text)..EOF with revised block (drop Supplementary Figures to supp) ----
k = text.index('**Tables (in-text)**')
supp_figs_text = text[text.index('**Supplementary Figures**'):]
new_tables_block = '''**Tables (in-text)**
**Table 1.** Five-level evidence ladder (L1–L5): design, evidence type, and strength. *[in-text, 3.3; visual summary: Fig. 7]*
**Table 2.** Summary of significant rewiring edges per transition. *[in-text, 3.3]*
Tables 1 and 2 are presented in the main text. Supplementary Tables S1–S10 (S1–S8: detailed evidence-ladder statistics; S9: cross-modality perturbation support map, formerly Table 10; S10: core remodelled ligand–receptor pairs, formerly Table 11) and Supplementary Figures S1–S2 are provided in the Supplementary Materials.
'''
text = text[:k] + new_tables_block

# ---- build supplementary file ----
S9 = '''**Table S9.** Cross-modality perturbation support map (formerly Table 10)

| **TF** | **Native-lineage bulk KO (L5a)** | **LINCS OE mimicker (A)** | **LINCS CRISPR-KD reverser (A)** | **K562 sc-CRISPR regulon response (C)** |
| --- | --- | --- | --- | --- |
| SOX10 | rank 46/412, OR↓ 1.81, p ≈ 0 ✓ | mixed | top 0.90 % (non-specific) | rank 304/332 — locus absent |
| CEBPB | rank 149/404, OR↓ 1.20, p = 0.022 ✓ | no OE data | top 0.46 % (non-specific) | rank 239/332, on-target, p = 0.84 |
| GATA2 | not tested | rank 3/33,782, p = 1.4 × 10⁻⁵ ✓✓ | top 1.17 % (non-specific) | rank 139/332, on-target, p = 0.18 |

The three focal stroke TFs rank far below the in-context positives (139–304/332). Among K562 master TFs the regulon-response test recovers a significant down-shift for MYC (rank 19/332, MWU p = 3.1 × 10⁻³) and BCL11A (29/332, p = 7.5 × 10⁻³); even canonical K562 erythroid master GATA1 shows strong on-target knockdown (self-Z −0.54) yet no coherent DoRothEA-regulon down-shift (mean Z +0.27, rank 187/332), showing generic regulons only partially track TF activity even in-context (see Table S8).

'''

S10 = '''**Table S10.** Core remodelled ligand–receptor pairs: consistent at both 2 d and 14 d and linked to a master-regulator program (Sox10/Cebpb/Gata2) (formerly Table 11)

| **Ligand → Receptor** | **Pathway** | **Transitions** | **log₂FC (2 d)** | **log₂FC (14 d)** |
| --- | --- | --- | --- | --- |
| Ccl2 → Ccr2 | Chemokine | 2 d, 14 d | +3.40 | +3.29 |
| Ccl3 → Ccr5 | Chemokine | 2 d, 14 d | +4.90 | +6.56 |
| Ccl4 → Ccr5 | Chemokine | 2 d, 14 d | +5.54 | +6.98 |
| Cxcl10 → Cxcr3 | Chemokine | 2 d, 14 d | +2.37 | +3.04 |
| Cxcl2 → Cxcr2 | Chemokine | 2 d, 14 d | +1.74 | −4.11 |
| Cxcl12 → Cxcr4 | Chemokine | 2 d, 14 d | −0.87 | +3.54 |
| Fn1 → Itgb1 | ECM | 2 d, 14 d | +3.22 | +3.56 |
| Lamb2 → Itgb1 | ECM | 2 d, 14 d | +2.76 | +3.52 |
| Col4a1 → Cd44 | ECM | 2 d, 14 d | +4.86 | +4.63 |
| Spp1 → Cd44 | Osteopontin | 2 d, 14 d | +5.55 | +3.93 |
| Thbs1 → Cd36 | Thrombospondin | 2 d, 14 d | +2.55 | +2.11 |
| Thbs1 → Cd47 | Thrombospondin | 2 d, 14 d | +2.62 | −3.19 |
| Tgfb1 → Acvrl1 | TGFβ | 2 d, 14 d | +2.43 | +2.78 |
| Csf1 → Csf1r | Cytokine | 2 d, 14 d | +2.25 | +3.24 |
| Tnf → Tnfrsf1a | Cytokine | 2 d, 14 d | +3.41 | +3.33 |
| Icam1 → Itgb2 | Adhesion | 2 d, 14 d | +3.12 | +4.71 |
| Osm → Osmr | Cytokine | 2 d, 14 d | +2.22 | +1.72 |
| Ccl3 → Ccr1 | Chemokine | 2 d, 14 d | +3.72 | +4.28 |

(Negative values indicate weakened communication; direction reversal details are provided in the main text. All 18 pairs showed significant differences simultaneously at both 2 days and 14 days for GSE225948.)

'''

ST1 = '''**Supplementary Text S1. Cross-species enrichment detail (related to 3.5a–b).**
Three links were significantly conserved (Table S2): **SOX10 → human myelin/oligodendrocyte** overlapping *PLP1, MBP, MAG, MPZ, PMP22* (major myelin structural proteins) plus *GJC2* (oligodendrocyte gap junction) and *PDGFRA* (oligodendrocyte-precursor marker); the mouse top rewired TF projects precisely onto the human myelin-regeneration program, linking to Sox10→Plp1 (3.3). **CEBPB → human neuroinflammation** overlapping *IL1B, IL6, TNF, CCL3, CCL5, NOS2, PTGS2, STAT3*. **GATA2 → neuroinflammation** overlapping *TLR2, TLR4, NFKB1, NFKBIA* and CCL/CXCL chemokines: the TLR/NF-κB innate-immune module. Non-significant / expected-negative results are reported honestly: AR/ERG/NR2F2/PAX5/RUNX3/SOX9 showed no tissue-specific enrichment (emp. p = 0.29–0.65); SOX2/E2F1/GATA3 are too broadly targeting to show single-tissue enrichment (biologically expected).

'''

ST2 = '''**Supplementary Text S2. L5 cross-dataset and modality detail (related to 3.7a–c).**
**Cross-dataset specificity (L5a).** The Sox10 program is specifically down only where Sox10 is perturbed (rank 46 in GSE269122 vs 278 in GSE273163); the Cebpb program is down in both (oligodendrocyte maturation and inflammatory programs are co-regulated) but most down where Cebpb itself is perturbed. **SigCom LINCS (L5b) detail.** For each focal TF we submit its human DoRothEA target program (up-gene query, ≤500 targets) to the SigCom LINCS `l1000_xpr` and `l1000_oe` libraries, recording the percentile rank of the TF's *own* perturbation signature as a reverser (KD) or mimicker (OE) and its self-vs-cross specificity (Table S6). **Replogle K562 (L5c) detail.** From the genome-scale CRISPRi pseudo-bulk (11,258 perturbations, 585 NTCs, gemgroup-Z; `anndata` backed mode, Ensembl→symbol via `mygene`) we take the TF's own perturbation row, baseline-correct against the NTC mean (`np.nan_to_num` to neutralise gemgroup-Z ∞ from constant-variance genes), and test whether the specific DoRothEA target set is shifted down: mean target Z, one-sided Mann–Whitney U, Fisher OR on bottom-quartile genes, and rank among all 332 candidate programs. SOX10's locus is absent from the K562 gene space (the TF is not expressed in myeloid K562); CEBPB and GATA2 confirm on-target knockdown yet their target programs are not co-down-regulated (Table S7).

'''

ST3 = '''**Supplementary Text S3. Cell–cell communication detail (related to 3.9).**
**Cohort coverage and time resolution.** Of 117 curated high-confidence mouse LR pairs, 46 passed MIN_FRAC gating across the two remodelling cohorts (GSE225948 at 2 d / 14 d contributed 44 pairs and 83 LR–transition records, 61 significant; GSE174574 at 24 h contributed 2 further pairs and 3 records, 2 significant). GSE197731 extends the layer to 24 h and 48 h: its WT arm contributed 108 records (80 significant; 59 at 24 h with 38 significant, 49 at 48 h with 42 significant), and GSE174574 (24 h, WT) contributed 3 records (2 significant). Comparing the two 24 h cohorts at the LR-pair level gives a Jaccard of 0.00 (GSE174574: 2 significant LR pairs, Egfr→Egfr and Thbs2→Cd47; GSE197731_WT: 38 significant LR pairs) — expected by construction, assessed instead at pathway and cell-type resolution where Thrombospondin signalling and Pericyte→Pericyte communication converge. At the pathway level, 1 of the 2 cohort-1 24 h pathways (Thrombospondin; the other EGF) is recovered among the 14 pathways implicated by GSE197731_WT 24 h (pathway Jaccard = 0.067); at the sender→receiver level, Pericyte→Pericyte is present in both cohorts' 24 h significant sets (cohort 1: 2 pairs; cohort 3: 25). **48 h as a new intermediate node.** GSE197731's 48 h arm (42 significant LR pairs) is the only sub-acute point between 24 h and 2 d, dominated by the same chemokine/complement/ECM/cytokine axes. **Prdx1-KO genotype effect (secondary).** At 24 h, WT shows 38 significant LR pairs and KO 45; 30 (79 %) are shared, 8 WT-specific and 15 KO-specific; KO-specific pairs (e.g. Cx3cl1→Cx3cr1, Ccl5→Ccr5, Vegfa→Kdr, Mif→Cd74) point to oxidative-stress-dependent rewiring of the microglial/endothelial axis, consistent with Prdx1's antioxidant role. **Temporal dynamics.** For several consistent pairs the sign reverses between 2 d and 14 d: Thbs1→Cd47 strengthens at 2 d (+2.62) but weakens by 14 d (−3.19); Cxcl2→Cxcr2 shifts +1.74 → −4.11; Cxcl12→Cxcr4 −0.87 → +3.54, tracing the transition from subacute immune recruitment to repair/remodelling.

'''

supp_file = '# **Supplementary Materials for: Recovering Temporal Regulatory Rewiring**\n\n' + \
            supp_tables_text.strip() + '\n\n' + \
            S9 + S10 + ST1 + ST2 + ST3 + \
            supp_figs_text.strip() + '\n'

open(MAIN_OUT, 'w', encoding='utf-8').write(text)
open(SUPP_OUT, 'w', encoding='utf-8').write(supp_file)

# ---- assertions ----
assert '### **2.4 Cell–cell communication remodelling**' in text
assert text.count('MIN_FRAC = 0.10') == 1  # condensed once
assert 'Table S9' in text and 'Table S10' in text
assert '**Supplementary Materials**' not in text  # removed from main
assert '**Supplementary Figures**' not in text    # removed from main
assert 'Table 11.' not in text                    # renamed
assert '**References**' in text
print('B-package applied. main=%d bytes, supp=%d bytes' % (len(text), len(supp_file)))
