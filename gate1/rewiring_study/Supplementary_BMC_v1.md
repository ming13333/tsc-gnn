# Supplementary material — Decomposing TF–Target Coupling Change in Single-Cell Data


## Supplementary Figures

![Figure S1](figures/figureS1_pc_correction.png)
- **Supplementary Figure S1.** PC composition correction: raw vs corrected ΔW for all significant edges.
![Figure S2](figures/figureS2.png)
- **Supplementary Figure S2.** 24 h / 48 h cell–cell communication in GSE197731 (WT) and cross-cohort 24 h consistency. (A) Heatmap of log₂(ipsilateral/contralateral) communication score for the 38 significant 24 h WT ligand–receptor pairs. (B) Pathway-level convergence between the two 24 h cohorts (GSE174574 vs GSE197731_WT): 2 vs 14 pathways, 1 shared (Thrombospondin; pathway Jaccard = 0.067). (C) Sender→receiver cell-type convergence: 2 vs 25 significant cell-type pairs, 1 shared (Pericyte→Pericyte). Panels B/C show that cross-cohort agreement is meaningful at the pathway/cell-type resolution even though the LR-pair Jaccard is 0.00 (power asymmetry).

## Supplementary Tables

**Table S1.** Cross-cohort Spearman correlations for TF master-regulator rankings
| **Comparison** | **Common TFs** | **Spearman ρ** | **p** |
| --- | --- | --- | --- |
| Integrated vs cohort 1 | 251 | +0.517 | 1.5 × 10⁻¹⁸ |
| Integrated vs cohort 2 | 235 | +0.548 | 8.8 × 10⁻²⁰ |
| Cohort 1 vs cohort 2 | 242 | +0.482 | 1.7 × 10⁻¹⁵ |
**Table S2.** Cross-species regulatory convergence: structural enrichment of human ortholog targets
| **TF (human)** | **Reference set** | **k/n** | **OR** | **Hypergeom. p** | **Emp. p (perm)** |
| --- | --- | --- | --- | --- | --- |
| SOX10 | myelin/oligo | 7/22 | 27.0 | 6.0 × 10⁻⁸ | 0.0005 |
| CEBPB | neuroinflammation | 8/23 | 16.5 | 3.2 × 10⁻⁷ | 0.024 |
| GATA2 | neuroinflammation | 15/23 | 4.6 | 3.3 × 10⁻⁴ | 0.047 |
**Table S3.** Human stroke blood (GSE16561) module activation
| **Module** | **targets (present/total)** | **Δ (stroke−control)** | **Cliff's δ** | **p** |
| --- | --- | --- | --- | --- |
| CEBPB (inflammation) | 555/589 | +0.058 | +0.89 | 3.8 × 10⁻⁹ |
| SOX10 (myelin/oligo) | 296/322 | +0.045 | +0.83 | 4.9 × 10⁻⁸ |
| GATA2 (inflammation) | 4780/5370 | +0.023 | +0.76 | 5.2 × 10⁻⁷ |
**Table S4.** Sox10 cKO (GSE269122): target program directional support
| **TF program** | **n** | **mean log₂FC** | **OR↓** | **Fisher p** | **Rank (most-negative)** |
| --- | --- | --- | --- | --- | --- |
| Sox10 (perturbed) | 319 | −0.090 | 1.81 | ≈ 0 | 46 / 412 (top 11 %) |
| Cebpb (control) | 570 | −0.065 | 1.83 | ≈ 0 | 147 / 412 |
| Gata2 (control) | 5177 | −0.033 | 1.33 | ≈ 0 | 309 / 412 |
| Sox2 (control) | 3121 | −0.025 | 1.29 | ≈ 0 | 339 / 412 |
**Table S5.** Cebpb het-KO (GSE273163): target program directional support
| **TF program** | **n** | **mean log₂FC** | **OR↓** | **Fisher p** | **Rank (most-negative)** |
| --- | --- | --- | --- | --- | --- |
| Cebpb (perturbed) | 555 | −0.172 | 1.20 | 0.022 | 149 / 404 (top 37 %) |
| Gata2 (control) | 4889 | −0.147 | 1.15 | ≈ 0 | 205 / 404 |
| Sox10 (control) | 307 | −0.128 | 0.95 | 0.68 | 278 / 404 |
**Table S6.** SigCom LINCS: signature-match results
| **Assay (SigCom LINCS)** | **Gene** | **Metric** | **Rank / total** | **p / percentile** | **Self-specific?** | **Note** |
| --- | --- | --- | --- | --- | --- | --- |
| OE mimicker | GATA2 | own OE signature mimics GATA2 target program | 3 / 33,782 (top 0.01 %) | 1.4 × 10⁻⁵ | Yes (self 0.01 % vs best cross 4.98 %) | strong activator evidence |
| OE mimicker | SOX10 | own OE signature mimics SOX10 target program | mixed direction | — | n/a | mixed directionality |
| OE mimicker | CEBPB | own OE signature mimics CEBPB target program | no OE data | — | n/a | not in library |
| CRISPR-KD reverser | SOX10 | own KO signature reverses SOX10 target program | top 0.90 % | — | No (self ≈ cross) | directionally correct |
| CRISPR-KD reverser | CEBPB | own KO signature reverses CEBPB target program | top 0.46 % | — | No | directionally correct |
| CRISPR-KD reverser | GATA2 | own KO signature reverses GATA2 target program | top 1.17 % | — | No | directionally correct |
**Table S7.** K562 sc-CRISPR: regulon-response results
| **TF** | **self-Z (on-target)** | **regulon mean-Z** | **MWU p** | **rank / 332** | **K562 context** |
| --- | --- | --- | --- | --- | --- |
| SOX10 | absent (locus not in K562) | +0.018 | 0.91 | 304 | not expressed |
| CEBPB | −0.43 | +0.007 | 0.84 | 239 | partial |
| GATA2 | −0.19 | +0.004 | 0.18 | 139 | in-context, yet null |
**Table S8.** K562 positive-control regulon response
| **K562 TF** | **Test** | **Rank / 332** | **MWU p** | **self-Z (on-target)** | **regulon mean-Z** | **Interpretation** |
| --- | --- | --- | --- | --- | --- | --- |
| MYC | positive control | 19 | 3.1 × 10⁻³ | n/r | down-shift | significant down-shift ✓ |
| BCL11A | positive control | 29 | 7.5 × 10⁻³ | n/r | down-shift | significant down-shift ✓ |
| GATA1 | in-context erythroid master | 187 | n/r | −0.54 | +0.27 | on-target, regulon null (coarse proxy) |
| SOX10 | focal stroke TF | 304 | 0.91 | absent (locus not in K562) | +0.018 | locus absent (reproduced from Table S7) |
| CEBPB | focal stroke TF | 239 | 0.84 | −0.43 | +0.007 | on-target, regulon null |
| GATA2 | focal stroke TF | 139 | 0.18 | −0.19 | +0.004 | in-context, yet regulon null |
**Table S9.** Cross-modality perturbation support map
| **TF** | **Native-lineage bulk KO (L5a)** | **LINCS OE mimicker (A)** | **LINCS CRISPR-KD reverser (A)** | **K562 sc-CRISPR regulon response (C)** |
| --- | --- | --- | --- | --- |
| SOX10 | rank 46/412, OR↓ 1.81, p ≈ 0 ✓ | mixed | top 0.90 % (non-specific) | rank 304/332 — locus absent |
| CEBPB | rank 149/404, OR↓ 1.20, p = 0.022 ✓ | no OE data | top 0.46 % (non-specific) | rank 239/332, on-target, p = 0.84 |
| GATA2 | not tested | rank 3/33,782, p = 1.4 × 10⁻⁵ ✓✓ | top 1.17 % (non-specific) | rank 139/332, on-target, p = 0.18 |
The three focal stroke TFs rank far below the in-context positives (139–304/332). Among K562 master TFs the regulon-response test recovers a significant down-shift for MYC (rank 19/332, MWU p = 3.1 × 10⁻³) and for BCL11A (29/332, p = 7.5 × 10⁻³). Canonical K562 erythroid master GATA1 behaves differently: on-target knockdown is strong (self-Z −0.54), yet there is no coherent DoRothEA-regulon down-shift (mean Z +0.27, rank 187/332). Generic regulons therefore track TF activity only partially, even in context (Table S8).
**Table S10.** Core remodelled ligand–receptor pairs: consistent at both 2 d and 14 d and linked to a master-regulator program (Sox10/Cebpb/Gata2)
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
Negative values indicate weakened communication; direction reversal details are provided in the main text. All 18 pairs showed significant differences simultaneously at both 2 days and 14 days for GSE225948.
**Table S11.** Significant edges removed by the endpoint detection-rate filter. Edges with pooled *q* < 0.05 that fail the minimum endpoint detection requirement (≥ 1 % non-zero cells for both the TF and its target in both windows of the transition). The limiting endpoint is the gene × time-point combination with the lowest detection rate. These edges are excluded from Figure 3 and from all edge-level statements in the text. *q* is the permutation pooled-FDR value; because the pooled null contains n_perm × E = 200 × 11,434 = 2.29 × 10⁶ values, the smallest non-zero value the procedure can return is 4.4 × 10⁻⁷, and values at that floor are reported as '< 4.4 × 10⁻⁷'.
| Transition | TF | Target | ΔW | *q* (pooled) | Min endpoint detection | Limiting endpoint |
| --- | --- | --- | --- | --- | --- | --- |
| sham→24h | Fosl1 | Clu | -0.167 | 6.67e-03 | 0.0003 | Fosl1 @ sham |
| sham→24h | Jun | Fosl1 | +0.127 | < 4.4 × 10⁻⁷ | 0.0003 | Fosl1 @ sham |
| sham→24h | Vdr | Ptma | +0.115 | < 4.4 × 10⁻⁷ | 0.0003 | Vdr @ sham |
| 24h→2d | Fos | F3 | +0.113 | 4.69e-02 | 0.0016 | F3 @ 2d |
| 24h→2d | Fos | Nr1i3 | -0.132 | < 4.4 × 10⁻⁷ | 0.0000 | Nr1i3 @ 2d |
| 24h→2d | Fos | Rnf217 | -0.140 | 2.33e-03 | 0.0015 | Rnf217 @ 2d |
| 24h→2d | Gata3 | Atf3 | +0.083 | 1.63e-02 | 0.0009 | Gata3 @ 2d |
| 24h→2d | Jund | F3 | +0.136 | 8.33e-04 | 0.0016 | F3 @ 2d |
| 24h→2d | Klf9 | Fgfr3 | +0.199 | 8.33e-04 | 0.0003 | Fgfr3 @ 2d |
| 24h→2d | Nr2f1 | Tmsb4x | +0.128 | < 4.4 × 10⁻⁷ | 0.0002 | Nr2f1 @ 2d |
| 24h→2d | Otx2 | Enpp2 | +0.572 | < 4.4 × 10⁻⁷ | 0.0004 | Otx2 @ 2d |
| 24h→2d | Sox10 | Ank3 | +0.735 | < 4.4 × 10⁻⁷ | 0.0000 | Sox10 @ 2d |
| 24h→2d | Sox2 | Gpm6b | +0.379 | < 4.4 × 10⁻⁷ | 0.0000 | Sox2 @ 2d |
| 24h→2d | Sox2 | Lsamp | +0.857 | < 4.4 × 10⁻⁷ | 0.0000 | Sox2 @ 2d |
| 24h→2d | Sox2 | Mafb | +0.095 | < 4.4 × 10⁻⁷ | 0.0000 | Sox2 @ 2d |
| 24h→2d | Sox2 | Tst | +0.773 | < 4.4 × 10⁻⁷ | 0.0000 | Sox2 @ 2d |
| 24h→2d | Sox9 | Hapln1 | +0.697 | < 4.4 × 10⁻⁷ | 0.0002 | Hapln1 @ 2d |
| 24h→2d | Tead4 | Prkch | +0.206 | 4.19e-02 | 0.0015 | Tead4 @ 2d |
| 24h→2d | Ybx1 | Mmp13 | +0.108 | 4.19e-02 | 0.0009 | Mmp13 @ 2d |
| 2d→14d | Egr1 | Ndufa4l2 | -0.133 | 2.23e-02 | 0.0010 | Ndufa4l2 @ 14d |
| 2d→14d | Fos | Ak8 | +0.108 | 1.05e-02 | 0.0007 | Ak8 @ 14d |
| 2d→14d | Fos | F2r | +0.178 | < 4.4 × 10⁻⁷ | 0.0007 | F2r @ 2d |
| 2d→14d | Fos | Lama3 | -0.165 | < 4.4 × 10⁻⁷ | 0.0000 | Lama3 @ 14d |
| 2d→14d | Fos | Nr1i3 | +0.118 | < 4.4 × 10⁻⁷ | 0.0000 | Nr1i3 @ 2d |
| 2d→14d | Fos | Rnf217 | +0.110 | 2.73e-02 | 0.0006 | Rnf217 @ 14d |
| 2d→14d | Gata2 | Plscr2 | -0.201 | 1.91e-02 | 0.0065 | Plscr2 @ 14d |
| 2d→14d | Hey2 | Acta2 | +0.589 | < 4.4 × 10⁻⁷ | 0.0000 | Hey2 @ 14d |
| 2d→14d | Sox10 | Plp1 | +0.507 | < 4.4 × 10⁻⁷ | 0.0000 | Sox10 @ 2d |
| 2d→14d | Sox2 | Gpm6b | -0.318 | < 4.4 × 10⁻⁷ | 0.0000 | Sox2 @ 2d |
| 2d→14d | Sox2 | Lsamp | -0.728 | < 4.4 × 10⁻⁷ | 0.0000 | Sox2 @ 2d |
| 2d→14d | Sox2 | Map1b | +0.353 | 3.33e-03 | 0.0000 | Sox2 @ 2d |
| 2d→14d | Sox2 | Tst | -0.746 | < 4.4 × 10⁻⁷ | 0.0000 | Sox2 @ 2d |
| 2d→14d | Stat1 | Ifnb1 | -0.102 | 2.17e-02 | 0.0032 | Ifnb1 @ 2d |
| 2d→14d | Tead4 | Prkch | -0.211 | 4.16e-02 | 0.0015 | Tead4 @ 2d |
| sham→14d | Egr1 | Nr2f1 | -0.184 | < 4.4 × 10⁻⁷ | 0.0000 | Nr2f1 @ 14d |
| sham→14d | Erg | Flnb | +0.186 | 4.46e-02 | 0.0086 | Flnb @ 14d |
| sham→14d | Fos | Ak8 | +0.088 | 2.86e-02 | 0.0007 | Ak8 @ 14d |
| sham→14d | Fos | Creb5 | -0.103 | 1.48e-02 | 0.0076 | Creb5 @ 14d |
| sham→14d | Fos | Vdr | +0.118 | 1.98e-02 | 0.0003 | Vdr @ sham |
| sham→14d | Fosl1 | Clu | -0.187 | < 4.4 × 10⁻⁷ | 0.0003 | Fosl1 @ sham |
| sham→14d | Hey2 | Acta2 | +0.653 | < 4.4 × 10⁻⁷ | 0.0000 | Hey2 @ 14d |
| sham→14d | Jun | Creb5 | -0.129 | 4.41e-03 | 0.0076 | Creb5 @ 14d |
| sham→14d | Jun | Fosl1 | +0.111 | 1.00e-03 | 0.0003 | Fosl1 @ sham |
| sham→14d | Jun | Gja1 | +0.114 | 6.05e-03 | 0.0069 | Gja1 @ 14d |
| sham→14d | Nr2f1 | Tmsb4x | +0.141 | < 4.4 × 10⁻⁷ | 0.0000 | Nr2f1 @ 14d |
| sham→14d | Nr2f2 | Mylk | +0.261 | 3.85e-04 | 0.0034 | Mylk @ 14d |
| sham→14d | Nr2f2 | Tns1 | +0.194 | 1.27e-02 | 0.0035 | Nr2f2 @ 14d |
| sham→14d | Otx2 | Enpp2 | +0.681 | < 4.4 × 10⁻⁷ | 0.0000 | Otx2 @ 14d |
| sham→14d | Runx3 | Hdac4 | -0.085 | 2.61e-02 | 0.0045 | Runx3 @ sham |
| sham→14d | Runx3 | Klrd1 | -0.332 | 3.85e-04 | 0.0045 | Runx3 @ sham |
| sham→14d | Sox10 | Ank3 | +0.723 | < 4.4 × 10⁻⁷ | 0.0007 | Sox10 @ 14d |
| sham→14d | Sox10 | Plp1 | +0.418 | < 4.4 × 10⁻⁷ | 0.0007 | Sox10 @ 14d |
| sham→14d | Sox2 | Map1b | +0.349 | 1.20e-02 | 0.0008 | Sox2 @ 14d |
| sham→14d | Sox9 | Hapln1 | +0.788 | < 4.4 × 10⁻⁷ | 0.0000 | Hapln1 @ 14d |

