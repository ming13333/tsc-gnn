# -*- coding: utf-8 -*-
"""A 路线改稿执行脚本（2026-12-14）。全或全不：任何一步失败都不写盘。"""
import sys
from pathlib import Path

RAW = Path(r"C:/D/workbuddy/科研/虚拟敲除") / "gate1/rewiring_study"
MS = RAW / "manuscript_bmc_v1.md"
DRY = "--dry" in sys.argv

lines = MS.read_text(encoding="utf-8").split("\n")
orig_n = len(lines)
fails = []

TITLE = ("# What a four-versus-four single-cell design can and cannot certify about edge-level "
         "regulatory rewiring: matched-prior and sequencing-depth controls on a fixed-prior "
         "coupling framework")

ABS_RES = ("**Results.** ΔW is a differential Pearson correlation restricted to prior edges: a descriptive "
           "decomposition of co-expression change, not inferred causal rewiring; the prior determines which "
           "couplings are annotated, not their value. Applied to mouse ischaemic stroke (three stitched cohorts, "
           "24 h to 14 d, plus an independent validation cohort), master-regulator rankings reproduce across "
           "cohorts (Spearman ρ = 0.48–0.55) and in the independent dataset (ρ = 0.48). Two negative results bound "
           "the method. A fixed graph with a linear readout confers no stable predictive advantage over a matched "
           "linear baseline (4 of 90 configurations, all from one seed's combinatorial split). With four libraries "
           "per arm the smallest attainable permutation p is 2/70, so per-edge FDR is unattainable and no edge is "
           "claimed. The 9.1-fold edge-set excess is not specific: 400 matched random priors that preserve each TF, "
           "its out-degree and target detection reproduce it (9.23 ± 0.22, p = 0.66), and a biologically balanced "
           "contrast differing only in sequencing depth produces a larger one (11.5-fold). Depth matching leaves a "
           "1.20-fold residual (p = 0.015) that a time contrast matches (1.13-fold) and shuffling TF–target pairing "
           "recovers 65 % of, so it is not injury-specific.")

ABS_CON = ("**Conclusions.** External evidence is graded accordingly: cross-species structural conservation and "
           "module co-activation in human stroke blood, drug-reversal hypotheses that do not exceed chance "
           "(p ≈ 0.33), and program-level directional support that is context-gated. No edge-level inference, "
           "rewiring map or therapeutic target is claimed. Edge-set permutation excess reflects the prior's target "
           "set and sequencing-depth asymmetry, not regulatory rewiring; we provide the two controls — a matched "
           "random prior and a depth-only contrast — that any edge-set claim should pass first.")

L47 = ("**What the edge set carries, before controls.** Although no single edge is inferential, the edge set shows a "
       "large excess over exchangeability: 965 edges reach the permutation floor against 105.6 expected (9.1-fold, "
       "exact joint permutation p = 2/70 = 0.029). The p value attached to that count tests label exchangeability "
       "only; it cannot test whether the prior edge set is special, because any edge set of the same size and the "
       "same endpoint-detection structure is scored by the same statistic and would be counted the same way. The "
       "next section audits it. Because edges sharing a TF or a target gene cannot vary independently, we obtained "
       "the null distribution of that count by treating each of the 70 allocations in turn as the observed one. The "
       "mean is fixed at 105.6 by symmetry, but the spread is not: the standard deviation is 157 against the 10.1 "
       "that an independence assumption implies (15.5-fold), and the distribution is right-skewed (median 56, 90th "
       "percentile 165). The observed count is the largest of the 70, tied only by the complementary allocation; "
       "the next-highest yields 211. The same procedure applied to the 2 d versus 14 d contrast, which also has 4 "
       "versus 4 libraries, gives 166 edges against 122.5 expected (1.35-fold), which does not depart from its null "
       "(p = 0.26 over the 70 allocations). A large part of the treatment excess is compositional. The four sham "
       "libraries are microglia-dominated (2,093–3,293 microglia; 43–99 monocyte-derived cells), whereas the four "
       "stroke libraries are dominated by monocyte-derived cells (1,468–2,180; microglia 58–1,324) — the expected "
       "consequence of post-stroke monocyte infiltration. Any pair of genes whose coupling differs between "
       "microglia and monocytes will separate the two arms perfectly, without any change in regulation.")

