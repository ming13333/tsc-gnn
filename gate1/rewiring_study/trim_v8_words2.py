# -*- coding: utf-8 -*-
"""Second surgical trim pass for manuscript_v8.md.
Goal: bring the Bioinformatics-counted portion (excl. abstract + references,
but INCLUDING figure legends) from 6351 down to <=6000 (~5975 target)."""
import sys

SRC = "manuscript_v8.md"
text = open(SRC, encoding="utf-8").read()

REPL = [
    # ---- Figure legends (trim verbosity) ----
    ('''**Figure 2. Prediction benchmark and interpretability trade-off.** (A) Scatter plot of graph-vs-linear relative improvement across 90 configurations. (B) Schematic illustrating the interpretability-vs-prediction trade-off that reframes the contribution of fixed-graph methods.''',
     '''**Figure 2. Prediction benchmark and interpretability trade-off.** (A) Graph-vs-linear relative improvement across 90 configurations. (B) Interpretability-vs-prediction trade-off of fixed-graph methods.'''),

    ('''**Figure 3. Temporal rewiring across stroke transitions.** Heatmaps of ΔW for significant edges (pooled q < 0.05) at each transition: (A) sham→24 h, (B) 24 h→2 d, (C) 2 d→14 d, (D) sham→14 d. Colour: red = coupling enhancement, blue = weakening.''',
     '''**Figure 3. Temporal rewiring across stroke transitions.** Heatmaps of ΔW for significant edges (pooled q < 0.05) per transition: (A) sham→24 h, (B) 24 h→2 d, (C) 2 d→14 d, (D) sham→14 d; red = coupling enhancement, blue = weakening.'''),

    ('''**Figure 4. Cross-species regulatory convergence.** (A) Structural enrichment: SOX10→myelin, CEBPB→neuroinflammation, GATA2→neuroinflammation. Bars: odds ratio with 95 % CI. (B) Activation in human stroke blood (GSE16561): AUCell/ssGSEA scores for the three recovered modules, stroke vs control.''',
     '''**Figure 4. Cross-species regulatory convergence.** (A) Structural enrichment (odds ratio, 95 % CI): SOX10→myelin, CEBPB→neuroinflammation, GATA2→neuroinflammation. (B) AUCell/ssGSEA activation of the three modules in human stroke blood (GSE16561), stroke vs control.'''),

    ('''**Figure 5. Drug-reversal analysis.** (A) Top L1000 compounds, shown by the number of cell types in which they reversed the robust 24 h injury signature. (B) Permutation distribution (n = 20 random signatures) vs observed count (dashed line). (C) Cross-level convergence: drug targets align with rewiring-recovered programs.''',
     '''**Figure 5. Drug-reversal analysis.** (A) Top L1000 compounds by the number of cell types in which they reversed the robust 24 h injury signature. (B) Permutation distribution (n = 20 random signatures) vs observed count (dashed line).'''),

    ('''**Figure 6. L5 three-layer triangulation: cross-modality causal support.** Three evidence layers converge: (i) native-lineage bulk KO (L5a, positive), (ii) LINCS overexpression (L5b, positive for GATA2), (iii) K562 sc-CRISPRi (L5c, off-context null). The gradient confirms that causal support is context-dependent; K562-internal positives (MYC, BCL11A) confirm pipeline power, and GATA1 in-context failure bounds regulon interpretability.''',
     '''**Figure 6. L5 three-layer triangulation: cross-modality causal support.** Three evidence layers converge: (i) native-lineage bulk KO (L5a, positive), (ii) LINCS overexpression (L5b, positive for GATA2), (iii) K562 sc-CRISPRi (L5c, off-context null); K562-internal positives (MYC, BCL11A) confirm pipeline power.'''),

    # ---- Body ----
    ('''**GSE197731** ^22^ (Kim et al., *Redox Biol* 2022; 8 samples, 24 h/48 h, WT and Prdx1-KO, ipsi-/contra-lateral — a second 24 h cohort plus the only 48 h point).''',
     '''**GSE197731** ^22^ (Kim et al., *Redox Biol* 2022; 8 samples, 24 h/48 h, WT and Prdx1-KO, ipsi-/contra-lateral).'''),

    ('''For each TF we also computed a **state-affinity** vector `A_aff` (subsample of n=4,000 cells) capturing how strongly the TF's targets are expressed in each cell state; edges in the top 50 % by |A_aff| are retained as *state-conditioned* edges for rewiring testing.''',
     '''For each TF a **state-affinity** vector `A_aff` (n=4,000-cell subsample) captures target expression per cell state; top-50 % |A_aff| edges are retained as *state-conditioned*.'''),

    ('''We used a curated high-confidence mouse LR set (n = 117, a CellChatDB ^19^ subset prioritising secretory/surface and CNS–stroke pathways).''',
     '''We used a curated high-confidence mouse LR set (n = 117, a CellChatDB ^19^ CNS–stroke subset).'''),

    ('''The biological findings rest on a scoping result that first fixes what the framework does and does not contribute. We benchmarked the graph readout against a linear baseline under matched inputs (identical perturbation vector *p*, identical training split, identical readout head) across **10 random seeds × 5 graph types** (k-NN, DoRothEA, random, permuted-DoRothEA, 0-hop) **× 2 tasks = 90 configurations**. Under the current implementation, a fixed causal graph with a linear readout, the graph component contributed **limited additional predictive capacity** beyond the linear baseline: it significantly outperformed the linear baseline in only **4 of 90 cases** (all four from a single seed on the combinatorial task), never significantly underperformed it, and showed no significant difference in the remaining **86 cases** (Fig. 2A).''',
     '''The biological findings rest on a scoping result that fixes what the framework does and does not contribute. We benchmarked the graph readout against a linear baseline under matched inputs (identical *p*, training split, readout head) across **10 seeds × 5 graph types** (k-NN, DoRothEA, random, permuted-DoRothEA, 0-hop) **× 2 tasks = 90 configurations**; under a fixed causal graph with a linear readout, the graph contributed **limited additional predictive capacity**: it significantly outperformed the linear baseline in only **4 of 90 cases** (all from one seed's combinatorial split), never underperformed, and showed no significant difference in the remaining **86 cases** (Fig. 2A).'''),

    ('''Future work can extend the framework along three axes:
(i) **A learnable graph architecture** in which the GRN is partially or fully learned from the data, potentially using attention-based graph learning ^35^ or differentiable causal discovery . This could recover cell-type-specific edges that the static DoRothEA prior misses, while still maintaining interpretability via edge-level ΔW readout.
(ii) **A non-linear, trained deep readout head** (e.g., a graph-transformer decoder) that could leverage the graph structure for higher prediction accuracy, tested on external Perturb-seq benchmarks where the fixed-graph/linear-readout regime underperforms.
(iii) **Application to additional diseases and developmental contexts** (neurodegeneration, spinal cord injury, cancer progression) to test the generality of the temporal rewiring framework and the L5 causal-support paradigm.''',
     '''Future work extends along three axes: (i) a **learnable graph architecture** (attention-based graph learning ^35^ or differentiable causal discovery) to recover cell-type-specific edges the static DoRothEA prior misses while keeping edge-level ΔW interpretability; (ii) a **non-linear trained deep readout head** (e.g., graph-transformer) for higher prediction accuracy on external Perturb-seq benchmarks; (iii) **application to other diseases** (neurodegeneration, spinal cord injury, cancer) to test generality of the temporal-rewiring and L5 causal-support paradigm.'''),

    ('''As a negative control, under q < 0.1 the *only* TF reproduced across all three analyses was **Fos**, an AP-1 stress-response gene ^30^, surfaced as a stress-artifact control. Targets of significant edges were enriched for oligodendrocyte (OR 36–61), neuron (OR 110) and microglia (OR 15) markers; 14/15 known stroke-relevant TFs appeared, and 69–79 % (pooled 74 %) of significant edges preserved direction after PC correction, confirming the signal is not a compositional artefact (Supplementary Fig. S1). PC correction can flip direction (e.g. *Sox10→Ank3*: raw −0.38 → +0.73), so the corrected estimate is the more reliable measure.''',
     '''As a negative control, under q < 0.1 the *only* TF reproduced across all three analyses was **Fos**, an AP-1 stress-response gene ^30^, surfaced as a stress-artifact control. Targets of significant edges were enriched for oligodendrocyte (OR 36–61), neuron (OR 110) and microglia (OR 15) markers; 14/15 known stroke-relevant TFs appeared, and 69–79 % (pooled 74 %) preserved direction after PC correction, confirming the signal is not a compositional artefact (Supplementary Fig. S1; PC correction can flip direction, e.g. *Sox10→Ank3*: raw −0.38 → +0.73, so the corrected estimate is preferred).'''),

    ('''**Sox10** appeared in the top-20 |ΔW|max TFs of **all three** analyses; **Sox2/Sox9** reproduced in ≥2. By contrast, individual edge-level significance did **not** reproduce across cohorts (direction agreement ≈ 0.52, i.e. at chance; Jaccard ≈ 0), consistent with the high intrinsic variance of single-edge estimates under a fixed-graph/linear-readout method, and reported here as expected behaviour that motivates the module-level interpretability focus, not as a defect.''',
     '''**Sox10** appeared in the top-20 |ΔW|max TFs of **all three** analyses; **Sox2/Sox9** reproduced in ≥2. By contrast, individual edge-level significance did **not** reproduce across cohorts (direction agreement ≈ 0.52, at chance; Jaccard ≈ 0), consistent with the high intrinsic variance of single-edge estimates, reported here as expected behaviour motivating the module-level focus, not a defect.'''),

    ('''Individual edges (e.g. *Sox10→Ank3*, ΔW = +0.74) are precise enough to direct attention and rank master regulators but do **not** reproduce across cohorts (Jaccard ≈ 0; direction agreement ≈ 0.52, at chance; 3.4).''',
     '''Individual edges (e.g. *Sox10→Ank3*, ΔW = +0.74) direct attention and rank master regulators but do **not** reproduce across cohorts (Jaccard ≈ 0; direction agreement ≈ 0.52; 3.4).'''),

    ('''Adding GSE197731 turns the previously under-powered 24 h point into a cross-cohort node (38 significant LR pairs in its WT arm) and supplies the only 48 h time point (42 significant pairs). Direct LR-pair replication between the two 24 h cohorts is null (Jaccard = 0.00): with only 2 significant pairs in GSE174574 versus 38 in GSE197731, overlap is bounded at ≈0.05 even under perfect agreement; we assess cross-cohort consistency at pathway and cell-type resolution, where Thrombospondin signalling and Pericyte→Pericyte communication converge (a power artefact, not non-reproducibility; Supplementary Fig. S2).''',
     '''Direct LR-pair replication between the two 24 h cohorts is null (Jaccard = 0.00): with only 2 significant pairs in GSE174574 versus 38 in GSE197731, overlap is bounded at ≈0.05 even under perfect agreement; we assess cross-cohort consistency at pathway and cell-type resolution, where Thrombospondin signalling and Pericyte→Pericyte communication converge (a power artefact, not non-reproducibility; Supplementary Fig. S2).'''),

    ('''**Integration with master-regulator programs.** Linking these to the three recovered master regulators, **51 of 61 (84 %) significantly remodelled records have their ligand or receptor in the Sox10, Cebpb or Gata2 target set** (Table S10); 18 pairs are both cross-transition consistent and program-linked. Ligand–receptor remodelling thus acts as the upstream intercellular signal whose downstream intracellular targets are coordinated by the same master regulators that drive edge-level ΔW — two angles on one stroke response. ''',
     '''**Integration with master-regulator programs.** Linking these to the three recovered master regulators, **51 of 61 (84 %) significantly remodelled records have their ligand or receptor in the Sox10, Cebpb or Gata2 target set** (Table S10); 18 pairs are both cross-transition consistent and program-linked — two angles on one stroke response. '''),

    ('''We took the 12-TF cross-cohort core module (recovered in ≥2 of 3 analyses; **Sox10** in all three) and orthogonally projected each TF onto its human DoRothEA target set, testing enrichment of *myelin/oligodendrocyte* ^28, 31^ and *neuroinflammation* ^32, 33^ reference sets against 2,000 size-matched random human TF permutations.''',
     '''We took the 12-TF cross-cohort core module (recovered in ≥2 of 3 analyses; **Sox10** in all three) and orthogonally projected each TF onto its human DoRothEA target set, testing enrichment of *myelin/oligodendrocyte* and *neuroinflammation* reference sets against 2,000 size-matched random human TF permutations.'''),

    ('''The graph readout and the linear baseline receive identical inputs (same perturbation vector p, same training set, same control-based normalization, and the same ridge readout head), and there is no separate hyperparameter-tuning set because the readout is a linear/ridge head that is hyperparameter-free under the fixed graph.''',
     '''The graph readout and the linear baseline receive identical inputs (same perturbation vector p, same training set, same control-based normalization, and the same ridge readout head), and the readout is a hyperparameter-free linear/ridge head under the fixed graph.'''),
]

errors = []
for i, (old, new) in enumerate(REPL):
    c = text.count(old)
    if c != 1:
        errors.append((i, c, old[:70]))

if errors:
    print("ABORT: replacements that did NOT match exactly once:")
    for i, c, head in errors:
        print(f"  idx={i}: count={c}  startswith={head!r}")
    sys.exit(1)

for old, new in REPL:
    text = text.replace(old, new, 1)

open(SRC, "w", encoding="utf-8").write(text)
print(f"OK: applied {len(REPL)} replacements and wrote {SRC}")