**Replicate-level re-analysis of GSE225948.** Dataset: brain samples, young arm (8–10 weeks). The 2 d comparison is 4 sham libraries versus 4 stroke libraries; each library pools 4–5 hemispheres, so the independent unit is the library, not the cell. The 2 d versus 14 d comparison is 4 stroke libraries against 4 stroke libraries from the same cohort. All rules were fixed before any value was inspected (frozen rule files deposited with the code). Statistics: per-library Pearson r → artanh → equal-weight group mean → ΔW_z = mean(B) − mean(A); exact permutation of library labels (C(8,4) = 70 allocations, observed included, two-sided), so the smallest attainable p is 2/70 = 0.0286 and Benjamini–Hochberg cannot return q < 0.05 for an edge set of this size. Edge-set inference uses the joint null of the floor count over the same 70 allocations (W9/W10); a binomial tail is reported for the archive only.

---

**Table S12. Edge-set-level summary of the replicate-level re-estimation.**

| Comparison | Estimable edges | Edges at permutation floor | Expected under exchangeability | Excess | Exact joint permutation p (70 allocations) | Binomial p (descriptive only) | BH q < 0.05 | Cell-level analytic q < 0.05 (comparator) | ρ, library-level vs cell-level ΔW ranking |
|---|---:|---:|---:|---:|---|---|---:|---:|---:|
| 2 d sham vs 2 d stroke (treatment) | 3,697 | 965 | 105.6 | 9.14× | 2/70 = 0.029 | ≈0 | 0 | 3,682 (99.6 %) | 0.937 |
| 2 d stroke vs 14 d stroke (time) | 4,289 | 166 | 122.5 | 1.35× | 18/70 = 0.26 | 8.7×10⁻⁵ | 0 | 4,241 (98.9 %) | 0.870 |
| 2 d sham vs 14 d stroke (injury, 14 d node) | 3,745 | 747 | 107.0 | 6.98× | 2/70 = 0.029 | ≈0 | 0 | 2,529 (67.5 %) | 0.945 |

