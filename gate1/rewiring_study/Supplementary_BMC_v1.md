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
**Table S2.** Cross-species regulatory convergence: structural enrichment of human ortholog targets, all 24 tests (12 reproducible core TFs × 2 literature-curated reference sets). The three hypothesis-directed links (SOX10–myelin, CEBPB–neuroinflammation, GATA2–neuroinflammation) are reported in the main text; the remaining 21 are listed so that any multiplicity correction can be applied by the reader.

| **TF (human)** | **Reference set** | **k/n** | **OR** | **Hypergeom. p** | **Emp. p (perm)** | **Overlapping genes** |
| --- | --- | --- | ---: | ---: | ---: | --- |
| SOX10 | myelin/oligo | 7/22 | 27.00 | 6.0 × 10⁻⁸ | 5.0 × 10⁻⁴ | GJC2, MAG, MBP, MPZ, PDGFRA, PLP1, PMP22 |
| SOX10 | neuroinflammation | 0/23 | — | — | — | — |
| CEBPB | myelin/oligo | 1/22 | 1.45 | 0.5082 | 0.3913 | ST18 |
| CEBPB | neuroinflammation | 8/23 | 16.49 | 3.2 × 10⁻⁷ | 0.02349 | CCL3, CCL5, IL1B, IL6, NOS2, PTGS2, STAT3, TNF |
| GATA2 | myelin/oligo | 6/22 | 0.92 | 0.6467 | 0.5452 | CLDN11, MBP, MOBP, OLIG2, ST18, TSPAN2 |
| GATA2 | neuroinflammation | 15/23 | 4.62 | 3.3 × 10⁻⁴ | 0.04648 | CCL2, CCL5, CXCL1, CXCL2, HMGB1, IL1B, IL6, NFKB1, NFKBIA, NOS2, PTGS2, STAT1, STAT3, TLR2, TLR4 |
| AR | myelin/oligo | 0/22 | — | — | — | — |
| AR | neuroinflammation | 6/23 | 6.34 | 0.001012 | 0.3153 | IL6, NFKB1, NFKBIA, PTGS2, RELA, STAT3 |
| E2F1 | myelin/oligo | 6/22 | 0.81 | 0.7466 | 0.7481 | CLDN11, MBP, PDGFRA, PMP22, ST18, TSPAN2 |
| E2F1 | neuroinflammation | 12/23 | 2.35 | 0.03332 | 0.2559 | CCL3, CCL5, HMGB1, IL1B, IRF1, NFKB1, NFKBIA, NOS2, RELA, STAT3, TLR2, TNF |
| ERG | myelin/oligo | 1/22 | 1.60 | 0.4766 | 0.3808 | MBP |
| ERG | neuroinflammation | 0/23 | — | — | — | — |
| GATA3 | myelin/oligo | 8/22 | 0.90 | 0.6713 | 0.7286 | ASPA, CLDN11, MAL, MBP, MOBP, ST18, TSPAN2, UGT8 |
| GATA3 | neuroinflammation | 11/23 | 1.44 | 0.2491 | 0.4423 | CEBPA, CXCL1, HMGB1, IL1B, IL6, NFKB1, NFKBIA, NOS2, RELA, STAT3, TLR4 |
| NR2F2 | myelin/oligo | 0/22 | — | — | — | — |
| NR2F2 | neuroinflammation | 0/23 | — | — | — | — |
| PAX5 | myelin/oligo | 1/22 | 1.73 | 0.4511 | 0.3388 | MBP |
| PAX5 | neuroinflammation | 1/23 | 1.65 | 0.4658 | 0.6467 | STAT3 |
| RUNX3 | myelin/oligo | 1/22 | 1.75 | 0.4464 | 0.2949 | MBP |
| RUNX3 | neuroinflammation | 2/23 | 3.51 | 0.1232 | 0.3443 | NFKB1, STAT3 |
| SOX2 | myelin/oligo | 6/22 | 1.77 | 0.1748 | 0.2304 | CLDN11, MBP, PLP1, ST18, TSPAN2, UGT8 |
| SOX2 | neuroinflammation | 1/23 | 0.21 | 0.9881 | 0.962 | IL6 |
| SOX9 | myelin/oligo | 0/22 | — | — | — | — |
| SOX9 | neuroinflammation | 1/23 | 1.63 | 0.4692 | 0.6432 | HMGB1 |

