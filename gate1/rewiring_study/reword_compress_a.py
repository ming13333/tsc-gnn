# -*- coding: utf-8 -*-
"""A 路线改稿后的压缩：只改段内文字，不增删行（行号锚点不漂移）。"""
import re
from pathlib import Path

p = Path("manuscript_bmc_v1.md")
L = p.read_text(encoding="utf-8").split("\n")

NEW = {}
NEW[34] = ("**Reporting conventions.** Claims are labelled by evidential status, set by what the design can carry "
"rather than by what the analysis returned. Findings rest on pre-specified analyses reproducible at the level of "
"independent units — master-regulator-level reproducibility and the independent single-cohort validation. Audit "
"statements report what a control shows an earlier quantity to be attributable to; they carry the same weight as "
"findings and are written in the same voice. Descriptions concern individual edges or cross-cohort transitions whose "
"time and batch effects are not identifiable from the design; they carry no inferential weight. Translational "
"statements (L4 drug reversal, L5 causal support) are hypothesis-generating only. Because per-edge inference does "
"not survive replicate-level testing (next section), the edge counts and ΔW values below describe an edge set and no "
"single edge is presented as established; the matched-prior audit shows that the edge set's excess is not a matter "
"of the prior either, and the edge-set claim is withdrawn there.")

NEW[36] = ("The biological findings rest on a scoping result that fixes what the framework does and does not "
"contribute. We benchmarked the graph readout against a linear baseline under matched inputs: identical "
"perturbation vector *p*, identical training split, identical readout head. The grid crossed 10 random seeds with 5 "
"graph types on the single-gene out-of-distribution task (k-NN, DoRothEA, random, permuted-DoRothEA, 0-hop) and with "
"4 graph types on the combinatorial task, the same set without permuted-DoRothEA, giving 5 × 10 + 4 × 10 = 90 "
"configurations. The graph component added little predictive capacity beyond the linear baseline. It outperformed "
"the baseline significantly in 4 of 90 cases, all four from a single seed on the combinatorial task. It never "
"underperformed significantly, and the remaining 86 cases showed no significant difference (Fig. 2A). A non-linear "
"KernelRidge probe overfit (relative error ≈ −126 %), indicating that any gain would require a trained non-linear "
"readout rather than the fixed graph studied here; whether such a head would recover both accuracy and edge-level "
"interpretability is untested and remains a conjecture. On the external GEARS Perturb-seq benchmark ^8^ the graph "
"readout gave −8.3 % (single) / −4.2 % (double) improvement, both with confidence intervals including zero.")

NEW[40] = ("The measured quantity is a change in Pearson coupling restricted to each prior edge. The statistic is "
"not new: differential correlation on a curated edge list is what differential-correlation methods report ^21^. "
"What the framework adds is the discipline around it: an estimability rule fixed before any value is inspected, a "
"null that resamples at the level of independent sequencing libraries, not cells, a pre-specified evidence "
"hierarchy with a stated boundary at each level, and the corresponding decision to report the statistic "
"descriptively where the design cannot support inference. A linear predictor on the same expression matrix can be "
"more accurate and still cannot produce this output, because its residual is defined per gene rather than per "
"annotated edge; the difference is in what can be reported, not in what can be predicted.")

NEW[43] = ("The scoping result fixes what the framework contributes; the next question is what its edge-level "
"output can carry. Because the permutation null permutes time labels across cells, it treats cells from one animal "
"as independent observations, which overstates the evidence ^22, 23^. We re-estimated the same statistic with the "
"sequencing library as the unit of replication, fixing every decision before inspecting values (Supplementary "
"Table S12).")

NEW[44] = ("**Design and unit of replication.** The cohort supplying the 2 d and 14 d nodes (GSE225948) comprises 18 "
"brain libraries. In the young arm the 2 d comparison is 4 sham versus 4 stroke libraries, each built from four to "
"five pooled hemispheres (GEO records), so the independent unit is the library, not the cell, and the effective "
"sample size is 4 versus 4 rather than the several thousand cells per library. The cohort contains no 14 d sham "
"library, so within it the 2 d versus 14 d contrast cannot separate elapsed time from injury evolution.")

NEW[45] = ("**What survives the change of unit.** The master-regulator ranking is essentially unchanged: sample-level "
"and pooled-cell ΔW rankings — both uncorrected, so that the unit of replication is the only difference — correlate "
"at ρ = 0.937 (sham versus stroke) and ρ = 0.870 (2 d versus 14 d). The TF-level claims therefore do not depend on "
"the cell-level null. At library resolution the regulators with the largest coupling change in the 2 d treatment "
"contrast are immediate-early and inflammatory (Fos, Stat2, Cebpb, Hif1a, Spi1, Ets1, Stat1, Jun), the axis the "
"edge-level descriptions follow. As in Table 1, note a, these ranks are descriptive: a max|ΔW| ranking can be "
"carried by a single edge, and the adjacent types (Stat1/Stat2, Fos/Jun) have overlapping regulons.")