*Notes.* The cell-level analytic test (two-sample Fisher–z on pooled cells) is reported only to quantify how far a cell-level null inflates evidence; it is not used for inference. With 3,697 tests and a minimum attainable p of 0.0286, the 965 edges at the floor share p = 0.0286 and the smallest attainable Benjamini–Hochberg q is 0.0286 × 3,697 / 965 = 0.110; the full p-vector therefore rejects at no rank. The same argument applies to the other two comparisons, in which no edge reaches q < 0.05 either. The third row is the only other within-cohort 4 versus 4 the dataset affords (sham 2 d versus stroke 14 d); it was run under the same frozen rules and confounds elapsed time with the evolution of injury, but not with batch. Its cell-level comparator and ranking correlation are reported on the same footing as the other two rows, and reproduce the same pattern, so the unit-sensitivity caveat is not an artefact of either particular contrast. The binomial column is the tail of an independence model that the shared-TF dependence structure violates by design (the permutation null of the floor count is up to 15.5× wider than independence implies); it is retained for continuity with the analysis archive and is not used for inference. The time contrast makes the point: its binomial tail is 8.7×10⁻⁵ while its exact joint p is 0.26, and the discrepancy measures the dependence that the binomial ignores rather than an effect. Full per-edge output is provided as `W2_edges_sham2d_vs_stroke2d.csv`, `W2_edges_stroke2d_vs_14d.csv` and `W2c_edges_sham2d_vs_14dstroke.csv`.

