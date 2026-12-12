"""去 AI 痕迹：定向改写 + 套语削减 + 引用错位修正。

每一处替换都断言 (a) 原文唯一命中，(b) 数字多重集不变（防止改写时丢数字）。
"""
import re, sys, os, collections

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "manuscript_r2_v1.md")
s = open(P, encoding="utf-8").read()
orig = s

NUM = re.compile(r"\d+(?:[.,]\d+)*")
PAIRS = []


def add(old, new):
    PAIRS.append((old, new))


# ---------- 1. 引用错位修正（Kim 应为 #39，#41 是 Stolt） ----------
add("Cohort 3, GSE197731 ^41^ (Kim et al.", "Cohort 3, GSE197731 ^39^ (Kim et al.")

# ---------- 2. 套语削减：删 therefore（保留确表因果的少数） ----------
DEL = [
    "The gap we identify is therefore not a shortage",
    "We therefore separate two uses of GNNs",
    "the graph therefore does not, in this implementation, yield higher accuracy",
    "We therefore re-estimated the same statistic",
    "will therefore separate the two arms perfectly",
    "We therefore report EC1 as the primary",
    "and therefore makes the comparison like-for-like",
    "and we therefore report it as directionally concordant",
    "We therefore apply a detection-rate filter",
    "We therefore describe the SOX10–myelin link",
    "We therefore interpret the L3 result",
    "and is therefore uninformative rather than negative",
    "we therefore assess cross-cohort consistency at pathway",
    "The prior axis therefore supports the stability",
    "We therefore do not claim to have discovered this axis",
    "It is therefore not a competitor to network inference",
    "We therefore claim neither superior accuracy",
    "We therefore treat TSC-GNN as a virtual-perturbation framework",
    "The framework therefore makes no claim to predict",
    "The excess measured within these compartments therefore retains",
    "that value is therefore not used as evidence",
    "and are therefore merged as",
    "We therefore assess cross-cohort 24 h consistency",
    "Raw and corrected values are therefore reported side by side",
    "We therefore verified the choice empirically",
    "We therefore constructed explicit null transitions",
    "We therefore report three controls",
    "we therefore report mean|ΔW| and a size-matched comparison",
]
for a in DEL:
    add(a, a.replace(" therefore", ""))

add("per-edge FDR is therefore unattainable, not merely unmet",
    "per-edge FDR is unattainable, not simply unmet")
add("are therefore not merely non-significant under one parameter choice",
    "are not simply non-significant under one parameter choice")
add("We therefore (i) relegate all conclusions",
    "Accordingly, we (i) relegate all conclusions")

# ---------- 3. 破折号插入语改写 ----------
add("Which TF→target connections strengthen or weaken across the stroke time course — edge-level rewiring — is central",
    "Which TF→target connections strengthen or weaken across the stroke time course, the quantity we call edge-level rewiring, is central")
add("can generate edge-level rewiring summaries — how each TF→target coupling changes across a biological transition — only if",
    "can generate edge-level rewiring summaries, that is, how each TF→target coupling changes across a biological transition, only if")
add("Under the current implementation — a fixed causal graph with a linear readout — the graph component added limited predictive capacity beyond the linear baseline",
    "Under the current implementation, a fixed causal graph with a linear readout, the graph component added little predictive capacity beyond the linear baseline")
add("This operation is not new in kind — differential correlation on a curated edge list is what differential-correlation methods report ^51^ — and we therefore do not claim the statistic as a methodological advance.",
    "This operation is not new in kind: differential correlation on a curated edge list is what differential-correlation methods report ^51^. We do not claim the statistic as a methodological advance.")
add("where EC2 — essentially absent in sham (1–30 cells) — becomes dominant",
    "where EC2, essentially absent in sham at 1–30 cells, becomes dominant")
add("the leading TFs are haematopoietic, endothelial and immune — Klf4, Klf2, Fli1, Spi1, Ikzf1, Erg, Maf/Mafb, Relb, Ets1, Cebpd and Irf8 —",
    "the leading TFs are haematopoietic, endothelial and immune: Klf4, Klf2, Fli1, Spi1, Ikzf1, Erg, Maf/Mafb, Relb, Ets1, Cebpd and Irf8.")
add("We use the phrase only in this restricted sense — directional support for a program from an external perturbation of the TF itself —",
    "We use the phrase only in this restricted sense, meaning directional support for a program from an external perturbation of the TF itself,")

# ---------- 4. 摘要：拆长句、去插入语 ----------
add("and then states, level by level, what the resulting numbers do and do not establish.",
    "For each level of the resulting ladder it states what the numbers establish and what they do not.")
add("restricted to prior edges — a descriptive decomposition of co-expression change, not an inferred causal rewiring; the prior determines",
    "restricted to prior edges: a descriptive decomposition of co-expression change, not an inferred causal rewiring. The prior determines")