*Notes.* `k/n` is the number of human ortholog targets of the TF that fall in the reference set, over the reference-set size; `OR` is the odds ratio of the 2 × 2 table and is undefined (—) when k = 0. `Hypergeom. p` is the one-sided hypergeometric tail; `Emp. p (perm)` is the empirical p from 2,000 size-matched random target sets and is the more conservative of the two. Under a Benjamini–Hochberg correction across all 24 tests, the hypergeometric p-values leave the three main-text links significant (largest adjusted p = 2.6 × 10⁻³), whereas the permutation p-values leave only SOX10–myelin significant (adjusted p = 0.012; CEBPB 0.28, GATA2 0.37). Both outcomes are reported; the weaker of the two inflammatory links should not be read as established. Non-significant results are consistent with biology rather than with a failure of the test: AR, ERG, NR2F2, PAX5, RUNX3 and SOX9 show no tissue-specific enrichment (emp. p = 0.29–0.65), and SOX2, E2F1 and GATA3 target both reference sets too broadly to enrich for either.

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

*Notes.* The cell-level analytic test (two-sample Fisher–z on pooled cells) is reported only to quantify how far a cell-level null inflates evidence; it is not used for inference. With 3,697 tests and a minimum attainable p of 0.0286, the 965 edges at the floor share p = 0.0286 and the smallest attainable Benjamini–Hochberg q is 0.0286 × 3,697 / 965 = 0.110; the full p-vector therefore rejects at no rank; reaching q < 0.05 would require at least 2,113 edges at the floor, against 965 observed. The same argument applies to the other two comparisons, in which no edge reaches q < 0.05 either. The third row is the only other within-cohort 4 versus 4 the dataset affords (sham 2 d versus stroke 14 d); it was run under the same frozen rules and confounds elapsed time with the evolution of injury, but not with batch. Its cell-level comparator and ranking correlation are reported on the same footing as the other two rows, and reproduce the same pattern, so the unit-sensitivity caveat is not an artefact of either particular contrast. The binomial column is the tail of an independence model that the shared-TF dependence structure violates by design (the permutation null of the floor count is up to 15.5× wider than independence implies); it is retained for continuity with the analysis archive and is not used for inference. The time contrast makes the point: its binomial tail is 8.7×10⁻⁵ while its exact joint p is 0.26, and the discrepancy measures the dependence that the binomial ignores rather than an effect. Full per-edge output is provided as Additional files 2–4 (`Additional_file_2_edges_2d_sham_vs_2d_stroke.csv`, `Additional_file_3_edges_2d_stroke_vs_14d_stroke.csv`, `Additional_file_4_edges_2d_sham_vs_14d_stroke.csv`); each row carries the per-library correlations (r_A, r_B), the Fisher-z group means, ΔW on both the z and r scales, the pooled-cell ΔW, the exact 70-allocation permutation p, BH q, and the cell-level analytic p and q reported as a comparator. These excesses are not prior-specific: each is reproduced by matched random priors and, at this depth asymmetry, by a depth-only contrast (Table S14); the table is therefore descriptive of the estimate, not evidence of rewiring.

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

---

**Table S14. Matched-prior and depth audit of the edge-set excess.**

Each row re-estimates the same edge-set excess against matched random priors that preserve every TF and its out-degree and draw targets from the same minimum-detection-rate bin, so that each random prior has the same number of estimable edges as the curated one and the expected floor count 2E/70 is identical. Fold = observed count / (2E/70); the real/random ratio is the specificity of the curated prior. The last two rows are data-level rather than statistical controls: in the depth-matched design every library is thinned to 300 counts per cell, and in the depth-only contrast the two deepest libraries of each arm are thinned so that both arms contain two sham and two stroke libraries and differ only in depth.