**Table S13. Composition-held strata, detection-threshold sweep and leave-one-library-out stability.**

*(A) Strata at the 1 % detection threshold, with the exact joint permutation null*

| Stratum | Libraries with ≥50 cells | Estimable edges | At floor | Expected | Null median | Next-highest allocation | Excess | Exact p |
|---|---|---:|---:|---:|---:|---:|---:|---|
| All cells (mixed) | 8/8 | 3,697 | 965 | 105.6 | 56.0 | 211 | 9.14× | 2/70 = 0.029 |
| Endothelium, all subtypes | 8/8 | 1,699 | 119 | 48.5 | 42.0 | 105 | 2.45× | 2/70 = 0.029 |
| Endothelium, EC1 only | 8/8 | 1,131 | 58 | 32.3 | 28.0 | 82 | 1.79× | 4/70 = 0.057 |
| Endothelium, EC1 + EC4 | 8/8 | 1,222 | 75 | 34.9 | 30.0 | 98 | 2.15× | 4/70 = 0.057 |
| Microglia | 8/8 | 3,585 | 694 | 102.4 | 60.0 | 294 | 6.78× | 2/70 = 0.029 |
| Endothelium, EC4 only | 6/8 | — | — | — | — | — | not tested | — |
| Monocyte-derived cells | 4/8 | — | — | — | — | — | not tested | — |