L48 = ("**Within cell types, and against matched priors.** Restricting the estimate to a single annotated cell type "
       "removes that compositional route, but not the prior-specificity question, and every stratum fails the "
       "matched-prior control. Within microglia the raw-count excess is 6.8-fold (3,585 estimable edges; 694 at the "
       "floor against 102.4 expected; next-highest allocation 294), but matched random priors average 7.13-fold and "
       "38 of 39 exceed the observed value (empirical p = 0.975): the curated microglial edge set sits at the low "
       "end of its own matched null. Under log1p-CPM with 1,000 matched priors the microglial excess is 2.30-fold "
       "against 2.12 ± 0.14, with 91 of 1,000 at or above the observed value (p = 0.092, ratio 1.09). Across "
       "endothelial cells as a whole the raw-count excess is 2.5-fold (1,699 edges; 119 versus 48.5; next-highest "
       "105), and under log1p-CPM it falls below the random expectation (1.17-fold against 1.26 ± 0.15; 682 of "
       "1,000 at or above the observed value; ratio 0.93, p = 0.68) — in this stratum the curated prior does worse "
       "than a prior matched to it on size, source and target detection. Restricting further to EC1 gives 58 edges "
       "at the floor against 32.3 expected (1.8-fold, exact p = 0.057), which was the pre-specified subtype control "
       "and fails. Endothelial cells are also internally heterogeneous: the subtype dominating the sham libraries "
       "(EC1, 47–68 % of endothelial cells) is a minority in stroke (19–28 %), where EC2, present at 1–30 cells per "
       "sham library, becomes dominant, so the endothelial number was never localisable to a subtype. We therefore "
       "report no stratum as a prior-specific excess. The microglial and endothelial values are retained in "
       "Supplementary Table S13 as audited quantities, because they are what a reader will recompute first.")

L49 = ("**Robustness of the excess, and why robustness is not reassurance.** Sweeping the detection threshold leaves "
       "the endothelial excess in a narrow band (2.54×, 2.45×, 3.09×, 2.76× and 2.95× at 0.5, 1, 2, 5 and 10 %), so "
       "the 1 % convention is not a tuned optimum; over the same sweep EC1 stays between 1.74× and 2.07× without "
       "reaching the design floor, and the microglial excess rises monotonically from 6.07× to 21.11× as the "
       "threshold tightens (Supplementary Table S13). Dropping any single library leaves the endothelial excess "
       "between 1.48- and 2.66-fold and the microglial between 2.28- and 7.83-fold; in the 16 symmetric "
       "leave-one-out designs, each removing one sham and one stroke library at identical resolution, the "
       "microglial excess is 2.24–4.40-fold (median 2.71) and the endothelial 1.24–2.06-fold (median 1.54), with "
       "six of the 16 below 1.5, and EC1 is 1.06–2.03-fold (median 1.28) with eleven of the 16 below 1.5. "
       "Stability of this kind is what a technical offset predicts: an offset driven by library depth and cell-state "
       "mix does not depend on the detection threshold or on which single library is removed. The quantity that does "
       "discriminate is the sign distribution of the floor edges. ΔW > 0 for 97 % of them on raw counts, 80 % under "
       "log1p-CPM, and 58 % once depth is matched by downsampling — a monotone collapse towards the 50 % expected of "
       "genuine bidirectional rewiring. Within microglia the same ratio is 99 % on raw counts and 85 % under "
       "log1p-CPM; the state mix in that stratum also shifts with injury (stroke libraries contain 58–1,324 "
       "microglia against 2,093–3,293 in sham), and removing the library with the fewest microglia raises the raw "
       "excess to 7.83-fold rather than lowering it, which is the behaviour of a composition-driven offset rather "
       "than of a coupling change within a fixed microglial state.")