NEW[46] = ("**What does not survive.** With 4 versus 4 libraries the exact permutation has C(8,4) = 70 allocations, so "
"the smallest attainable two-sided p is 2/70 = 0.0286. For the 3,697 estimable edges, no edge reaches q < 0.05 under "
"Benjamini–Hochberg: 965 edges sit at the floor and share p = 0.0286, giving the smallest attainable q = 0.0286 × "
"3,697 / 965 = 0.110 (full p-vector, rejecting at no rank). Per-edge FDR is unattainable at this resolution, not "
"merely unmet. The cell-level analytic test flags 3,682 of the same edges (99.6 %) as significant, quantifying the "
"inflation. No individual edge is claimed; the matched-prior control below shows the floor count itself is not "
"specific to the prior.")

NEW[47] = ("**What the edge set carries, before controls.** Although no single edge is inferential, the edge set "
"shows a large excess over exchangeability: 965 edges reach the permutation floor against 105.6 expected (9.1-fold, "
"exact joint permutation p = 2/70 = 0.029). Because edges sharing a TF or a target cannot vary independently, we "
"obtained the null distribution of that count by treating each of the 70 allocations in turn as the observed one. "
"The mean is fixed at 105.6 by symmetry, but the spread is not: the standard deviation is 157 against the 10.1 that "
"an independence assumption implies (15.5-fold), and the distribution is right-skewed (median 56, next-highest "
"allocation 211). The observed count is the largest of the 70, tied only by the complementary allocation. Applied "
"to the 2 d versus 14 d contrast, also 4 versus 4 libraries, the procedure gives 166 edges against 122.5 expected "
"(1.35-fold), which does not depart from its null (p = 0.26). A large part of the treatment excess is compositional: "
"the four sham libraries are microglia-dominated (2,093–3,293 microglia; 43–99 monocyte-derived cells), whereas the "
"four stroke libraries are dominated by monocyte-derived cells (1,468–2,180; microglia 58–1,324), the expected "
"consequence of post-stroke monocyte infiltration, and any pair of genes whose coupling differs between microglia "
"and monocytes separates the two arms perfectly without any change in regulation. Whether the count is specific to "
"the prior is a separate question, audited next.")

NEW[48] = ("**Within cell types, and against matched priors.** Restricting the estimate to a single annotated cell "
"type removes that compositional route but not the prior-specificity question, and every stratum fails the "
"matched-prior control. Within microglia the raw-count excess is 6.8-fold (3,585 estimable edges; 694 at the floor "
"against 102.4 expected; next-highest 294), but matched random priors average 7.13-fold and 38 of 39 exceed the "
"observed value (empirical p = 0.975): the curated microglial edge set sits at the low end of its own matched null. "
"Under log1p-CPM with 1,000 matched priors it is 2.30-fold against 2.12 ± 0.14 (91 of 1,000 at or above; p = 0.092, "
"ratio 1.09). Across endothelial cells the raw-count excess is 2.5-fold (1,699 edges; 119 versus 48.5; next-highest "
"105), and under log1p-CPM it falls below the random expectation (1.17-fold against 1.26 ± 0.15; ratio 0.93, "
"p = 0.68): on this measure the curated prior does worse than one matched to it on size, source and target "
"detection. Restricting further to EC1 gives 58 edges at the floor against 32.3 expected (1.8-fold, exact "
"p = 0.057), the pre-specified subtype control, which fails. Endothelial cells are also heterogeneous — EC1 is "
"47–68 % of sham but 19–28 % of stroke endothelial cells, with EC2 becoming dominant — so the endothelial number "
"was never localisable to a subtype. No stratum is therefore reported as a prior-specific excess; the microglial "
"and endothelial values are retained in Supplementary Table S13 as audited quantities, because they are what a "
"reader will recompute first.")