*Notes to (A).* The null is the distribution of the floor count over all 70 library-label allocations, each treated in turn as the observed one; its mean equals E × 2/70 by symmetry, while its standard deviation exceeds the independence value by a factor that ranges from 2.4 (EC1) to 15.5 (all cells), and the distribution is right-skewed because a minority of allocations separate the two arms almost completely. The next-highest column is the largest count among the 69 non-observed allocations (excluding the complementary allocation when it ties the observed one). Strata were fixed before values were inspected; a stratum enters only if every library contributes ≥ 50 cells, which excludes EC4 alone and monocyte-derived cells (43–99 per sham library).

*(B) Detection-threshold sweep*

| Threshold | Endothelium (all): edges | Excess | EC1: edges | Excess | Microglia: edges | Excess |
|---|---:|---:|---:|---:|---:|---:|
| 0.5 % | 2,801 | 2.54× | 1,624 | 2.07× | 4,536 | 6.07× |
| 1.0 % (main text) | 1,699 | 2.45× | 1,131 | 1.79× | 3,585 | 6.78× |
| 2.0 % | 872 | 3.09× | 542 | 1.74× | 1,995 | 9.47× |
| 5.0 % | 254 | 2.76× | 235 | 1.94× | 393 | 12.91× |
| 10.0 % | 83 | 2.95× | 53 | 2.64× | 63 | 21.11× |