L50 = ("**Consequence for the rest of the paper.** Three statements follow. First, no edge-set-level excess is "
       "claimed, at any stratum; the supportable claim at this resolution is a master-regulator-level ranking plus "
       "the audit in the next section, and every edge-level value below describes a member of an audited edge set. "
       "Second, the treatment-versus-time asymmetry that this analysis initially appears to establish does not "
       "survive: on raw counts the treatment excess exceeds the time excess sevenfold (9.1× versus 1.35×), but "
       "under the same log1p-CPM normalisation and matched-prior control the time contrast gives 1.54-fold against "
       "1.37 ± 0.09 (p = 0.030, ratio 1.13) while the treatment contrast gives 4.30-fold against 3.70 ± 0.16 "
       "(ratio 1.16) — the two residuals are the same size, and within microglia the time contrast is 0.99-fold. "
       "Third, the second stroke node does not provide the independent replication it appears to: applied to the "
       "only other within-cohort 4 versus 4 contrast, sham 2 d versus stroke 14 d, the same raw-count procedure "
       "yields 747 edges at the floor against 107 expected (7.0-fold; 7.8-fold within microglia and 1.5-fold across "
       "endothelium, p = 0.086), and that contrast shares the depth asymmetry of the treatment contrast while "
       "additionally confounding elapsed time with injury evolution.")

NEW_RESULTS = """### Matched-prior and depth controls: what the edge-set excess measures
**The control the excess was missing.** The p value attached to the 965-edge count tests whether the two arms' labels are exchangeable, and it cannot test whether the prior edge set is special, because any edge set of the same size and the same endpoint-detection structure is scored by the same statistic and counted the same way. We therefore built matched random priors. Each real edge keeps its TF and its out-degree, and its target is replaced by a gene drawn from the same bin of minimum endpoint detection rate (seven bins spanning 1 % to 75 %), excluding self-pairs and pairs already used in the same random set; every random prior therefore has the same number of estimable edges as the curated one, the expected floor count 2E/70 is identical, and the fold excess is directly comparable. A second control keeps the curated target sets and each TF's out-degree and only re-pairs sources with targets, which asks whether the TF–target assignment itself, rather than the co-expression structure of the curated targets, carries whatever excess survives.
**On raw counts the curated prior is indistinguishable from matched random priors.** Across 400 matched priors the excess is 9.23 ± 0.22 (2.5–97.5 %: 8.79–9.68) against the observed 9.14-fold; 264 of the 400 lie at or above the observed value (empirical p = 0.66, observed/mean = 0.99). On this scale the curated prior is an average member of its own matched null, and the 9.1-fold excess — the quantity on which any edge-set-level claim would rest — is a property of the estimate and the design rather than of the prior.
**The mechanism is sequencing-depth asymmetry, and a depth-only contrast reproduces the effect.** The two arms differ systematically in library depth: median counts per cell are 638, 486, 361 and 321 in the four sham libraries and 989, 571, 1,034 and 925 in the four stroke libraries. A Pearson correlation computed on counts is attenuated by sampling noise, and the attenuation is stronger in the shallower library of a pair, so ΔW acquires a positive offset for every gene pair; among the floor edges ΔW > 0 for 97 %. To show that this offset is sufficient rather than merely contributory, we built a contrast in which the arms are biologically balanced and differ only in depth: within each arm we retained two sham and two stroke libraries, thinned the two deepest libraries of each arm to 300 counts per cell by binomial sampling, and left the two shallowest unchanged. The shallow and deep arms then each contain two sham and two stroke libraries, so no injury contrast exists, and the only difference between them is depth. This depth-only contrast yields an excess of 11.48-fold (987 edges at the floor against 86.0 expected), with 94 % of floor edges positive, against 11.40 ± 0.27 for 200 matched priors (p = 0.38, ratio 1.007) — larger than the 9.14-fold of the real injury contrast. Depth asymmetry is therefore a sufficient cause of the effect, and no biological account is required.
**After depth is removed, a small prior-specific residual remains, and it is not injury-specific.** Three treatments with different mechanisms — per-cell linear residualisation on log10 total counts, log1p-CPM, and thinning to a common depth of 300 counts per cell — leave residuals of the same relative size: 4.23-fold against 3.44 ± 0.17 (400 priors, p = 0.005, ratio 1.23); 4.30-fold against 3.70 ± 0.16 (1,000 priors, none at or above the observed value, p = 0.000999, ratio 1.16, z = 3.71); and 2.30-fold against 1.91 ± 0.16 (200 priors, p = 0.015, ratio 1.20). The sign distribution follows the same correction: 97 % of floor edges positive on raw counts, 80 % under log1p-CPM, 58 % once depth is matched. Three further controls show that this residual is not attributable to injury. A time contrast between the two stroke nodes, analysed identically, gives 1.54-fold against 1.37 ± 0.09 (p = 0.030, ratio 1.13) and 42 % positivity, the same relative size as the injury contrast's 1.16. Re-pairing sources with targets while keeping the curated target sets gives 4.30 against 3.91 ± 0.17 (p = 0.020, ratio 1.10) and recovers 65 % of the residual (0.60 → 0.39), so most of it is the co-expression structure of the curated target genes rather than the TF–target assignment. And no stratum produces a residual that both survives depth correction and exceeds its matched null (microglia p = 0.092, ratio 1.09 under log1p-CPM; endothelium ratio 0.93). What remains is a statement about the internal structure of a curated gene set, not about stroke.
**The design cannot be rescued by more libraries at feasible cost.** The replicate-level standard error of ΔW across the eight libraries has a median of 0.0189 (0.0181 within sham, 0.0311 within stroke), 1.6 times the 0.0117 that a cell-level approximation implies — the origin of the inflation documented above. At 4 versus 4 libraries, Benjamini–Hochberg at 0.05 requires |ΔW| ≥ 0.0824, satisfied by 443 of the 3,697 estimable edges on the observed effect sizes; at 12 versus 12 the requirement falls to 0.0476 and 1,249 edges would satisfy it. Those are upper bounds computed on effect sizes that are largely a depth artefact: scaling by the attenuation observed when depth is matched (2.30/9.14 = 0.251), a 12 versus 12 design would yield roughly 43 edges passing correction. A twelve-library-per-arm replication is therefore unlikely to convert this estimate into an edge-level map, which is why we do not propose it as the remedy.
**What this changes.** Two claims survive at replicate resolution and neither is an edge-set claim: the master-regulator ranking is stable to the choice of statistical unit (ρ = 0.937 and 0.870) and reproduces across cohorts (ρ = 0.48–0.55), and edge-level inference is unattainable at 4 versus 4 (q_min = 0.110). Everything the edge-set excess appeared to establish is withdrawn, including both cell-class strata. The constructive output is the pair of controls — a matched random prior that holds size, source, out-degree and target detection fixed, and a depth-only or depth-matched contrast that separates sequencing asymmetry from biology — which we suggest as prerequisites for any edge-set-level rewiring claim built on a small number of libraries."""

