# Supplementary Materials for: Recovering Temporal Regulatory Rewiring: An Interpretable Graph-Based Virtual Perturbation Framework Applied to Ischemic Stroke

**Contents.** Tables S1–S11; Supplementary Text S1–S4; Supplementary Figures S1–S2.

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

The three focal stroke TFs rank far below the in-context positives (139–304/332). Among K562 master TFs the regulon-response test recovers a significant down-shift for MYC (rank 19/332, MWU p = 3.1 × 10⁻³) and BCL11A (29/332, p = 7.5 × 10⁻³); even canonical K562 erythroid master GATA1 shows strong on-target knockdown (self-Z −0.54) yet no coherent DoRothEA-regulon down-shift (mean Z +0.27, rank 187/332), showing generic regulons only partially track TF activity even in-context (see Table S8).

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

## Supplementary Text

**Supplementary Text S1. Cross-species enrichment detail (related to 3.5a–b).**

Three links were significantly conserved (Table S2): SOX10 → human myelin/oligodendrocyte overlapping PLP1, MBP, MAG, MPZ, PMP22 (major myelin structural proteins) plus GJC2 (oligodendrocyte gap junction) and PDGFRA (oligodendrocyte-precursor marker); the mouse top rewired TF projects precisely onto the human myelin-regeneration program, linking to Sox10→Plp1 (3.3). CEBPB → human neuroinflammation overlapping IL1B, IL6, TNF, CCL3, CCL5, NOS2, PTGS2, STAT3. GATA2 → neuroinflammation overlapping TLR2, TLR4, NFKB1, NFKBIA and CCL/CXCL chemokines: the TLR/NF-κB innate-immune module. Non-significant / expected-negative results are reported honestly: AR/ERG/NR2F2/PAX5/RUNX3/SOX9 showed no tissue-specific enrichment (emp. p = 0.29–0.65); SOX2/E2F1/GATA3 are too broadly targeting to show single-tissue enrichment (biologically expected).

**Supplementary Text S2. L5 cross-dataset and modality detail (related to 3.7a–c).**

Cross-dataset specificity (L5a). The Sox10 program is specifically down only where Sox10 is perturbed (rank 46 in GSE269122 vs 278 in GSE273163); the Cebpb program is down in both (oligodendrocyte maturation and inflammatory programs are co-regulated) but most down where Cebpb itself is perturbed. SigCom LINCS (L5b) detail. For each focal TF we submit its human DoRothEA target program (up-gene query, ≤500 targets) to the SigCom LINCS `l1000_xpr` and `l1000_oe` libraries, recording the percentile rank of the TF's own perturbation signature as a reverser (KD) or mimicker (OE) and its self-vs-cross specificity (Table S6). Replogle K562 (L5c) detail. From the genome-scale CRISPRi pseudo-bulk (11,258 perturbations, 585 NTCs, gemgroup-Z; `anndata` backed mode, Ensembl→symbol via `mygene`) we take the TF's own perturbation row, baseline-correct against the NTC mean (`np.nan_to_num` to neutralise gemgroup-Z ∞ from constant-variance genes), and test whether the specific DoRothEA target set is shifted down: mean target Z, one-sided Mann–Whitney U, Fisher OR on bottom-quartile genes, and rank among all 332 candidate programs. SOX10's locus is absent from the K562 gene space (the TF is not expressed in myeloid K562); CEBPB and GATA2 confirm on-target knockdown yet their target programs are not co-down-regulated (Table S7).

**Supplementary Text S3. Cell–cell communication detail (related to 3.9).**

