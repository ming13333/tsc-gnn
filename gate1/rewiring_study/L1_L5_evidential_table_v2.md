# Table 1 (v2) — Evidence ladder recast as claim-by-claim boundaries

**用途**：直接替换现稿 Table 1。原表只写"每一级问什么、得到什么"，读者无法判断各级能承重多少；本表在每个层级上并列三栏——**支持什么 / 不支持什么 / 状态**。
**改动依据**：W1（样本设计）、W2（样本级重算）、W3（EC 稳健性）实测；iScience R5 意见 1（要求为每级划定边界并标注探索性）、R4 意见 1–6。

---

**Table 1. What each evidence level supports and does not support.**

| Level | Question | What the evidence supports | What it does **not** support (and why) | Status |
|---|---|---|---|---|
| **L0 Design identifiability** | Which contrasts does the study design actually identify? | Treatment contrasts within a cohort (sham vs stroke) at 2 d, inside a single cell type (EC1, microglia). | **Temporal progression.** The four "transitions" are stitched from two cohorts with different designs; the 24 h arm comes from a different study. At the sample level the treatment effect (11.4×, 6.1×) exceeds the time effect (1.9×) by an order of magnitude, and the young arm has no 14 d sham, so time and injury evolution are not separable. The label "sham→24 h→2 d→14 d" must not be read as a measured trajectory. | **Boundary** |
| **L1 Technical reproducibility** | Are the derived quantities stable across cohorts and across independent units? | TF-level ranking: ρ = 0.48–0.55 across cohorts (p < 1×10⁻¹⁵) and ρ = 0.48 across the four independent libraries of the single-cohort dataset. Ranking is also invariant to the statistical unit (sample-level vs pooled-cell ΔW: ρ = 0.961 and 0.888), so the TF-level result is not an artefact of pooling cells into pseudo-replicates. | **Edge-level reproducibility.** Across replicate libraries Jaccard = 0.000 and ΔW ρ = +0.007; no single edge is reproducible, and no edge-level p-value survives a replicate-level null. Also: this level does **not** license the phrase "three biological replicates" — the design is 4 vs 4 sequencing libraries, each built from 4–5 pooled hemispheres, so the independent unit is the pool. | Supported at TF level; **not** supported at edge level |
| **L2 Biological recovery** | Does the framework recover established stroke-repair biology? | Concordance with known biology within the discovery cohorts: Sox10/Sox2/Sox9 rank in the top three TFs in three of four transitions; 14/15 known stroke TFs are recovered; target-program enrichment OR 15–110. | **Concordance across the two datasets.** In the independent cohort the myelin/oligodendrocyte axis is **not evaluable**, not unreplicated: the samples were sorted to CD45hi/microglia/endothelial cells, and Sox10 (0.00–0.07 %), Sox2 (0.00–0.08 %), Sox9 (0.03–0.07 %), Plp1 (0.49–0.88 %) and Lsamp (0.03–0.08 %) all fall below the study's own 1 % estimability floor. The earlier statement that the two datasets "support the same conclusion by different routes" is therefore withdrawn, and the myelin component of the stitched timeline is withdrawn with it. | Supported in discovery cohorts; **not evaluable** externally |
| **L3 Cross-species convergence** | Are the mouse programs conserved in the human GRN and engaged in human stroke? | Structural conservation in the human regulatory prior (SOX10→myelin OR = 27, p = 0.0005; CEBPB→neuroinflammation OR = 16.5, p = 0.024; GATA2 OR = 4.6, p = 0.047) and co-activation of the corresponding modules in independent human stroke blood (BH-q = 1.1×10⁻⁸). | **Any oligodendrocyte or remyelination reading.** Whole blood contains essentially no oligodendrocytes, the cohort is cross-sectional, and PAX6 — a brain-specific negative control — was also activated (p = 4.5×10⁻⁸), so activation is not specific to the recovered programs. After the L2 correction, the SOX10→myelin odds ratio is a statement about the structure of the human prior, not about stroke tissue. | Supported structurally; **descriptive** transcriptionally |
| **L4 Translational hypothesis generation** | Which compounds reverse the injury signature? | Directional concordance of reverse-matched compound classes (HDAC inhibitors, statins) with the recovered inflammatory–vascular axis. | **Any efficacy or prioritisation claim.** The size-matched permutation was not significant (4 observed vs 2.75 ± 1.37 expected, p ≈ 0.33), one apparent hit was traced to an L1000 background effect, and no compound is nominated as a candidate. | **Hypothesis only** |
| **L5 Directional causal support** | Is the recovered program directionally supported by independent perturbation of the TF itself? | Program-level directional support where the perturbation matches the lineage: Sox10 (rank 46/412) and Cebpb (rank 149/404) in native-lineage knockout; GATA2 overexpression self-specific (rank 3/33,782, p = 1.4×10⁻⁵). | **Edge-level validation, or causality within stroke.** The perturbations are non-stroke; the K562 CRISPRi screen is off-context and null for all three TFs (SOX10 is not expressed in myeloid K562); and even the in-context positive control GATA1 shows on-target knockdown without a coherent regulon response. The level therefore certifies "this TF's program moves in the predicted direction under matched perturbation", nothing more. | Supported at program level, **context-gated** |

**Reading note.** The ladder is deliberately asymmetric: it narrows from L1 (a computational property) to L5 (an external biological property), and the two middle levels (L2, L3) rest on concordance with prior knowledge rather than on independent tests of this framework's specific edges. No level in this table validates an individual edge, and none validates a temporal coupling change; the two claims the framework cannot currently support are exactly those its title implies.

---

## 中文对照（不入稿，供改稿时对照）

| 层 | 能承重 | 不能承重 | 处置 |
|---|---|---|---|
| L0 设计可识别性（新增） | 同一队列内、单一细胞类型中的处理对比（2d sham vs stroke） | 时间推进；拼接成的"sham→24h→2d→14d"不是被测轨迹 | 单列一级，位置在 L1 之前 |
| L1 | TF 排名跨队列、跨独立库可复现；且不随统计单位改变（ρ=0.96/0.89） | 边级可复现性；"三个生物学重复"这一说法（实为 4v4 库，独立单位是混池） | 保留，改口径 |
| L2 | 发现队列内与已知生物学一致 | **"两个数据集经不同路线支持同一结论"必须撤**——髓鞘轴在独立队列不可评估（分选掉了少突胶质，全部低于 1% 门槛） | 改为 not evaluable rather than not replicated，并撤下时间轴中的髓鞘部分 |
| L3 | 人 GRN 结构保守 + 人血中共激活 | 少突胶质/髓鞘再生的任何解读；PAX6 负对照也激活；横断面 | 保留，加两条限定 |
| L4 | 仅方向一致性 | 任何药效或优先化主张（置换 p≈0.33） | 原样 |
| L5 | 匹配谱系下程序级方向支持（Sox10、Cebpb、GATA2 OE） | 边级验证、卒中内因果、跨语境迁移（K562 null） | 保留 context-gated 措辞 |

**替换时需同步改的三处正文**：①摘要里 "recovers temporal regulatory rewiring" → 改为"decomposes coupling changes and grades the evidence";②Results 中"two datasets support the same conclusion by different routes"整句删除;③Methods 增补置换统计量 `(tot−Σ)/nb − Σ/na` 与"独立单位=混池库"两条。