L62 = ("| **L0 Design identifiability** | Which contrasts does the design actually identify? | Treatment contrasts within one "
       "cohort (sham vs stroke) at 2 d, inside a single cell class, at the level of master-regulator ranking. The "
       "edge-set excess these contrasts produce is audited in the matched-prior section and is not counted as "
       "support. | **Temporal progression, and any edge-set-level excess as evidence of rewiring.** The axis is "
       "stitched from cohorts with different designs and the cohort supplying 2 d and 14 d contains no 14 d sham, so "
       "time and injury evolution are not separable there. At library resolution the raw-count treatment excess "
       "(9.1×; 6.8× within microglia; 2.5× within endothelium) is reproduced by 400 matched random priors "
       "(9.23 ± 0.22, p = 0.66) and exceeded by a biologically balanced contrast that differs only in sequencing "
       "depth (11.5×); after depth correction the treatment and time residuals are the same size (1.16× and 1.13×). "
       "The string sham→24 h→2 d→14 d is not a measured trajectory. | **Boundary** |")

L63 = ("| **L1 Technical reproducibility** | Are the derived quantities stable across cohorts and across independent "
       "units? | TF-level ranking: ρ = 0.48–0.55 across cohorts (p < 1 × 10⁻¹⁵), ρ = 0.48 across the replicate "
       "libraries of an independent single-cohort dataset, and invariance to the statistical unit (sample- vs "
       "cell-level ΔW, ρ = 0.937 / 0.870). | **Edge-level reproducibility.** Jaccard = 0.000 and ΔW ρ = +0.007 "
       "across replicate libraries; no edge-level p survives a replicate-level null. This level also does not "
       "license the phrase “three biological replicates” for GSE225948, which is 4 vs 4 libraries built from pooled "
       "hemispheres. Nor is the edge-set excess prior-specific (9.23 ± 0.22 for 400 matched random priors, "
       "p = 0.66), and the reproducibility of the ranking is not evidence of biology: a degree-preserving random "
       "graph reaches ρ = 0.555 in the sensitivity grid. | Supported at TF level; **not** at edge level |")

