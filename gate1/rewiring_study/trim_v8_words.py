# -*- coding: utf-8 -*-
"""Surgical word-count trim for manuscript_v8.md.
Goal: reduce the count-excluded-abstract+references portion from 6620 -> <=6000.
Every replacement asserts an exact single match before applying; if any fails,
the script aborts WITHOUT modifying the file.
"""
import io, sys

SRC = "manuscript_v8.md"
text = open(SRC, encoding="utf-8").read()

REPL = [
    # R1 2.3 dedup state-affinity tail (ASCII)
    (" reporting edges at pooled q < 0.05. For each TF we compute a state-affinity vector over a n = 4,000-cell subsample; edges in the top 50 % by |A_aff| are retained as state-conditioned for testing.",
     " reporting edges at pooled q < 0.05."),

    # R2 2.4 R-sentence compress (keep info, fewer words)
    ("Because the environment lacks R, CellChat's scoring was re-implemented in numpy and checked against its published definition ^19^. ",
     "(re-implemented in numpy, verified against the published definition ^19^) "),

    # R3a 3.2 remove redundant framing sentence
    ("We therefore frame this contribution around *recovering* temporal regulatory rewiring, the recovery of edge-level change, rather than around the tool name (TSC-GNN): the framework is the instrument that makes the recovery interpretable, not the message itself.\n",
     ""),

    # R3b 3.2 tail tighten
    ("The graph is necessary not because it makes better predictions, but because it defines *what is interpretable*. The remaining Results demonstrate what this recovery lens reveals.",
     "The graph is necessary because it defines *what is interpretable*; the remaining Results show what this lens reveals."),

    # R4 3.5b trim deconvolution clause (ASCII)
    ("SOX10-module activation in blood is *not* remyelination evidence (3.5a); deconvolution was not performed and the blood, cross-sectional design limits brain-intrinsic inference (Fig. 4).",
     "SOX10-module activation in blood is *not* remyelination evidence, and the cross-sectional, non-deconvolved design limits brain-intrinsic inference (Fig. 4)."),

    # R5 4.2 compress two paragraphs into one
    ("The GEARS benchmark (3.1) and the 90-configuration scoping point to one conclusion: **prediction under a fixed causal graph with a linear readout is a linear problem.** The graph does not expand the readout's hypothesis space because the readout is linear and receives the graph as a fixed, pre-computed embedding identical to that of the linear baseline. The framework therefore makes **no** claim to predict perturbations more accurately than methods using the same input features.\nThis is meaningful because it exposes a trade-off. Accurate prediction needs learned, non-linear, potentially graph-free mappings (foundation models ^12, 13^; deep readout heads on learned graphs ^35^), whereas edge-level interpretation needs a fixed, directed causal graph that decomposes the perturbation onto individual TF→target edges. No single architecture serves both under our constraints. The asymmetry, prediction is linear, interpretation requires a graph, is the central insight of this paper and bears directly on how future perturbation models should be designed.",
     "The GEARS benchmark (3.1) and the 90-configuration scoping show that prediction under a fixed causal graph with a linear readout is a linear problem: the readout is linear and receives the graph as a fixed embedding identical to the linear baseline, so we make **no** claim to predict perturbations more accurately than methods using the same features. This exposes a trade-off — accurate prediction needs learned non-linear, potentially graph-free mappings (foundation models ^12, 13^; deep readout heads ^35^), whereas edge-level interpretation needs a fixed directed causal graph — and the asymmetry (prediction is linear; interpretation requires a graph) is the central insight, bearing directly on future perturbation-model design."),

    # R6 4.4 CellChat para trim
    ("**CellChat temporal resolution.** The communication layer inherits the stitched axis but was sparsely covered at 24 h in the original two-cohort design (GSE174574 yielded only 3 LR records, 2 significant), so no 24 h claim was made and all 22 cross-time-consistent pairs came from 2 d ↔ 14 d. **This gap is closed by GSE197731**, powering both 24 h (38 significant WT pairs) and 48 h (42 pairs); the 24 h window is now supported by two cohorts. Direct LR-pair replication between the two 24 h cohorts is null (Jaccard = 0.00, a power artefact bounded at ≈0.05), so we assess consistency at pathway/cell-type level (Thrombospondin, Pericyte→Pericyte converge; 3.9, Supplementary Fig. S2). The early 24 h inflammatory wave is still richer in GSE197731 than GSE174574, so the two 24 h cohorts are complementary, and 48 h is unique to GSE197731.",
     "**CellChat temporal resolution.** The communication layer inherits the stitched axis but was sparsely covered at 24 h in the original two-cohort design (GSE174574 yielded only 3 LR records, 2 significant), so all 22 cross-time-consistent pairs came from 2 d ↔ 14 d; **this gap is closed by GSE197731**, powering 24 h (38 significant WT pairs) and 48 h (42 pairs). Direct LR-pair replication between the two 24 h cohorts is null (Jaccard = 0.00, a power artefact bounded at ≈0.05), so we assess consistency at pathway/cell-type level (Thrombospondin, Pericyte→Pericyte converge; 3.9, Supplementary Fig. S2)."),

    # R7 4.4 L5 para trim
    ("**L5 causal support.** A *re-analysis of public, non-stroke perturbation data at the program level*; it supports directionality but is not causal validation within stroke, not edge-level, and not a test of the framework's specific edges (3.7). SigCom LINCS gives orthogonal support for GATA2 (OE rank 3/33,782, self-specific) and correct reverser direction for all three CRISPR KOs, but lacks TF-level self-specificity in the KO library and showed mixed SOX10 OE directionality; the K562 null is reported as a context boundary, not a refutation, with a positive-control ceiling (even GATA1 shows on-target knockdown without coherent regulon response).",
     "**L5 causal support.** A re-analysis of public, non-stroke perturbation data at the program level; it supports directionality but is not causal validation within stroke, not edge-level, and not a test of the framework's specific edges (3.7). SigCom LINCS gives orthogonal support for GATA2 (OE rank 3/33,782, self-specific) and correct reverser direction for all three CRISPR KOs, but lacks KO-library TF self-specificity and showed mixed SOX10 OE directionality; the K562 null is a context boundary, not a refutation (positive-control ceiling: even GATA1 shows on-target knockdown without coherent regulon response)."),

    # R8 4.4 Model para trim
    ("**Model capacity and reproducibility.** All analyses use a fixed DoRothEA graph with a linear readout; a learnable graph or non-linear deep readout could change the conclusions, and we constrain to this regime to isolate graph-structure contribution. Reproducibility uses a `mygene` Ensembl-to-symbol mapping (Internet on first run; a pre-computed cache is provided as Table S4 so the pipeline runs fully offline); the `bbb_gnn` conda environment pins dependencies and the manifest includes cache SHA-256. The pipeline is released as a GitHub repo with a Binder-ready notebook.",
     "**Model capacity and reproducibility.** All analyses use a fixed DoRothEA graph with a linear readout; a learnable graph or non-linear deep readout could change the conclusions, and we constrain to this regime to isolate graph-structure contribution. Reproducibility relies on a `mygene` Ensembl-to-symbol mapping (Internet on first run; a pre-computed cache as Table S4 lets the pipeline run offline), a pinned `bbb_gnn` conda environment, and a manifest with cache SHA-256; the pipeline is released on GitHub with a Binder-ready notebook."),

    # R9 Fig1 legend trim
    ("TSC-GNN infers temporally rewired regulatory programs from state-conditioned transcriptional networks and interprets them through a hierarchical evidence framework spanning technical reproducibility (L1), biological recovery (L2), cross-species regulatory convergence (L3), translational hypothesis generation (L4), and context-gated directional causal support (L5). Together, these evidence layers build confidence in recovered regulatory programs while explicitly defining the scope and limitations of the framework.",
     "TSC-GNN infers temporally rewired regulatory programs from state-conditioned transcriptional networks and interprets them through a hierarchical evidence framework spanning technical reproducibility (L1), biological recovery (L2), cross-species regulatory convergence (L3), translational hypothesis generation (L4), and context-gated directional causal support (L5), building confidence while explicitly defining scope and limitations."),

    # R10 Fig8 legend trim
    ("The 24 h time point — previously a gap — is now powered by a second independent cohort (GSE197731), whose 24 h / 48 h LR–pair sets and cross-cohort pathway/cell-type convergence (Thrombospondin, Pericyte→Pericyte) are shown in Supplementary Fig. S2 (see 3.9).",
     "The 24 h point — previously a gap — is now powered by a second cohort (GSE197731); its 24 h / 48 h sets and pathway/cell-type convergence are in Supplementary Fig. S2 (see 3.9)."),

    # R11 Fig6 legend trim
    ("The gradient confirms that causal support is context-dependent. K562-internal positive control (MYC, BCL11A) confirms pipeline power; GATA1 in-context failure bounds regulon interpretability.",
     "The gradient confirms that causal support is context-dependent; K562-internal positives (MYC, BCL11A) confirm pipeline power, and GATA1 in-context failure bounds regulon interpretability."),

    # R12 Fig7 legend trim
    ("Schematic showing the escalation from technical reproducibility (L1) through biological coherence (L2), cross-species convergence (L3), translational convergence (L4), to program-level directional causal support (L5). Each level annotated with its evidence type and strength. See Table 1 for numerical details.",
     "Schematic showing the escalation from technical reproducibility (L1) through biological coherence (L2), cross-species convergence (L3), translational convergence (L4), to program-level directional causal support (L5); see Table 1 for numerical details."),

    # R13 Conclusion trim (contains DeltaW)
    ("A fixed causal graph read out by a linear decoder does not beat linear models at prediction; that boundary is the starting point of this work. What the graph *does* provide is **interpretability**, edge-level rewiring (ΔW) with permutation significance, module-level master-regulator ranking, cell–cell communication remodelling, and drug-repurposing hypotheses, a complete path from virtual perturbation to program-level, context-gated causal support and a translatable output. The five-level ladder (L1–L5) establishes cross-cohort reproducibility, biological coherence, cross-species convergence, translational convergence, and program-level, context-gated directional causal support, while candidly exposing each level's boundaries. The honest negative prediction result and the context-dependent causal-support gradient are a more durable contribution than another incrementally more accurate predictor.",
     "A fixed causal graph read out by a linear decoder does not beat linear models at prediction; that boundary is the starting point. What the graph provides is **interpretability** — edge-level rewiring (ΔW) with permutation significance, module-level master-regulator ranking, cell–cell communication remodelling, and drug-repurposing hypotheses — a complete path from virtual perturbation to program-level, context-gated causal support. The five-level ladder (L1–L5) establishes cross-cohort reproducibility, biological coherence, cross-species convergence, translational convergence, and context-gated directional causal support, candidly exposing each level's boundaries. The honest negative prediction result and the context-dependent causal-support gradient are a more durable contribution than another incrementally more accurate predictor."),

    # R14 2.10 trim (contains DeltaW)
    ('''TSC-GNN operates on a **fixed, literature-curated causal graph** (DoRothEA, 2.2) and reads out ΔW through a **linear** decoder (2.3); it does **not** train message-passing with learnable embeddings. This is intentional: 3.2 shows a fixed graph plus linear readout already supplies the interpretability sought, and 3.1 shows it confers no consistent prediction advantage (4/90). A message-passing GNN would add uninterpretable parameters while, per our benchmark, gaining no accuracy — trading away the only contribution. The "graph" denotes the **structured causal substrate** on which a virtual perturbation is propagated and decomposed, not an end-to-end learned GNN, distinguishing TSC-GNN from prediction GNNs such as GEARS ^8^.''',
     '''TSC-GNN operates on a **fixed, literature-curated causal graph** (DoRothEA, 2.2) and reads out ΔW through a **linear** decoder (2.3), without learnable message-passing. This is intentional: 3.2 shows a fixed graph plus linear readout already supplies the interpretability sought, and 3.1 shows no consistent prediction advantage (4/90); a message-passing GNN would add uninterpretable parameters while gaining no accuracy. The "graph" denotes the **structured causal substrate** for propagating and decomposing a virtual perturbation, not an end-to-end learned GNN, distinguishing TSC-GNN from prediction GNNs such as GEARS ^8^.'''),

    # R15 4.1 trim two paragraphs
    ('''Under a fixed causal graph and a linear decoder, graph topology adds **little predictive power** beyond linear models. The scoping benchmark (3.1), 90 configurations in which the graph significantly beat the linear baseline in only four cases (all from one seed's combinatorial split) and never underperformed it, with confidence intervals otherwise spanning zero and reinforced by the external GEARS Perturb-seq set, pins this to the *fixed-graph / linear-readout* regime, not to an engineering failure. We state it because it reframes where graph models are useful.
The graph's distinctive value is **interpretability**: a directed causal graph exposes *where* regulation remodels, at the resolution of individual TF→target edges, and *which* master regulators drive it. A black-box linear or foundation-model readout compresses the perturbation to a single score and discards this structure. We therefore treat TSC-GNN as a virtual-perturbation framework built around interpretability. The choice of DoRothEA over an undirected k-NN co-expression graph follows the same logic, the two are near-indifferent for prediction, but only the directed graph renders rewiring as an interpretable "whose regulation is enhanced/weakened" statement.''',
     '''Under a fixed causal graph and a linear decoder, graph topology adds **little predictive power** beyond linear models: the scoping benchmark (3.1) — 90 configurations in which the graph beat the linear baseline in only four cases (one seed's combinatorial split) and never underperformed, confidence intervals otherwise spanning zero and reinforced by the external GEARS Perturb-seq set — pins this to the *fixed-graph / linear-readout* regime, not an engineering failure.
The graph's distinctive value is **interpretability**: a directed causal graph exposes *where* regulation remodels, at the resolution of individual TF→target edges, and *which* master regulators drive it, whereas a black-box linear or foundation-model readout compresses the perturbation to a single score and discards this structure. We therefore treat TSC-GNN as a virtual-perturbation framework built around interpretability; DoRothEA is preferred over an undirected k-NN graph because only the directed graph renders rewiring as an interpretable "whose regulation is enhanced/weakened" statement.'''),

    # R16 4.3 tiny trim
    ("TSC-GNN thus belongs to the module-level hypothesis-generation paradigm (SCENIC, NicheNet) rather than earlier edge-level causality claims that failed adoption ^18, 36, 38^.",
     "TSC-GNN thus belongs to the module-level hypothesis-generation paradigm rather than earlier edge-level causality claims that failed adoption ^18, 36, 38^."),

    # R19 3.6 trim
    ("We built a single-cohort **main** signature (up100/dn100) and a **robust** consensus intersected across both cohorts (up28/dn17); the robust signature is primary, the main a single-cohort noise control echoing the L1 reproducibility theme. The robust signature returned **four literature-supported agents** via L1000CDS2 reverse-match ^20^: **vorinostat** and **trichostatin A** (HDAC inhibitors) and **mevastatin** and **rosuvastatin** (statins), whose anti-inflammatory and pro-myelin/neuroprotective relevance aligns with the 24 h signature and the independently recovered remyelination program (Sox10→Plp1), a cross-level convergence (Fig. 5).",
     "We built a single-cohort **main** signature (up100/dn100) and a **robust** consensus across both cohorts (up28/dn17, primary); the robust signature returned **four literature-supported agents** via L1000CDS2 reverse-match ^20^: **vorinostat** and **trichostatin A** (HDAC inhibitors) and **mevastatin** and **rosuvastatin** (statins), whose anti-inflammatory and pro-myelin/neuroprotective relevance aligns with the 24 h signature and the recovered remyelination program (Sox10→Plp1), a cross-level convergence (Fig. 5)."),

    # R21 3.9 trim
    ("The edge-level GRN rewiring (3.3) captures intracellular TF–target coupling; cell–cell communication captures the parallel ligand–receptor layer through which CNS cell types coordinate the stroke response, recovered from all three cohorts. Of 117 curated high-confidence mouse LR pairs, 194 LR–transition records (143 significant) span four time points — 24 h, 48 h, 2 d, 14 d — across three cohorts (Fig. 8; Supplementary Fig. S2). Remodelling concentrates in inflammatory, chemokine, complement, ECM and cytokine axes, with microglia and macrophages as dominant senders and receivers (e.g. Ccl2→Ccr2, Cxcl10→Cxcr3, Tnf→Tnfrsf1a, C1qa→C1qb), mirroring the immune activation captured by the GRN layer.",
     "The edge-level GRN rewiring (3.3) captures intracellular TF–target coupling; cell–cell communication captures the parallel ligand–receptor layer through which CNS cell types coordinate the stroke response. Of 117 curated high-confidence mouse LR pairs, 194 LR–transition records (143 significant) span four time points — 24 h, 48 h, 2 d, 14 d — across three cohorts (Fig. 8; Supplementary Fig. S2), with remodelling concentrated in inflammatory, chemokine, complement, ECM and cytokine axes and microglia/macrophages as dominant senders and receivers (e.g. Ccl2→Ccr2, Cxcl10→Cxcr3, Tnf→Tnfrsf1a, C1qa→C1qb), mirroring the immune activation captured by the GRN layer."),

    # R25 3.8 trim
    ("Three findings follow. **(1) Convergent context-gating:** two orthogonal resources (LINCS, Replogle) independently fail to give TF-specific, brain-relevant support, whereas native-lineage KO does, excluding the trivial explanation that target programs are recoverable from *any* perturbation. **(2) Mimicry ≠ regulon response:** GATA2's OE signature is the 3rd-strongest mimicker yet its exact targets do not move under K562 CRISPRi (rank 139/332, p = 0.18); only the membership-resolved test adjudicates, and it is null off-context. **(3) Calibrated power:** K562-internal positives (MYC rank 19/332, BCL11A 29/332) prove the null is not a pipeline artefact, while even in-context GATA1 shows no coherent DoRothEA-regulon down-shift, bounding how strongly any module-level test can be read. The gradient matches what an interpretable-structure framework predicts: the graph encodes *context-specific regulatory hypotheses*, not a transferable predictor (Fig. 6).",
     "Three findings follow. **(1) Convergent context-gating:** two orthogonal resources (LINCS, Replogle) independently fail to give TF-specific, brain-relevant support, whereas native-lineage KO does, excluding the trivial explanation that target programs are recoverable from *any* perturbation. **(2) Mimicry ≠ regulon response:** GATA2's OE signature is the 3rd-strongest mimicker yet its exact targets do not move under K562 CRISPRi (rank 139/332, p = 0.18); only the membership-resolved test adjudicates, and it is null off-context. **(3) Calibrated power:** K562-internal positives (MYC rank 19/332, BCL11A 29/332) prove the null is not a pipeline artefact, while even in-context GATA1 shows no coherent DoRothEA-regulon down-shift. The gradient matches what an interpretable-structure framework predicts: the graph encodes *context-specific regulatory hypotheses*, not a transferable predictor (Fig. 6)."),

    # R26 3.1 trim
    ("Because the graph embedding enters the readout linearly and is provided identically to the linear baseline, it does not expand the linear hypothesis space available under matched inputs; the graph therefore does not, under this implementation, yield higher accuracy. This scoping result is the premise for the interpretability-oriented design developed next.",
     "Because the graph embedding enters the readout linearly and is provided identically to the linear baseline, it does not expand the linear hypothesis space; this scoping result is the premise for the interpretability-oriented design."),

    # R27 3.7c trim
    ("**3.7c Replogle 2022 K562 sc-CRISPRi (L5c).** Re-analysing a genome-scale K562 CRISPRi screen ^26^ (11,258 perturbations, 585 NTCs; Figshare 20029387), the test returned a **null** in this off-context line: none of the three TFs' target programs was significantly down-shifted (Table S7). SOX10's locus is absent from K562; CEBPB and GATA2 confirm on-target knockdown (self-Z −0.43, −0.19) yet their target programs' mean Z are +0.007 and +0.004 (p = 0.84, 0.18). This informs rather than contradicts: it demarcates the **context boundary** of program-level causal support.",
     "**3.7c Replogle 2022 K562 sc-CRISPRi (L5c).** Re-analysing a genome-scale K562 CRISPRi screen ^26^ (11,258 perturbations, 585 NTCs; Figshare 20029387), the test returned a **null** in this off-context line: none of the three TFs' target programs was significantly down-shifted (Table S7). CEBPB and GATA2 confirm on-target knockdown (self-Z −0.43, −0.19) yet their target programs' mean Z are +0.007 and +0.004 (p = 0.84, 0.18); this informs rather than contradicts, demarcating the **context boundary** of program-level causal support."),

    # R29 data availability trim
    ("The repository ships a conda environment file (`environment.yml`), a per-run SHA-256 manifest, and a worked example on a subsampled cohort. Processed tables underlying Figs. 3–7, Tables 1, 2, 10 and Supplementary Tables S1–S8 are provided as Supplementary Data. The code is also available from the corresponding author on request.",
     "The repository ships a conda environment file (`environment.yml`), a per-run SHA-256 manifest, and a worked example on a subsampled cohort. Processed tables underlying Figs. 3–7, Tables 1, 2, 10 and Supplementary Tables S1–S8 are provided as Supplementary Data."),

    # R30 2.5 trim
    ("**Expression activation.** Module activity was scored by an AUCell/ssGSEA rank-mass fraction ^5, 27^ on each TF's human DoRothEA target set in GSE16561, comparing stroke vs control (Mann–Whitney U; Cliff's δ; BH correction).",
     "**Expression activation.** Module activity was scored by an AUCell/ssGSEA rank-mass fraction ^5, 27^ on each TF's human DoRothEA target set in GSE16561, comparing stroke vs control (Mann–Whitney U; BH correction)."),

    # R31 3.7a trim
    ("the heterozygous 3-vs-3 design makes this confirmatory. Cross-dataset, the Sox10 program is specifically down only where Sox10 is perturbed (rank 46 vs 278; Supplementary Text S2).",
     "the heterozygous 3-vs-3 design makes this confirmatory."),

    # R32 3.7b trim
    ("In the CRISPR-KO library all three TFs' own KO signatures rank in the top ~1 % of reversers (SOX10 0.90 %, CEBPB 0.46 %, GATA2 1.17 %), directionally correct but not self-specific, likely diluted by the cancer-cell-line context. SOX10 OE showed mixed directionality and no CEBPB OE signature exists.",
     "In the CRISPR-KO library all three TFs' own KO signatures rank in the top ~1 % of reversers (SOX10 0.90 %, CEBPB 0.46 %, GATA2 1.17 %), directionally correct but not self-specific. SOX10 OE showed mixed directionality and no CEBPB OE signature exists."),

    # R33 2.6 trim
    ("The 24 h stroke injury signature (up/down gene sets) was submitted to the L1000CDS2 API ^20^ for reverse connectivity mapping. The robust signature (intersected across two cohorts, up28/dn17) was the primary result. Permutation background was estimated from 20 random size-matched signatures (unique-drug counting).",
     "The 24 h stroke injury signature (up/down gene sets) was submitted to the L1000CDS2 API ^20^ for reverse connectivity mapping; the robust signature (intersected across two cohorts, up28/dn17) was the primary result."),

    # R34 4.3 Why programs survive trim
    ("***Why programs survive.*** Three properties explain program stability despite edge instability ^39-43^: **network degeneracy** (multiple edge configurations converge on one outcome), **functional redundancy** among co-regulators (Sox10, Sox2, Sox9 and Olig2 share myelin targets), and **attractor dynamics** (the GRN relaxes to stable states reconstituted through different wiring). The program is buffered by architecture rather than pinned to individual edges — an implication a single-accuracy-number predictor cannot surface.",
     "***Why programs survive.*** Three properties explain program stability despite edge instability ^39-43^: **network degeneracy** (multiple edge configurations converge on one outcome), **functional redundancy** among co-regulators (Sox10, Sox2, Sox9 and Olig2 share myelin targets), and **attractor dynamics** (the GRN relaxes to stable states reconstituted through different wiring) — an implication a single-accuracy-number predictor cannot surface."),

    # R35 3.4 trim (contains rho)
    ("To test technical stability we re-derived the rewiring on the two independent cohorts and compared **TF master-regulator rankings** against the integrated analysis. Because the integrated \"sham\" baseline mixes cells from both cohorts, with no shared transition and a different gene space, we evaluate reproducibility at the **master-regulator level**, where the biological signal is robust, rather than at the edge level, where single-edge estimates are intrinsically noisy. The integrated ranking pools all four transitions, two of which are stitched cross-cohort pseudo-transitions (4.4); the ρ therefore reflects TFs that drive rewiring in general, with *Sox10* the clean cross-cohort-reproduced exemplar.",
     "To test technical stability we re-derived the rewiring on the two independent cohorts and compared **TF master-regulator rankings** against the integrated analysis. Because the integrated \"sham\" baseline mixes cells from both cohorts with no shared transition and a different gene space, we evaluate reproducibility at the **master-regulator level** (robust signal) rather than the edge level (intrinsically noisy). The integrated ranking pools all four transitions, two stitched cross-cohort pseudo-transitions (4.4); the ρ reflects TFs that drive rewiring in general, with *Sox10* the clean cross-cohort-reproduced exemplar."),
]

# Validate all matches before mutating
errors = []
for i, (old, new) in enumerate(REPL):
    c = text.count(old)
    if c != 1:
        errors.append((i, c, old[:60]))

if errors:
    print("ABORT: the following replacements did NOT match exactly once:")
    for i, c, head in errors:
        print(f"  R{i}: count={c}  startswith={head!r}")
    sys.exit(1)

for old, new in REPL:
    text = text.replace(old, new, 1)

with open(SRC, "w", encoding="utf-8") as f:
    f.write(text)
print(f"OK: applied {len(REPL)} replacements and wrote {SRC}")