| Edge set / contrast | Normalisation | E | At floor | Real excess | Matched random priors (n) | Mean ± SD | 2.5–97.5 % | Random above real | p | Real / random | Same sign |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 d sham vs 2 d stroke | Raw counts | 3697 | 965 | 9.14× | 400 | 9.23 ± 0.22 | 8.79–9.68 | 264 | 0.6608 | 0.99 | 97% |
| 2 d sham vs 2 d stroke | Depth-residualised | 3697 | 447 | 4.23× | 400 | 3.44 ± 0.17 | 3.10–3.78 | 1 | 0.0050 | 1.23 | 82% |
| 2 d sham vs 2 d stroke | log1p-CPM | 3697 | 454 | 4.30× | 1000 | 3.70 ± 0.16 | 3.38–4.01 | 0 | 0.000999 | 1.16 | 80% |
| 2 d sham vs 2 d stroke, TF pairing shuffled | log1p-CPM | 3697 | 454 | 4.30× | 200 | 3.91 ± 0.17 | 3.56–4.24 | 3 | 0.0199 | 1.10 | 80% |
| 2 d stroke vs 14 d stroke | log1p-CPM | 4289 | 189 | 1.54× | 200 | 1.37 ± 0.09 | 1.19–1.53 | 5 | 0.0299 | 1.13 | 42% |
| 2 d sham vs 2 d stroke, microglia | log1p-CPM | 3585 | 236 | 2.30× | 1000 | 2.12 ± 0.14 | 1.85–2.38 | 91 | 0.0919 | 1.09 | 85% |
| 2 d sham vs 2 d stroke, endothelium | log1p-CPM | 1699 | 57 | 1.17× | 1000 | 1.26 ± 0.15 | 0.99–1.57 | 682 | 0.6823 | 0.93 | 84% |
| 2 d sham vs 2 d stroke, depth matched to 300 counts/cell | Raw counts (thinned) | 2164 | 142 | 2.30× | 200 | 1.91 ± 0.16 | 1.63–2.19 | 2 | 0.0149 | 1.20 | 58% |
| Depth-only contrast, arms balanced for injury (2 sham + 2 stroke each) | Raw counts (thinned) | 3009 | 987 | 11.48× | 200 | 11.40 ± 0.27 | 10.92–11.96 | 76 | 0.3831 | 1.01 | 94% |