L178 = "### Edge instability and edge-set excess: what each is evidence of"

ADD179 = (" The audit adds the complementary result at the level of the edge set: the excess over the "
          "label-permutation null is not evidence of rewiring either, because it is reproduced by matched random "
          "priors and by depth asymmetry alone. Edge-level instability and edge-set-level excess are thus two "
          "different failure modes, and only the master-regulator level survives both.")

ADD180 = (" The same audit constrains this reading. A ranking driven by a stable technical factor would also reproduce "
          "across replicates, and in our own sensitivity grid a degree-preserving random graph — carrying no "
          "biological information — reproduced the reference TF ranking at ρ = 0.555, above TRRUST and comparable "
          "to CollecTRI. Program-level stability is therefore a property of the estimator and of the prior's "
          "target-set structure that must be established before it is read as network degeneracy, redundancy or "
          "attractor dynamics.")

L187 = ("**Time axis and identifiability.** The longitudinal axis is stitched across three cohorts (GSE174574, "
        "GSE197731 and GSE225948). The resulting axis is non-uniformly sampled (the 3–7 d window is absent, and the "
        "48 h node is only available in GSE197731) and carries a batch×time confound. Two of the four transitions "
        "(24 h→2 d and sham→14 d) are stitched across cohorts, so in those transitions the time effect and the batch "
        "effect are not separately identifiable; 64 of the 91 significant edges (70.3 %) in the integrated analysis "
        "arise from these two unidentifiable transitions, including four of the seven edges originally highlighted. "
        "Accordingly, we (i) relegate all conclusions from cross-cohort transitions to exploratory status, and (ii) "
        "re-derive the main rewiring result in a single-cohort dataset with three biological replicates per time "
        "point (GSE332910; see Results). Discrete ΔW between stitched segments is not a continuous rate, and "
        "cross-cohort edge-level comparison is limited by differing gene spaces (6,897 / 8,736 / 7,041 genes). The "
        "cohort supplying the 2 d and 14 d nodes also contains no 14 d sham library at either age, so within it the "
        "2 d→14 d contrast confounds elapsed time with the evolution of injury; at library resolution that contrast "
        "yields a 1.35-fold edge-set excess indistinguishable from its null (p = 0.26). The 9.1-fold excess of the "
        "2 d treatment contrast is not a comparator for it: that excess is reproduced by matched random priors "
        "(p = 0.66) and exceeded by a depth-only contrast (11.5-fold), and once depth is corrected the two contrasts "
        "leave residuals of the same relative size (1.16 and 1.13). The asymmetric design therefore cannot be "
        "presented as evidence of injury-specific rewiring on either route, identifiability or prior specificity. "
        "Finally, with four strata examined the multiplicity-corrected level required (0.05/4) lies below the "
        "design's resolution floor of 2/70 = 0.029, so no stratum-level edge-set p can be corrected significant in "
        "this design at all; that arithmetic, not the size of any observed excess, is why no stratum is reported.")

NEW_LIMIT = """**Matched-prior audit: scope and limits.** The audit is a re-analysis of one cohort (GSE225948, four versus four libraries), with one prior (DoRothEA A+B) and one detection rule (1 %); its fold values are specific to that design, and what generalises is the control logic rather than the numbers. Four limits apply. (i) The matched prior preserves each TF, its out-degree and the target detection profile, but not the co-expression structure of the curated target set; that is why a residual survives depth correction, and the pairing-shuffle control attributes about two thirds of it to that structure. (ii) Depth matching by thinning removes depth at the cost of data, and the edge set must be locked before thinning because detection rates computed on thinned counts would shrink it (3,697 locked edges → 2,164 estimable in the fully matched design, 3,009 in the depth-only contrast); the depth-matched fold is therefore not comparable to the raw-count fold in absolute terms, only as an observed-to-random ratio. (iii) The residual p values (0.005, 0.000999, 0.0149, 0.020 and 0.030) come from separate control families and are not corrected across them; we use them to bound the size of an effect, not to establish a significant one. (iv) The audit tests prior specificity and depth confounding, not every route by which an edge set can appear non-null — ambient RNA, cell-state composition within a class, and doublet structure are not separately controlled here, and each would act in the same direction, so a residual of the size we report should be treated as an upper bound on any biological component."""