add("Second, individual edges do not reproduce: across replicate libraries the edge-level Jaccard is 0.000 and ΔW correlates at ρ = +0.007, and at replicate resolution (four sequencing libraries per arm, each pooling four to five hemispheres) the smallest attainable permutation p is 2/70 = 0.029, so per-edge FDR cannot reach 0.05 for an edge set of this size; a cell-level analytic test, by contrast, flags 99.5 % of the same edges as significant.",
    "Second, individual edges do not reproduce. Across replicate libraries the edge-level Jaccard is 0.000 and ΔW correlates at ρ = +0.007. At replicate resolution, with four sequencing libraries per arm and each library pooling four to five hemispheres, the smallest attainable permutation p is 2/70 = 0.029, so per-edge FDR cannot reach 0.05 for an edge set of this size; a cell-level analytic test flags 99.5 % of the same edges as significant.")

# ---------- 5. 长句拆分（Results 首段） ----------
add("We benchmarked the graph readout against a linear baseline under matched inputs (identical perturbation vector *p*, identical training split, identical readout head) across 10 random seeds × 5 graph types (k-NN, DoRothEA, random, permuted-DoRothEA, 0-hop) on the single-gene out-of-distribution task, and 4 graph types (k-NN, DoRothEA, random, 0-hop; permuted-DoRothEA was not evaluated here) on the combinatorial task, giving 5 × 10 + 4 × 10 = 90 configurations.",
    "We benchmarked the graph readout against a linear baseline under matched inputs: identical perturbation vector *p*, identical training split, identical readout head. The grid crossed 10 random seeds with 5 graph types on the single-gene out-of-distribution task (k-NN, DoRothEA, random, permuted-DoRothEA, 0-hop) and with 4 graph types on the combinatorial task, the same set without permuted-DoRothEA, giving 5 × 10 + 4 × 10 = 90 configurations.")
add("it significantly outperformed the baseline in only 4 of 90 cases (all four from a single seed on the combinatorial task), never significantly underperformed it, and showed no significant difference in the remaining 86 cases (Fig. 2A).",
    "It outperformed the baseline significantly in 4 of 90 cases, all four from a single seed on the combinatorial task. It never underperformed significantly, and the remaining 86 cases showed no significant difference (Fig. 2A).")

# ---------- 6. 段落整段改写（模板味最重的五处） ----------
add("The program recovered in this dataset is an inflammatory–vascular–hypoxic axis rather than the myelin/oligodendrocyte axis, and this holds in both configurations. Among regulons of comparable size the leading TFs are haematopoietic, endothelial and immune — Klf4, Klf2, Fli1, Spi1, Ikzf1, Erg, Maf/Mafb, Relb, Ets1, Cebpd and Irf8 — and the largest single-edge changes in the pooled configuration are Klf4→Thbd (sham→14 d, ΔW = +0.332), Klf2→Nos3 (7 d→14 d, ΔW = −0.245) and Erg→Nos3 (sham→14 d, ΔW = −0.215), all endothelial or haematopoietic targets. This axis converges with the independent estimable edges in the discovery cohorts (Cebpb→Il1b, Erg→Dock9/Sptbn1, Gata2→Tcf12, Epas1→Slc7a5) and with the L3 and L5a evidence reported above (CEBPB→neuroinflammation OR = 16.5; GATA2 OR = 4.6; Cebpb rank 149/404), so the two datasets support the same conclusion by different routes. One specific node is directionally concordant across both datasets and two different transitions: Epas1→Slc7a5 (EPAS1 = HIF-2α) is significant in the discovery cohorts' sham→14 d transition (ΔW = +0.17, q = 0.025) and carries the same positive sign in the independent dataset's 24 h→7 d transition (ΔW = +0.134). It does not reach significance there, and we therefore report it as directionally concordant rather than replicated.",
    "The program recovered in this dataset is an inflammatory–vascular–hypoxic axis, not the myelin/oligodendrocyte axis, and this holds in both configurations. Among regulons of comparable size the leading TFs are haematopoietic, endothelial and immune: Klf4, Klf2, Fli1, Spi1, Ikzf1, Erg, Maf/Mafb, Relb, Ets1, Cebpd and Irf8. The largest single-edge changes in the pooled configuration are Klf4→Thbd (sham→14 d, ΔW = +0.332), Klf2→Nos3 (7 d→14 d, ΔW = −0.245) and Erg→Nos3 (sham→14 d, ΔW = −0.215), all endothelial or haematopoietic targets. This axis converges with the independently estimable edges of the discovery cohorts (Cebpb→Il1b, Erg→Dock9/Sptbn1, Gata2→Tcf12, Epas1→Slc7a5) and with the L3 and L5a evidence (CEBPB→neuroinflammation OR = 16.5; GATA2 OR = 4.6; Cebpb rank 149/404). One node is directionally concordant across both datasets and two different transitions: Epas1→Slc7a5 (EPAS1 = HIF-2α) is significant in the discovery cohorts' sham→14 d transition (ΔW = +0.17, q = 0.025) and carries the same sign in the independent dataset's 24 h→7 d transition (ΔW = +0.134). It does not reach significance there, so we call it directionally concordant, not replicated.")