*Notes to (B).* The sweep is reported to show that the 1 % convention is not a tuned optimum. The joint null was evaluated at the 1 % convention only, so the exact p values in (A) are the ones that apply; at the higher thresholds the estimable set shrinks to a few hundred edges and the ratios become unstable in magnitude, which is why ratios rather than p values are tabulated across the sweep. The endothelial excess stays between 2.45× and 3.09×, EC1 between 1.74× and 2.07×, and the microglial excess is monotone increasing from 6.07× to 21.11×, i.e. it does not depend on the threshold being 1 %.

*(C) Leave-one-library-out*

| Design | Endothelium (all) | EC1 | Microglia |
|---|---|---|---|
| Single library removed (8 runs, 3 vs 4) | 1.48–2.66× | 0.92–3.20× | 2.28–7.83× |
| One library removed per arm (16 runs, 3 vs 3) | 1.24–2.06× (median 1.54; 6/16 below 1.5×) | 1.06–2.03× (median 1.28; 11/16 below 1.5×) | 2.24–4.40× (median 2.71) |

*Notes to (C).* Ranges are ranges, not confidence intervals. The microglial excess is the only one that stays above 1.5× in all 16 symmetric designs, and it remains ≥ 2.24×. Microglial cell numbers differ strongly between arms (2,093–3,293 per sham library, 58–1,324 per stroke library); removing the library with 58 microglia raises the excess to 7.83× rather than lowering it, so the signal is not carried by the sparsest library. EC1 is below 1.5× in 11 of the 16 symmetric designs and its full-design estimate does not reach the floor (p = 0.057); it is therefore reported as a failed composition control, not as a result.

## Supplementary Text

- **Supplementary Text S1.** Cross-species enrichment detail (related to 3.5a–b).
- **Supplementary Text S2.** L5 cross-dataset and modality detail (related to 3.7a–c).
- **Supplementary Text S3.** Cell–cell communication detail (related to 3.9).
- **Supplementary Text S4.** Extended methods detail (related to 2.1, 2.3, 2.7).