L204 = ("A fixed causal graph read out by a linear decoder does not beat a matched linear baseline at prediction, and the "
        "edge-set-level excess that such a framework reports is not evidence of rewiring. Both boundaries are where "
        "the work starts. Master-regulator rankings are stable across cohorts, across replicate libraries and across "
        "the choice of statistical unit (ρ = 0.48–0.55 across cohorts; ρ = 0.937 between library-level and "
        "cell-level rankings), and they are the only quantity in this study that survives replicate-level testing — "
        "with the caveat that a degree-preserving random graph reproduces them almost as well. The edge-set excess "
        "that survives a label-permutation null (9.1-fold on raw counts) is reproduced by 400 detection-matched "
        "random priors (p = 0.66) and exceeded by a contrast in which the two arms are biologically balanced and "
        "differ only in sequencing depth (11.5-fold); after depth correction the residual is 1.16–1.23-fold, is "
        "matched in size by a time contrast (1.13-fold) and is 65 % recovered by shuffling TF–target pairing. We "
        "therefore report no edge-set-level rewiring claim, no stratum-level excess, and no individual edge. External "
        "support is graded and stops at program level, where it remains context-gated. Where most of this literature "
        "reports what a network method recovers, this work reports what the data can and cannot certify about the "
        "edges such a method prints, and supplies the two controls that decide it.")

NEW_METHODS = """### Matched-prior, normalisation and depth-matching controls
**Matched random priors.** For each real edge the source (TF) and each TF's out-degree were held fixed, and the target was replaced by a gene drawn from the same bin of minimum endpoint detection rate across the eight libraries (bins at 0.02, 0.05, 0.1, 0.2, 0.35, 0.5 and 0.75, applied to the per-gene minimum over libraries), excluding self-pairs and pairs already used in the same random set. A random set therefore has exactly the number of estimable edges of the curated set, the same expected floor count 2E/70 and the same target-detection profile, so the fold excess and the observed-to-random ratio are directly comparable across sets. Sets were drawn with seed 2026: 400 for raw counts, 400 for depth residualisation, 1,000 for log1p-CPM, and 200 for the time contrast, the pairing-shuffle control and both depth-matched designs. Empirical p = (1 + #{random ≥ observed})/(1 + n); both the ≥ and the strict > conventions are reported in Supplementary Table S14 and give the same conclusions.
**Pairing-shuffle control.** Target sets and each TF's out-degree were held fixed and source–target assignment was permuted within the set, so the curated target genes and their co-expression structure are preserved while TF–target pairing is not.
**Normalisation variants.** (i) Raw counts, without library-size normalisation and without log transformation; (ii) per-cell linear residualisation of each endpoint on log10 total counts within library; (iii) log1p(counts / total counts × 10⁴). Detection rates were always computed on raw counts, because residualised values are negative for roughly half the entries and a `> 0` test is not defined on them.
**Depth matching.** Cells were thinned by binomial sampling (`default_rng(777)`) to a target whole-transcriptome depth of 300 counts per cell, and the normalised matrix was rebuilt from the thinned counts. The edge set was locked **before** thinning, using detection rates computed on the original counts, so that thinning changes the data and not the gene set. In the fully matched design all eight libraries were thinned, giving a median depth of 300 in every library. In the depth-only contrast the two deepest libraries of each arm were thinned and the two shallowest were left unchanged, so each arm contains two sham and two stroke libraries and the arms differ only in depth (median depth 300 in the shallow arm; 361, 321, 571 and 925 in the deep arm). Because thinning removes variance, some locked edges become non-estimable in a library and are dropped: the estimable edge count is 2,164 in the fully matched design and 3,009 in the depth-only contrast, against 3,697 for the same rule on the original counts, so only the observed-to-random ratio is compared across designs.
**Arithmetic precision.** The Pearson sufficient statistics were accumulated in float64 (n·Σxy − Σx·Σy is a difference of large numbers, and float32 can corrupt the correlation). The audit uses the same eight libraries and the same 1 % estimability rule as the replicate-level re-estimation, so the two are directly comparable; reproduction commands and expected run times are given in the analysis report archived with the code."""