Cohort coverage and time resolution. Of 117 curated high-confidence mouse LR pairs, 46 passed MIN_FRAC gating across the two remodelling cohorts (GSE225948 at 2 d / 14 d contributed 44 pairs and 83 LR–transition records, 61 significant; GSE174574 at 24 h contributed 2 further pairs and 3 records, 2 significant). GSE197731 extends the layer to 24 h and 48 h: its WT arm contributed 108 records (80 significant; 59 at 24 h with 38 significant, 49 at 48 h with 42 significant), and GSE174574 (24 h, WT) contributed 3 records (2 significant). Comparing the two 24 h cohorts at the LR-pair level gives a Jaccard of 0.00 (GSE174574: 2 significant LR pairs, Egfr→Egfr and Thbs2→Cd47; GSE197731_WT: 38 significant LR pairs) — expected by construction, assessed instead at pathway and cell-type resolution where Thrombospondin signalling and Pericyte→Pericyte communication converge. At the pathway level, 1 of the 2 cohort-1 24 h pathways (Thrombospondin; the other EGF) is recovered among the 14 pathways implicated by GSE197731_WT 24 h (pathway Jaccard = 0.067); at the sender→receiver level, Pericyte→Pericyte is present in both cohorts' 24 h significant sets (cohort 1: 2 pairs; cohort 3: 25). 48 h as a new intermediate node. GSE197731's 48 h arm (42 significant LR pairs) is the only sub-acute point between 24 h and 2 d, dominated by the same chemokine/complement/ECM/cytokine axes. Prdx1-KO genotype effect (secondary). At 24 h, WT shows 38 significant LR pairs and KO 45; 30 (79 %) are shared, 8 WT-specific and 15 KO-specific; KO-specific pairs (e.g. Cx3cl1→Cx3cr1, Ccl5→Ccr5, Vegfa→Kdr, Mif→Cd74) point to oxidative-stress-dependent rewiring of the microglial/endothelial axis, consistent with Prdx1's antioxidant role. Temporal dynamics. For several consistent pairs the sign reverses between 2 d and 14 d: Thbs1→Cd47 strengthens at 2 d (+2.62) but weakens by 14 d (−3.19); Cxcl2→Cxcr2 shifts +1.74 → −4.11; Cxcl12→Cxcr4 −0.87 → +3.54, tracing the transition from subacute immune recruitment to repair/remodelling.

**Supplementary Text S4. Extended methods detail (related to 2.1, 2.3, 2.7).**

Pre-processing. Count matrices were loaded and processed with library-size normalization (×(10⁴)) followed by log1p, in a fixed conda environment (`bbb_gnn`; numpy 2.2.6 / scipy 1.15.3 / pandas 2.3.3). Cell-type composition was retained per cell for composition correction; each cohort was processed under an identical protocol.

Permutation test and multiple testing (2.3). For each transition we permute the time labels (n_perm = 200, seed = 2) and recompute ΔW to build a null per edge; the per-edge two-sided p-value is p_e = (1 + #{perm: |ΔWⁿᵘˡˡ_e| ≥ |ΔWᵒᵇˢ_e|})/(n_perm+1). We choose n_perm = 200 as a balance between computational cost (≈25 min per transition on a single CPU) and the minimum achievable p-value (0.005), adequate for typical edge counts (≤36 significant edges per transition). For datasets with substantially more tested edges, we recommend increasing n_perm or switching to the analytical approximation (2.9). The permutation pooled-FDR standardizes each edge's |ΔW| by its null standard deviation, pools null z-scores across edges and permutations, and computes q-values without depending on p-resolution.

SigCom LINCS query (2.7). The `database` parameter was passed as the string library name; for each TF we submitted its human DoRothEA target program (up to 500 targets). Replogle parsing (2.7). var IDs (Ensembl) were mapped to gene symbols via `mygene` (querymany, species = human); for each TF we (i) extracted its own perturbation row(s); (ii) computed NTC baseline-mean with `np.nan_to_num` to neutralise gemgroup-Z infs; (iii) computed effect = perturbation mean − NTC mean; (iv) tested target-gene down-shift with Mann–Whitney U (one-sided, alternative = "less"), Fisher OR on bottom-quartile, and rank among all 332 candidate programs.

## Supplementary Figures

![Figure S1](figures/figureS1_pc_correction.png)
**Supplementary Figure S1.** PC composition correction: raw vs corrected ΔW for all significant edges.
![Figure S2](figures/figureS2.png)
**Supplementary Figure S2.** 24 h / 48 h cell–cell communication in GSE197731 (WT) and cross-cohort 24 h consistency. (A) Heatmap of log₂(ipsilateral/contralateral) communication score for the 38 significant 24 h WT ligand–receptor pairs. (B) Pathway-level convergence between the two 24 h cohorts (GSE174574 vs GSE197731_WT): 2 vs 14 pathways, 1 shared (Thrombospondin; pathway Jaccard = 0.067). (C) Sender→receiver cell-type convergence: 2 vs 25 significant cell-type pairs, 1 shared (Pericyte→Pericyte). Panels B/C show that cross-cohort agreement is meaningful at the pathway/cell-type resolution even though the LR-pair Jaccard is 0.00 (power asymmetry).
