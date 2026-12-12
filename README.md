# TSC-GNN — a fixed-prior framework for TF–target coupling change

**TSC-GNN** recovers *edge-level* transcriptional rewiring — the change in
TF–target coupling, ΔW, with permutation significance — from multi-timepoint,
multi-condition scRNA-seq. It is a **recovery engine, not a prediction engine**: a
fixed, literature-curated causal GRN (DoRothEA) supplies the annotation substrate
and a linear readout estimates coupling on those edges, so that the *which edge
changed, and why* question stays answerable.

> **Naming note.** "GNN" here denotes the *structured causal substrate* on which a
> virtual perturbation is decomposed — **not** a message-passing network with
> learnable embeddings. The graph is fixed and the readout is linear by design
> (*Naming and architectural rationale* in the manuscript). The acronym is kept for
> continuity with the released code and the archive record.

## Companion documents

| File | What it is |
|---|---|
| `gate1/rewiring_study/manuscript_bmc_v1.md` | Manuscript source (BMC Bioinformatics Research article) |
| `gate1/rewiring_study/Supplementary_BMC_v1.md` | Additional file: Figs S1–S2, Tables S1–S13, Texts S1–S4 |
| `REPRODUCE.md` | One page: every inferential number, the script that produces it, the value it must return |

## Install

```bash
conda env create -f environment.yml    # numpy 2.2.6 / scipy 1.15.3 / pandas 2.3.3
conda activate tsc-gnn
```

R is not required: CellChat's scoring logic is re-implemented in Python and
checked against its published definitions.

## Pipeline (maps to manuscript Methods subsections)

| Step | Script(s) | Manuscript |
|---|---|---|
| Pre-processing, cell-state partitioning | `gate1/gate1/preprocessing.py`, `task_builder.py` | Data processing |
| GRN construction from DoRothEA | `gate1/gate1/data_acquisition.py`, `rewiring_study/fetch_priors.py` | Prior graph |
| Pooled cell-level ΔW + permutation + pooled FDR | `rewiring_study/build_cache.py`, `build_cache_single.py`, `run_rewiring.py` | Edge-level statistic; reported as a comparator only |
| **Replicate-level inference (all inferential claims)** | `gate1/w2_sample_level/run_w2_sample_level.py`, `run_w2c_sham2d_vs_14dstroke.py` | Unit of replication; edge-set test |
| Joint null of the floor count | `gate1/w9_joint_null/run_w10_fixed.py`, `run_w10b_time.py` | Edge-set test |
| Composition-held strata, threshold sweep, leave-one-library-out | `gate1/w3_ec_robustness/run_w3_ec_robustness.py` | Composition control; robustness |
| Cell–cell communication | `rewiring_study/cc_diag.py`, `cellchat_lrdb.py`, `cellchat_py.py` | Cell–cell communication |
| Cross-species structural enrichment (L3) | `rewiring_study/human_module_enrich.py`, `human_bulk_gsva.py` | Cross-species convergence |
| Drug reversal via L1000CDS2 (L4) | `rewiring_study/drug_reversal.py`, `drug_reversal_permutation.py` | Drug-reversal hypotheses |
| Public TF-perturbation re-analysis (L5) | `gate1/audit_positive_control.py`, `rewiring_study/l5_perturbation/` (`l5b_sigcom.py`, `l5c_replogle.py`, `l5c_positive_control.py`) | Causal support (L5) |
| Prediction benchmark, graph vs linear | `gate1/gate1/baselines.py`, `evaluate.py` | Prediction benchmark |
| Stitched-axis reconstruction (2.8 GB cache) | `gate1/w9_joint_null/repro_stitched_sham14d.py` | Limitations; reproducibility |

Each run emits a manifest (command, library versions, seeds, SHA-256 of the
cache).

## Data

All inputs are public; no new sequencing was generated.

- Mouse stroke scRNA-seq: GSE174574, GSE197731, GSE225948
- Mouse striatal snRNA-seq (held-out cohort): GSE332910
- Human stroke whole-blood microarray: GSE16561
- TF knockouts: GSE269122 (Sox10 cKO), GSE273163 (Cebpb het-KO)
- K562 genome-scale CRISPRi: Figshare 20029387
- Signatures: L1000CDS2 (L4), SigCom LINCS (L5b)

DoRothEA regulons are read from local TSV exports under `gate1/data/dorothea/`;
the pipeline runs fully offline after the first mapping cache.

## Repository layout

```
.
├── README.md              # this file
├── REPRODUCE.md           # claim → script → expected value
├── environment.yml        # pinned conda env
├── LICENSE                # MIT
└── gate1/
    ├── gate1/             # core modules: preprocessing, task_builder, baselines, evaluate
    ├── w1_sample_table/   # library/sample ledger and endpoint detection
    ├── w2_sample_level/   # 4v4 exact permutation (treatment, time, W2c injury node)
    ├── w3_ec_robustness/  # strata, threshold sweep, leave-one-library-out
    ├── w9_joint_null/     # joint null of the floor count; stitched-axis reconstruction
    └── rewiring_study/    # ΔW, communication, L3–L5, figures, manuscript + supplementary
```

## Version and archive

- **v1.1.0 (2026-12-12)** — adds the replicate-level scripts (`w1`–`w3`, `w9`), the
  cell-index alignment fix, and `REPRODUCE.md`. Supersedes v1.0.0.
- **v1.0.0 (2026-07-10)** — pooled cell-level pipeline only.

Cite the concept DOI **10.5281/zenodo.21289783**, which always resolves to the
latest version.

`run_w9_joint_null.py` is retained for the record but **superseded**: it indexed
gene rows by ASCII sort position rather than loading position, which mis-aligned
the sufficient statistics (`gate1/缺陷报告_索引错位_2026-12-11.md`). Use
`run_w10_fixed.py`.

## License

MIT — see `LICENSE`.