FIG9 = ("**Figure 9. Matched-prior and depth audit of the edge-set excess.** (A–C) Distribution of the edge-set excess "
        "(fold over the joint permutation null) across matched random priors — priors that preserve each TF and its "
        "out-degree and draw targets from the same minimum-detection-rate bin, with the same number of estimable "
        "edges — for the 2 d sham versus 2 d stroke contrast under raw counts (A, 400 priors), per-cell depth "
        "residualisation (B, 400) and log1p-CPM (C, 1,000); the vertical line marks the curated DoRothEA prior. "
        "(D) Specificity ladder: ratio of the curated prior's excess to the matched-random mean for each contrast, "
        "normalisation, control and stratum; a value of 1.0 means no specific excess. (E) Depth-only contrast: the "
        "two arms each contain two sham and two stroke libraries and differ only in sequencing depth, and its excess "
        "exceeds that of the real injury contrast. Random-set sizes, empirical p values and the sign fractions are "
        "given in Supplementary Table S14.")

NOTE_B = ("(b) Matched-prior audit. Every edge-set excess reported in this paper was re-estimated against matched random "
          "priors that preserve each TF and its out-degree and draw targets from the same minimum-detection-rate bin, "
          "with the same number of estimable edges (Methods; Supplementary Table S14; Fig. 9). On raw counts the "
          "curated prior is indistinguishable from these priors; after depth correction the residual is "
          "1.16–1.23-fold under three independent treatments, is matched in size by a time contrast, and is 65 % "
          "recovered by shuffling TF–target pairing. No edge-set-level excess is counted as evidence anywhere in "
          "this paper.")


def rep_line(idx, guard, new):
    s = lines[idx - 1]
    if not s.startswith(guard):
        fails.append("L%d 前缀不符：%r" % (idx, s[:50]))
        return
    lines[idx - 1] = new


def rep_sub(idx, old, new):
    s = lines[idx - 1]
    n = s.count(old)
    if n != 1:
        fails.append("L%d 子串出现 %d 次：%r" % (idx, n, old[:60]))
        return
    lines[idx - 1] = s.replace(old, new)


def rep_tail(idx, tail, extra):
    s = lines[idx - 1]
    if not s.rstrip().endswith(tail):
        fails.append("L%d 结尾不符：%r" % (idx, s[-60:]))
        return
    lines[idx - 1] = s.rstrip() + extra


rep_line(1, "# Decomposing TF", TITLE)
rep_line(15, "**Results.**", ABS_RES)
rep_line(17, "**Conclusions.**", ABS_CON)

rep_sub(26, "The framework is evaluated along an evidence ladder",
        "A matched-prior audit (Results; Fig. 9) then asks a question the ladder does not: whether the "
        "edge-set-level excess that such frameworks report is specific to the curated prior at all, or is reproduced "
        "by any edge set of the same size and detection structure. The framework is evaluated along an evidence "
        "ladder")

rep_sub(27,
        "The central methodological contribution is that fixed causal graphs do not necessarily improve perturbation "
        "prediction accuracy, yet they substantially improve the interpretability of temporal regulatory remodelling — "
        "an honest boundary that, we argue, serves the field better than another incrementally more accurate predictor.",
        "The central methodological contribution is twofold: fixed causal graphs do not necessarily improve "
        "perturbation prediction accuracy, and the edge-set-level statistics that interpretability-oriented "
        "frameworks report require a matched-prior control before they can be read as rewiring. Both are boundaries "
        "rather than capabilities, and we argue they serve the field better than another incrementally more accurate "
        "predictor.")

rep_sub(34,
        "Findings are statements that rest on a pre-specified analysis which is reproducible at the level of "
        "independent units — master-regulator-level reproducibility, the edge-set-level excess described below, and "
        "the independent single-cohort validation.",
        "Findings are statements that rest on a pre-specified analysis which is reproducible at the level of "
        "independent units — master-regulator-level reproducibility and the independent single-cohort validation. "
        "Audit statements report what a control analysis shows an earlier quantity to be attributable to; they carry "
        "the same weight as findings and are written in the same voice.")
