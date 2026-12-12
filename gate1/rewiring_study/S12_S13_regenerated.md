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