add("Three findings follow. **(1) Convergent context-gating:** two orthogonal resources (LINCS, Replogle) independently fail to give TF-specific, brain-relevant support, whereas native-lineage KO does, excluding the trivial explanation that target programs are recoverable from any perturbation. **(2) Mimicry ≠ regulon response:** GATA2's OE signature is the 3rd-strongest mimicker yet its exact targets do not move under K562 CRISPRi (rank 139/332, p = 0.18); only the membership-resolved test adjudicates, and it is null off-context. **(3) Calibrated power:** K562-internal positives (MYC rank 19/332, BCL11A 29/332) prove the null is not a pipeline artefact, while even in-context GATA1 shows no coherent DoRothEA-regulon down-shift, bounding how strongly any module-level test can be read. The gradient matches what an interpretable-structure framework predicts: the graph encodes context-specific regulatory hypotheses, not a transferable predictor (Fig. 6).",
    "Two orthogonal resources, LINCS and Replogle, independently fail to give TF-specific, brain-relevant support, whereas native-lineage knockout does. That rules out the trivial explanation that target programs are recoverable from any perturbation. Mimicry and regulon response also part company: GATA2's overexpression signature is the 3rd-strongest mimicker, yet its exact targets do not move under K562 CRISPRi (rank 139/332, p = 0.18), so only the membership-resolved test adjudicates, and it is null off-context. Power in the K562 screen is calibrated, with MYC (rank 19/332) and BCL11A (29/332) both recovered, which rules out a pipeline artefact; even in-context GATA1 shows no coherent DoRothEA-regulon down-shift. That gradient is what a structure-based framework predicts, because the graph encodes context-specific regulatory hypotheses rather than a transferable predictor (Fig. 6).")

add("Because the rewiring estimate depends on three choices that are not fixed by the data — the transcription-factor prior, the composition correction, and the numerical parameters — we recomputed ΔW over a grid of 21 configurations in the single-cohort dataset (GSE332910). The grid varies the prior (DoRothEA confidence tiers A / A+B / A+B+C / A+B+C+D; CollecTRI; TRRUST; and a degree-preserving random graph as a negative control), the composition correction (global PC regression with 0, 5, 10, 20, 30 and 50 components; a per-timepoint PC regression that removes the leakage described above; and within-cell-type stratification), and the parameters (cells per time point 1,000 / 2,000 / 4,000; permutations 200 / 500; state-affinity quantile 0.25 / 0.5 / none; detection threshold 0 / 0.1 / 1 / 5 %). Two of these axes are not marginal perturbations: the three external priors share only 5–6 % of their edges with the DoRothEA prior used here (Jaccard 0.051–0.062), so the prior axis replaces the great majority of tested edges.",
    "Three choices are not fixed by the data: the transcription-factor prior, the composition correction and the numerical parameters. We recomputed ΔW over a grid of 21 configurations in the single-cohort dataset (GSE332910). The prior axis spans DoRothEA confidence tiers A, A+B, A+B+C and A+B+C+D, CollecTRI, TRRUST and a degree-preserving random graph used as a negative control. The correction axis spans global PC regression with 0, 5, 10, 20, 30 and 50 components, a per-timepoint PC regression that removes the leakage described above, and within-cell-type stratification. The remaining axes are cells per time point (1,000 / 2,000 / 4,000), permutations (200 / 500), state-affinity quantile (0.25 / 0.5 / none) and detection threshold (0 / 0.1 / 1 / 5 %). Two of these axes are not marginal perturbations: the three external priors share only 5–6 % of their edges with the DoRothEA prior used here (Jaccard 0.051–0.062), so the prior axis replaces the great majority of tested edges.")