rep_tail(34, "no single edge is presented as established.",
         " The matched-prior audit below shows that the edge set's excess is not a property of the prior either, so "
         "the edge-set claim that the replicate-level analysis initially appears to license is withdrawn there.")

rep_tail(46, "No individual edge is claimed anywhere in this paper.",
         " The matched-prior control below shows that the floor count itself, on which any edge-set claim would "
         "rest, is not specific to the prior.")

rep_line(47, "**What the edge set carries.", L47)
rep_line(48, "**Within cell types.", L48)
rep_line(49, "**Robustness of the excess.", L49)
rep_line(50, "**Consequence for the rest of the paper.", L50)

rep_sub(53, "not a measured trajectory.",
        "not a measured trajectory. The edges selected by the pooled cell-level screen carry no inferential weight "
        "for a second reason: the cell-level test flags 3,682 of the same 3,697 edges (99.6 %) as significant, and "
        "the matched-prior audit below shows that edge-set-level excess at this depth asymmetry is not specific to "
        "the prior.")

rep_line(62, "| **L0 Design identifiability**", L62)
rep_line(63, "| **L1 Technical reproducibility**", L63)

rep_sub(168,
        "Third, we report the reproducibility structure of the estimate itself (edge level not reproducible, "
        "master-regulator level reproducible), which to our knowledge has not been reported for this type of analysis.",
        "Third, we report the reproducibility structure of the estimate itself (edge level not reproducible, "
        "master-regulator level reproducible), which to our knowledge has not been reported for this type of "
        "analysis. Fourth, and more consequentially, we show that the edge-set-level permutation excess that this "
        "class of analysis reports can be reproduced in full by a detection-matched random prior and by "
        "sequencing-depth asymmetry alone, so such an excess is not evidence of rewiring unless it survives those "
        "two controls.")
rep_sub(170, "We do not claim that the graph formulation removes it.",
        "We do not claim that the graph formulation removes it. The same caution extends to the edge-set level: a "
        "differential-correlation estimator applied to a curated edge list will report an excess over a "
        "label-permutation null whenever the two arms differ in sequencing depth or in the co-expression structure of "
        "the curated target set, and neither is a property of TF–target regulation. We therefore recommend the "
        "matched-prior and depth-matched contrasts reported here as standard controls for any edge-set-level "
        "rewiring claim.")

rep_line(178, "### Edge instability", L178)
rep_tail(179, "and we make no edge-level causal claim here.", ADD179)
rep_tail(180, "an implication that a purely predictive model reporting a single accuracy score cannot surface.",
         ADD180)

rep_line(187, "**Time axis and identifiability.**", L187)
rep_line(204, "A fixed causal graph read out", L204)
rep_sub(300, "Supplementary Tables S1–S13", "Supplementary Tables S1–S14")
rep_tail(300, "Further information is available from the corresponding author on reasonable request.",
         " The matched-prior fold distributions underlying Figure 9 and Supplementary Table S14 are provided as "
         "Additional file 5.")

if fails:
    print("失败 %d 项，未写盘：" % len(fails))
    for f in fails:
        print("  ", f)
    sys.exit(1)

# ---- 插入（索引会漂移，故全部放到最后，按文本定位）----
note_a = next(i for i, l in enumerate(lines, 1) if l.startswith("(a) TF-level ranking."))
lines[note_a:note_a] = ["", NOTE_B]

cal = next(i for i, l in enumerate(lines, 1) if l.startswith("**Calibration of the edge-level test.**"))
lines[cal - 1:cal - 1] = NEW_LIMIT.split("\n") + [""]

m = next(i for i, l in enumerate(lines, 1) if l.startswith("### Cell–cell communication remodelling"))
lines[m - 1:m - 1] = NEW_METHODS.split("\n") + [""]

t = next(i for i, l in enumerate(lines, 1) if l.startswith("### Temporal coupling contrasts"))
lines[t - 1:t - 1] = NEW_RESULTS.split("\n") + [""]

lines.append("")
lines.append(FIG9)

out = "\n".join(lines)
print("行数 %d → %d" % (orig_n, len(lines)))
if DRY:
    print("[dry] 未写盘")
else:
    MS.write_text(out, encoding="utf-8")
    print("已写", MS)