Fold = k / (2E/70), where k is the number of edges reaching the permutation floor and 2E/70 the expectation under label exchangeability; p = (1 + #{random fold > real fold}) / (1 + n), the strict convention (the ≥ convention gives 0.101 for microglia and 0.730 for endothelium and changes no conclusion). In the two depth-matched rows E is the number of locked edges still estimable after thinning (3,697 locked), so these folds are comparable to the other rows only through the real/random ratio.

(b) Matched-prior construction. Source (TF) and each TF's out-degree are held fixed; the target is drawn from the same bin of minimum endpoint detection rate over the eight libraries (bins at 0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75), excluding self-pairs and duplicate pairs within a set; seed 2026. (c) The depth-matched rows use a different estimable edge count from the rows above because thinning removes variance: 2,164 and 3,009 edges survive out of the 3,697 locked before thinning.

---

**Supplementary Text S1. Cross-species structural enrichment, detail.** *(Results, cross-species convergence; Table S2.)*

Three links were significantly conserved (Table S2). SOX10 → human myelin/oligodendrocyte, overlapping PLP1, MBP, MAG, MPZ, PMP22 (major myelin structural proteins) plus GJC2 (oligodendrocyte gap junction) and PDGFRA (oligodendrocyte-precursor marker): the top rewired mouse TF projects precisely onto the human myelin-regeneration program, which links it to the rewired edge Sox10→Plp1. CEBPB → human neuroinflammation, overlapping IL1B, IL6, TNF, CCL3, CCL5, NOS2, PTGS2 and STAT3. GATA2 → human neuroinflammation, overlapping TLR2, TLR4, NFKB1, NFKBIA and the CCL/CXCL chemokines, i.e. the TLR/NF-κB innate-immune module. The remaining 21 of the 24 tests are listed in Table S2 and are reported as they stand: AR, ERG, NR2F2, PAX5, RUNX3 and SOX9 show no tissue-specific enrichment (emp. p = 0.29–0.65), and SOX2, E2F1 and GATA3 target both reference sets too broadly to enrich for either, which is biologically expected rather than a defect of the test. The multiplicity outcome under both p-value conventions is given in the Table S2 notes.

**Supplementary Text S2. L5 cross-dataset and cross-modality detail.** *(Methods, public TF-perturbation re-analysis; Results, context-gated causal support; Tables S4–S9.)*

*Cross-dataset specificity (L5a).* The Sox10 program is down only where Sox10 itself is perturbed (rank 46 of 412 in GSE269122 versus 278 of 404 in GSE273163, where Sox10 is not perturbed); the Cebpb program is down in both knockouts, because oligodendrocyte-maturation and inflammatory programs are co-regulated, but most down where Cebpb itself is perturbed (rank 149 of 404).

*SigCom LINCS (L5b).* For each focal TF we submitted its human DoRothEA target program (up-gene query, ≤ 500 targets) to the SigCom LINCS `l1000_xpr` and `l1000_oe` libraries and recorded the percentile rank of the TF's own perturbation signature as a reverser (knockdown) or mimicker (overexpression), together with its self-versus-cross specificity (Table S6). GATA2 overexpression mimics its own target program at rank 3 of 33,782 with self-specificity 0.01 % (best cross-signature 4.98 %); the CRISPR-knockdown reverser ranks for SOX10, CEBPB and GATA2 are directionally correct but not self-specific (Table S6).

*Replogle K562 sc-CRISPRi (L5c).* From the genome-scale CRISPRi pseudo-bulk (11,258 perturbations, 585 non-targeting controls, gemgroup-Z; `anndata` backed mode, Ensembl identifiers mapped to symbols with `mygene`) we take the TF's own perturbation row, baseline-correct against the non-targeting-control mean (`np.nan_to_num` to neutralise gemgroup-Z infinities from constant-variance genes), and test whether the specific DoRothEA target set is shifted down: mean target Z, one-sided Mann–Whitney U, Fisher odds ratio on bottom-quartile genes, and rank among all 332 candidate programs (Table S7). SOX10's locus is absent from the K562 gene space (the TF is not expressed in myeloid K562); CEBPB and GATA2 show on-target knockdown yet their target programs are not co-down-regulated. Two K562-internal positives (MYC rank 19/332, BCL11A rank 29/332) show that the test detects reactions present in that line, and the in-context erythroid master GATA1 fails the same test (rank 187/332) despite strong on-target knockdown, which bounds how far a regulon-response test can be read even in context (Table S8).

**Supplementary Text S3. Cell–cell communication, cohort coverage and detail.** *(Results, cell–cell communication rewiring; Fig. 8, Fig. S2, Table S10.)*

*Cohort coverage and time resolution.* Of 117 curated high-confidence mouse ligand–receptor pairs, 46 passed the minimum-fraction gate across the two remodelling cohorts: GSE225948 (2 d and 14 d) contributed 44 pairs and 83 pair–transition records, 61 of them significant, and GSE174574 (24 h) contributed 2 further pairs and 3 records, 2 significant. GSE197731 extends the layer to 24 h and 48 h: its wild-type arm contributed 108 records (80 significant; 59 at 24 h with 38 significant, 49 at 48 h with 42 significant), and the GSE174574 24 h arm contributed 3 records (2 significant).

*Cross-cohort agreement at 24 h.* Comparing the two 24 h cohorts at the pair level gives a Jaccard of 0.00 (GSE174574: 2 significant pairs, Egfr→Egfr and Thbs2→Cd47; GSE197731 wild type: 38 significant pairs), which is expected given the power asymmetry by construction. The comparison is therefore assessed at pathway and cell-type resolution: 1 of the 2 cohort-1 pathways (Thrombospondin; the other is EGF) is recovered among the 14 pathways implicated at 24 h in GSE197731 wild type (pathway Jaccard = 0.067), and Pericyte→Pericyte is present in both significant sets (2 pairs versus 25). Both are shown in Fig. S2.

*The 48 h node.* GSE197731's 48 h arm (42 significant pairs) is the only sub-acute point between 24 h and 2 d and is dominated by the same chemokine, complement, ECM and cytokine axes.

*Genotype effect (secondary, not used for any claim).* At 24 h the wild-type arm shows 38 significant pairs and the Prdx1-knockout arm 45; 30 (79 %) are shared, 8 are wild-type-specific and 15 knockout-specific. The knockout-specific pairs (Cx3cl1→Cx3cr1, Ccl5→Ccr5, Vegfa→Kdr, Mif→Cd74) point to oxidative-stress-dependent rewiring of the microglial/endothelial axis, consistent with the antioxidant role of Peroxiredoxin-1.

*Sign reversals between 2 d and 14 d.* For several cross-time-consistent pairs the sign reverses: Thbs1→Cd47 strengthens at 2 d (+2.62) and weakens by 14 d (−3.19), Cxcl2→Cxcr2 moves from +1.74 to −4.11, and Cxcl12→Cxcr4 from −0.87 to +3.54, tracing the transition from subacute immune recruitment to repair and remodelling (Table S10).

**Supplementary Text S4. Extended methods detail.** *(Methods: data sources; gene-regulatory network construction; public TF-perturbation re-analysis.)*

*Pre-processing.* Count matrices were loaded and processed with library-size normalisation (×10⁴) followed by log1p, under a fixed environment (numpy 2.2.6 / scipy 1.15.3 / pandas 2.3.3; `environment.yml` in the code archive). Cell-type composition was retained per cell for composition correction, and every cohort was processed under an identical protocol.

*Permutation test and multiplicity control.* For each transition we permute the time labels (`n_perm` = 200, seed = 2) and recompute ΔW to build a per-edge null; the per-edge two-sided p-value is p_e = (1 + #{perm : |ΔW_null,e| ≥ |ΔW_obs,e|}) / (n_perm + 1). We chose n_perm = 200 as a balance between cost and the minimum attainable p-value (0.005); in the archived run on a single CPU core with the expression cache preloaded, all four transitions of the stitched axis completed in 495 s (≈ 2 min per transition). Because the smallest attainable p is far above the threshold needed for per-edge control, edge-level multiplicity correction is not usable at this design and the inferential statistics are the edge-set tests described under Methods (replicate-level re-estimation). The permutation pooled-FDR standardises each edge's |ΔW| by its null standard deviation, pools null z-scores across edges and permutations, and computes q-values without depending on p-resolution; it is reported for the archived cell-level run only.

*SigCom LINCS query.* The `database` parameter was passed as the string library name; for each TF we submitted its human DoRothEA target program (up to 500 targets).

*Replogle parsing.* Variant identifiers (Ensembl) were mapped to gene symbols with `mygene` (querymany, species = human); for each TF we (i) extracted its own perturbation row(s); (ii) computed the non-targeting-control baseline mean with `np.nan_to_num` to neutralise gemgroup-Z infinities; (iii) computed effect = perturbation mean − control mean; and (iv) tested target-gene down-shift with a one-sided Mann–Whitney U (alternative = "less"), Fisher odds ratio on bottom-quartile genes, and rank among all 332 candidate programs.