add("The distinction is one of task rather than of performance: those methods infer a network from the data or learn a perturbation-response map, whereas TSC-GNN takes the network as a fixed, literature-curated input and estimates how each existing coupling changes between two conditions. It is therefore not a competitor to network inference but a downstream, interpretability-oriented analysis that can in principle be applied to the output of any of them. Two consequences should be stated plainly. First, ΔW is itself a differential-correlation estimator restricted to prior edges, so the reproducibility structure we report — individual edges unstable, aggregated programs stable — is expected to be shared by any differential-correlation rewiring estimator applied at these sample sizes, and we do not claim that the graph formulation removes it; what the fixed graph adds is the interpretable decomposition onto named TF→target pairs and the ability to aggregate them into programs. Second, we did not run a head-to-head benchmark against these tools on the rewiring task, because they do not produce a directly comparable quantity (a per-edge coupling change between two time points), and we report no quantitative interpretability metric. We therefore claim neither superior accuracy nor a measured interpretability advantage over simpler workflows; the framework's contribution is the integration of the rewiring estimate with the cell–cell communication layer and the evidence ladder, together with the explicit reporting of the reproducibility structure.",
    "The distinction is one of task, not of performance. Those methods infer a network from the data or learn a perturbation-response map; TSC-GNN takes the network as a fixed, literature-curated input and estimates how each existing coupling changes between two conditions. It is not a competitor to network inference but a downstream, interpretability-oriented analysis that could be applied to the output of any of them. Two consequences follow. First, ΔW is itself a differential-correlation estimator restricted to prior edges, so the reproducibility structure we report, with individual edges unstable and aggregated programs stable, should be shared by any differential-correlation rewiring estimator applied at these sample sizes. We do not claim that the graph formulation removes it. What the fixed graph adds is the interpretable decomposition onto named TF→target pairs and the ability to aggregate them into programs. Second, we did not run a head-to-head benchmark against these tools on the rewiring task, because they do not produce a directly comparable quantity, namely a per-edge coupling change between two time points, and we report no quantitative interpretability metric. We claim neither superior accuracy nor a measured interpretability advantage over simpler workflows. The contribution is the integration of the rewiring estimate with the cell–cell communication layer and the evidence ladder, together with explicit reporting of the reproducibility structure.")

add("so a TF such as Sox10 controls its myelin targets through a distributed, redundant interaction set rather than a single invariant edge",
    "so a TF such as Sox10, which is required for terminal differentiation of myelin-forming oligodendrocytes ^41^, controls and buffers its myelin targets through a distributed, redundant interaction set rather than a single invariant edge")
add("The recovered program is therefore buffered by network architecture rather than pinned to individual edges — an implication that a purely predictive model, reporting a single accuracy number, cannot surface.",
    "Network architecture thus buffers the recovered program rather than pinning it to individual edges, an implication that a purely predictive model reporting a single accuracy score cannot surface.")

# ---------- 7. 结论段 ----------
add("A fixed causal graph read out by a linear decoder does not beat a matched linear baseline at prediction; that boundary is where the work starts rather than where it ends. What the framework supplies is a decomposition that can be annotated and falsified: master-regulator rankings that are stable across cohorts, across replicate libraries and across the choice of statistical unit (ρ = 0.48–0.55 across cohorts; ρ = 0.961 between library-level and cell-level rankings); an explicit statement of what the edge-level statistic can carry at replicate resolution, which is an edge-set-level excess within a cell type (3.3-fold within EC1, 9.8-fold within microglia) and never an individual edge; and a graded account of external support that stops at program level and remains context-gated. The negative results — no predictive advantage, no edge-level reproducibility, and drug enrichment at chance — are reported with the same specificity as the positive ones, and we treat that pairing as the contribution: where most of this literature reports what a network method recovers, this work reports what the data can and cannot certify about the edges such a method prints. The ladder (L0–L5) makes that report legible, because each level names a conclusion it does not support.",
    "A fixed causal graph read out by a linear decoder does not beat a matched linear baseline at prediction. That boundary is where the work starts, not where it ends. The framework supplies a decomposition that can be annotated and falsified. Master-regulator rankings are stable across cohorts, across replicate libraries and across the choice of statistical unit (ρ = 0.48–0.55 across cohorts; ρ = 0.961 between library-level and cell-level rankings). The edge-level statistic carries an edge-set-level excess within a cell type, 3.3-fold within EC1 and 9.8-fold within microglia, and never an individual edge. External support is graded and stops at program level, where it remains context-gated. We report the negative results, namely no predictive advantage, no edge-level reproducibility and drug enrichment at chance, with the same specificity as the positive ones. Where most of this literature reports what a network method recovers, this work reports what the data can and cannot certify about the edges such a method prints. The ladder (L0–L5) makes that report legible, because each level names a conclusion it does not support.")

# ---------- 应用 ----------
fail = 0
for old, new in PAIRS:
    n = s.count(old)
    if n != 1:
        print(f"  [SKIP n={n}] {old[:70]}")
        fail += 1
        continue
    a = collections.Counter(NUM.findall(old))
    b = collections.Counter(NUM.findall(new))
    if a != b:
        print(f"  [NUM DIFF] {old[:60]} :: -{a-b} +{b-a}")
        fail += 1
        continue
    s = s.replace(old, new)

print(f"\n应用 {len(PAIRS)-fail}/{len(PAIRS)} 处，跳过 {fail} 处")
open(P, "w", encoding="utf-8").write(s)
print("字数", len(orig.split()), "->", len(s.split()))
