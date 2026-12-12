# Supplementary Tables S12–S13 — Replicate-level re-estimation (GSE225948)

**数据集**：GSE225948 脑样本，年轻组（8–10 周）。2 d 比较 = 4 个 sham 库 vs 4 个 stroke 库；每个库由 4–5 个半球混池后建库，故独立单位=库。
**规则**：全部规则在看结果前固定（见仓库 `w2_sample_level/FROZEN_RULES.md` 与 `w3_ec_robustness/W3_FROZEN_RULES.md`）。
**统计**：逐库 Pearson r → artanh → 组内等权均值 → ΔW_z = mean(stroke) − mean(sham)；库标签精确置换（C(8,4)=70，含观测，双侧）；p 分辨率下限 2/70 = 0.0286。BH 一并报告但在此设计下不可能达到 0.05。

---

**Table S12. Edge-set-level summary of the replicate-level re-estimation.**

| Comparison | Estimable edges | Edges at permutation floor | Expected under exchangeability | Excess | Binomial p | BH q < 0.05 | Cell-level analytic q < 0.05 (comparator) | ρ, library-level vs cell-level ΔW ranking |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| 2 d sham vs 2 d stroke | 2,416 | 788 | 69.0 | 11.42× | ≈0 | 0 | 2,405 (99.5 %) | 0.961 |
| 2 d stroke vs 14 d stroke | 2,805 | 154 | 80.1 | 1.92× | 5.9×10⁻¹⁴ | 0 | 2,776 (99.0 %) | 0.888 |

*Notes.* The cell-level analytic test (two-sample Fisher-z on pooled cells) is reported only to quantify how far a cell-level null inflates evidence; it is not used for inference. With 2,416 tests and a minimum attainable p of 0.0286, Benjamini–Hochberg would require a smallest p of ≈2×10⁻⁵ to return any q < 0.05, which the design cannot produce. Full per-edge output, including r per library, ΔW_z and ΔW_r, is provided as `W2_edges_sham2d_vs_stroke2d.csv` and its 2 d/14 d counterpart in the analysis archive.

**Table S13. Composition-held strata, detection-threshold sweep and leave-one-library-out stability.**

*(A) Strata at the 1 % detection threshold*

| Stratum | Libraries with ≥50 cells | Estimable edges | At floor | Expected | Excess | Binomial p |
|---|---|---:|---:|---:|---:|---|
| All cells (mixed) | 8/8 | 2,416 | 788 | 69.0 | 11.42× | ≈0 |
| Endothelium, all subtypes | 8/8 | 1,337 | 234 | 38.2 | 6.13× | 4.0×10⁻¹⁰⁸ |
| Endothelium, EC1 only | 8/8 | 892 | 83 | 25.5 | 3.26× | 2.4×10⁻²⁰ |
| Endothelium, EC1 + EC4 | 8/8 | 932 | 101 | 26.6 | 3.79× | 1.6×10⁻²⁹ |
| Microglia | 8/8 | 2,225 | 624 | 63.6 | 9.82× | ≈0 |
| Endothelium, EC4 only | 6/8 | — | — | — | not tested | — |
| Monocyte-derived cells | 4/8 | — | — | — | not tested | — |

*(B) Detection-threshold sweep*

| Threshold | Endothelium (all) estimable edges | Excess | EC1 estimable edges | Excess |
|---|---:|---:|---:|---:|
| 0.5 % | 2,507 | 4.57× | 1,264 | 2.77× |
| 1.0 % (main text) | 1,337 | 6.13× | 892 | 3.26× |
| 2.0 % | 698 | 8.32× | 519 | 4.18× |
| 5.0 % | 204 | 11.15× | 154 | 7.27× |
| 10.0 % | 40 (not tested) | — | 34 (not tested) | — |

*(C) Leave-one-library-out*

| Design | Endothelium (all) | EC1 | Microglia |
|---|---|---|---|
| Single library removed (8 runs, 3 vs 4) | 3.07–5.22× | 1.43–4.73× | 3.79–9.41× |
| One library removed per arm (16 runs, 3 vs 3) | 2.29–3.61× (median 2.75) | 1.21–2.71× (median 1.77; 6/16 below 1.5×) | 2.99–5.20× (median 3.49) |

*Notes.* Strata were included only if every participating library contributed ≥ 50 cells; EC4 and monocyte-derived cells fail this rule (monocyte-derived cells number 94–99 per sham library) and are therefore reported as not tested rather than as null. Ranges are ranges, not confidence intervals. The excess in the mixed stratum is partly attributable to a myeloid composition shift between arms (sham libraries: 2,093–3,293 microglia and 94–99 monocyte-derived cells; stroke libraries: 618–1,324 microglia and 1,468–2,180 monocyte-derived cells), which is why the mixed value is not used as evidence for coupling change. Endothelial subtype composition also differs between arms: EC1 constitutes 47–68 % of endothelial cells in sham libraries and 19–28 % in stroke libraries, whereas EC2 (1–30 cells per sham library) becomes dominant in stroke; the EC1-only estimate is therefore reported as the primary composition-held result.