NEW[49] = ("**Robustness of the excess, and why robustness is not reassurance.** The stratum excesses are stable "
"across detection thresholds (2.54× to 3.09× for endothelium at 0.5–10 %), across leave-one-library-out designs "
"(endothelium 1.48–2.66-fold, microglia 2.28–7.83-fold) and across symmetric designs removing one sham and one "
"stroke library, with EC1 between 1.06× and 2.07× and never reaching the design floor (Supplementary Table S13). "
"Stability of this kind is what a technical offset predicts, since an offset driven by library depth and cell-state "
"mix does not depend on the threshold or on which single library is removed. The quantity that does discriminate "
"is the sign distribution of the floor edges: ΔW > 0 for 97 % of them on raw counts, 80 % under log1p-CPM, and "
"58 % once depth is matched, a monotone collapse towards the 50 % expected of genuine bidirectional rewiring. "
"Within microglia the same ratio is 99 % on raw counts and 85 % under log1p-CPM, and removing the library with the "
"fewest microglia raises the raw excess to 7.83-fold rather than lowering it, the behaviour of a composition-driven "
"offset rather than of a coupling change within a fixed microglial state.")

NEW[50] = ("**Consequence for the rest of the paper.** Three statements follow. First, no edge-set-level excess is "
"claimed, at any stratum; the supportable claim at this resolution is a master-regulator-level ranking plus the "
"audit in the next section, and every edge-level value below describes a member of an audited edge set. Second, the "
"treatment-versus-time asymmetry does not survive: on raw counts the treatment excess exceeds the time excess "
"sevenfold (9.1× versus 1.35×), but under the same log1p-CPM normalisation and matched-prior control the two "
"residuals are the same size (ratios 1.16 and 1.13; next section). Third, the second stroke node is not an "
"independent replication: applied to the only other within-cohort 4 versus 4 contrast, sham 2 d versus stroke 14 d, "
"the same raw-count procedure yields 747 edges at the floor against 107 expected (7.0-fold; p = 0.086), sharing the "
"depth asymmetry while confounding elapsed time with injury evolution.")

NEW[52] = ("**The control the excess was missing.** Matched random priors replace each edge's target with a gene "
"drawn from the same bin of minimum endpoint detection rate (seven bins spanning 1 % to 75 %), keeping the TF and "
"its out-degree and excluding self-pairs and pairs already used in the same set, so every random prior has the same "
"number of estimable edges, the identical expected floor count 2E/70, and a directly comparable fold excess. A "
"second control keeps the curated target sets and each TF's out-degree and only re-pairs sources with targets, "
"asking whether the TF–target assignment rather than the co-expression structure of the curated targets carries "
"whatever excess survives.")

NEW[54] = ("**The mechanism is sequencing-depth asymmetry, and a depth-only contrast reproduces the effect.** The arms "
"differ systematically in library depth: median counts per cell are 638, 486, 361 and 321 in the four sham "
"libraries and 989, 571, 1,034 and 925 in the four stroke libraries. A Pearson correlation computed on counts is "
"attenuated by sampling noise, more strongly in the shallower library of a pair, so ΔW acquires a positive offset "
"for every gene pair; among the floor edges ΔW > 0 for 97 %. To show this offset is sufficient rather than merely "
"contributory, we built a contrast whose arms are biologically balanced and differ only in depth: within each arm "
"we kept two sham and two stroke libraries, thinned the two deepest of each arm to 300 counts per cell by binomial "
"sampling, and left the two shallowest unchanged. The shallow and deep arms each contain two sham and two stroke "
"libraries, so no injury contrast exists. This depth-only contrast yields 11.48-fold (987 edges at the floor against "
"86.0 expected), with 94 % of floor edges positive, against 11.40 ± 0.27 for 200 matched priors (p = 0.38, "
"ratio 1.007), larger than the 9.14-fold of the real injury contrast. Depth asymmetry is therefore a sufficient "
"cause, and no biological account is required.")

NEW[55] = ("**After depth is removed, a small prior-specific residual remains, and it is not injury-specific.** Three "
"treatments with different mechanisms — per-cell linear residualisation on log10 total counts, log1p-CPM, and "
"thinning to 300 counts per cell — leave residuals of the same relative size: 4.23-fold against 3.44 ± 0.17 (400 "
"priors, p = 0.005, ratio 1.23); 4.30-fold against 3.70 ± 0.16 (1,000 priors, none at or above the observed value, "
"p = 0.000999, ratio 1.16, z = 3.71); and 2.30-fold against 1.91 ± 0.16 (200 priors, p = 0.015, ratio 1.20). The "
"residual is not attributable to injury. A time contrast between the two stroke nodes, analysed identically, gives "
"1.54-fold against 1.37 ± 0.09 (p = 0.030, ratio 1.13), the same size as the injury contrast's 1.16, and "
"re-pairing sources with targets while keeping the curated target sets gives 4.30 against 3.91 ± 0.17 (p = 0.020, "
"ratio 1.10), recovering 65 % of the residual (0.60 → 0.39): most of it is the co-expression structure of the "
"curated target genes rather than the TF–target assignment. No stratum produces a residual that survives depth "
"correction and exceeds its matched null (microglia p = 0.092, ratio 1.09; endothelium 0.93). What remains is a "
"statement about the internal structure of a curated gene set, not about stroke.")

NEW[56] = ("**The design cannot be rescued by more libraries at feasible cost.** The replicate-level standard error of "
"ΔW across the eight libraries has a median of 0.0189 (0.0181 within sham, 0.0311 within stroke), 1.6 times the "
"0.0117 implied by a cell-level approximation. At 4 versus 4 libraries, Benjamini–Hochberg at 0.05 requires "
"|ΔW| ≥ 0.0824, satisfied by 443 of the 3,697 estimable edges; at 12 versus 12 the requirement falls to 0.0476 and "
"1,249 edges would satisfy it. These are upper bounds on effect sizes that are largely a depth artefact: scaling by "
"the attenuation observed when depth is matched (2.30/9.14 = 0.251), a 12 versus 12 design would yield roughly 43 "
"edges passing correction, which is why we do not propose it as the remedy.")

NEW[57] = ("**What this changes.** The only claims surviving at replicate resolution are the master-regulator "
"ranking (stable to statistical unit, ρ = 0.937 and 0.870; reproducible across cohorts, ρ = 0.48–0.55) and the "
"impossibility of edge-level inference at 4 versus 4 (q_min = 0.110). Everything the edge-set excess appeared to "
"establish is withdrawn; the constructive output is the pair of controls — a matched random prior and a depth-only "
"or depth-matched contrast — which we suggest as prerequisites for any edge-set-level rewiring claim built on a "
"small number of libraries.")

NEW[81] = ("(b) Matched-prior audit. Every edge-set excess reported here was re-estimated against matched random "
"priors that preserve each TF, its out-degree and its target-detection bin, with the same number of estimable edges "
"(Methods; Supplementary Table S14; Fig. 9). On raw counts the curated prior is indistinguishable from them; after "
"depth correction the residual is 1.16–1.23-fold, matched in size by a time contrast and 65 % recovered by "
"shuffling TF–target pairing. No edge-set-level excess is counted as evidence.")

NEW[267] = ("**Matched random priors.** For each real edge the source (TF) and each TF's out-degree were held fixed, "
"and the target was replaced by a gene drawn from the same bin of minimum endpoint detection rate across the eight "
"libraries (bins at 0.02, 0.05, 0.1, 0.2, 0.35, 0.5 and 0.75 on the per-gene minimum over libraries), excluding "
"self-pairs and pairs already used in the same random set. A random set therefore has the same number of estimable "
"edges as the curated set, the same expected floor count 2E/70 and the same target-detection profile. Sets were "
"drawn with seed 2026: 400 for raw counts, 400 for depth residualisation, 1,000 for log1p-CPM, and 200 for the time "
"contrast, the pairing-shuffle control and both depth-matched designs. Empirical p = (1 + #{random > observed})/"
"(1 + n); the ≥ convention gives 0.101 for microglia and 0.730 for endothelium and changes no conclusion.")

NEW[270] = ("**Depth matching.** Cells were thinned by binomial sampling (`default_rng(777)`) to 300 counts per cell, "
"and the normalised matrix was rebuilt from the thinned counts. The edge set was locked **before** thinning, using "
"detection rates computed on the original counts, so that thinning changes the data and not the gene set. In the "
"fully matched design all eight libraries were thinned (median depth 300 in every library). In the depth-only "
"contrast the two deepest libraries of each arm were thinned and the two shallowest left unchanged, so each arm "
"contains two sham and two stroke libraries and the arms differ only in depth (median depth 300 in the shallow arm; "
"361, 321, 571 and 925 in the deep arm). Because thinning removes variance, some locked edges become non-estimable: "
"the estimable count is 2,164 in the fully matched design and 3,009 in the depth-only contrast, against 3,697 on "
"the original counts, so only the observed-to-random ratio is compared across designs.")

wc = lambda s: len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.]*", s))
before = after = 0
for n, txt in NEW.items():
    old = L[n - 1]
    assert old.strip(), n
    b, a = wc(old), wc(txt)
    before += b; after += a
    print("L%-4d %4d -> %4d  (%+d)" % (n, b, a, a - b))
    L[n - 1] = txt
p.write_text("\n".join(L), encoding="utf-8")
print("edits %d lines | words %d -> %d (%+d)" % (len(NEW), before, after, after - before))
