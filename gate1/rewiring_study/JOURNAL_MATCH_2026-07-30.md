# 期刊匹配报告 · Patterns desk reject 后转投（2026-07-30）

方法：本地 manuscript 信号提取（不泄露未发表内容）+ 公开指标检索（journal 名 + 广义领域词）。
评分权重：主题契合 35% · 领域认可 25% · 指标/分区 20% · 工作量/风险 15% · 专题 5%。

## 一、Recommendation Summary（前三目标）
1. **Bioinformatics (Oxford) — 首选主投**。计算方法 + scRNA 应用的"本家"刊；GRN/扰动网络方法常年见于此（见相似文章 GRIT）。IF 5.4 / Q1 / CAS 大类生物学 2区。要求"真实生物数据 + 与 SOTA 比较 + 软件可用"——我们三项均满足（真实 GEO 数据、GEARS 基准、GitHub 代码），desk-reject 风险低于 Patterns。
2. **Genome Biology — 冲刺档（高 IF）**。IF 9.4 / 5年 16.3 / CAS 大类生物学 1区 Top / 全 OA。明确收"Methodology"且含 genomics of disease + network biology，卒中应用对口味。但门槛更高，投前**必须先修 C1/C2/C3（CellChat 口径）**。
3. **PLOS Computational Biology — 稳妥备份**。IF 3.6 / Q1 / CAS 2区 / 全 OA。相似文章 IGNITE 证明此类"GRN 推断 + 虚拟扰动"方法直接对口。风险：Methods 论文要求"广泛采用前景"，新法需强调普适性（稿件 Bigger Picture 已覆盖 development/cancer/immunology）。

## 二、Ranked Journal Table（按综合分排序）

| 期刊 | 出版 | IF2024 | JCR | CAS(公源,待院校确认) | 主题契合 | 领域认可 | 指标 | 风险/工作量 | 专题 | **综合** | 建议 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Bioinformatics** | OUP | 5.4 | Q1(M&C Biol 8/67) | 大类生物 2区 | 95 | 90 | 75 | 85 | 0 | **83.5** | 主投 |
| **Genome Biology** | BMC/SN | 9.4 | Q1 | 大类生物 1区 Top | 85 | 95 | 95 | 60 | 0 | **81.5** | 冲刺 |
| **PLOS Comp Biol** | PLOS | 3.6 | Q1 | 大类生物 2区 | 88 | 80 | 60 | 70 | 0 | **73.3** | 备份 |
| **Cell Systems** | Cell Press | 7.7 | Q1 | 大类生物 1区 | 75 | 88 | 82 | 55 | 0 | **72.9** | 备份 |
| **Briefings in Bioinf** | OUP | 7.7 | Q1 | 大类生物 2区 | 65 | 85 | 80 | 50 | 0 | **67.5** | 不主投(综述刊) |

> CAS 分区来自公开聚合源，标注"needs institutional confirmation"。Cell Systems 5年 IF 11.2、但年发文<100、编辑会筛"系统层是否改变生物学结论"——本稿偏 interpretability/benchmark，有"两层并行"误读风险。

## 三、Similar Articles（强目标各 2–3 篇）
- **Bioinformatics**：
  - Lamoline et al. *Dynamic GRN inference from single-cell data using optimal transport* (GRIT), Bioinformatics 2025, doi:10.1093/bioinformatics/btaf394 — **同域**：scRNA→GRN 推断方法。差距：GRIT 用 OT 拟合微分方程；我们做边级重布线的可解释性 + 因果阶梯，需在讨论中明确差异化（我们更强调 interpretability 而非预测精度）。
  - 另：本刊常年收 GRN/scRNA 方法，编辑文化"像用户评审工具是否能进工具箱"——代码可用性是硬门槛。
- **PLOS Comp Biol**：
  - Corridori et al. *Unveiling gene perturbation effects through GRN inference from scRNA* (IGNITE), PLOS Comp Biol 2026, doi:10.1371/journal.pcbi.1014067 — **几乎同题**：无先验 GRN 推断 + 虚拟 KO 模拟。差距：IGNITE 用 Ising 逆问题、我们用工件因果图 + 置换显著性 + 多模态因果三角。
  - 注意：PLOS CB 的 Methods 文要求"广泛采用前景"，投稿信须强调框架跨疾病普适性。
- **Briefings in Bioinf**（仅作佐证，非主投）：
  - Egbon et al. *Fusion of spatiotemporal and network models… single-cell perturbations* (Perturb-STNet), Briefings in Bioinformatics 2025, doi:10.1093/bib/bbaf277 — 单细胞扰动 + 网络模型，主题近但本刊以综述为主，原创方法稿易因"文章类型不符"被拒。

## 四、Open Special Issues
- **Genome Biology**："Experimental and computational methods to study organoids"(截止 2026-07-31)、"Enhancer–promoter interactions"(2026-08-25) — **均非卒中/GRN 主题，不适用**。
- 其余候选无直接相关专题征稿。结论：**无对口专题**，按常规 Research Article / Methodology 投。

## 五、Revision Checklist（投前必修）
### Desk-reject 阻断项
- [ ] **代码公开可用**：Bioinformatics 明确要求软件 public + 可安装 + 文档。当前 GitHub 仓库 `ming13333/tsc-gnn` 须设为 **public** 且含 README + 环境文件（此前 SSH 公钥未配、未 push）。**这是 Bioinformatics 的硬门槛，优先于一切。**
- [ ] **真实数据声明**：稿件 Methods 2.1 已列 GEO/LINCS 真实数据，满足"非模拟验证"要求；确认 Data Availability 段给出所有 accession。

### 范围/框架
- [ ] **C1/C2/C3（CellChat 口径）**：§3.9 "24h→2d→14d 三时轴"须如实披露（24h 仅 3/86 条、22 一致对 0 涉 24h）；"tested 117 LR" 改"117 中 46 对通过门控、产 86 条"。**GB/Cell Systems 尤其会被此绊**。
- [ ] **与 SOTA 基准**：Bioinformatics 要求对比 state-of-the-art。现有 GEARS 基准（§3.1）够；若投 Bioinformatics 建议补 scGPT/scFoundation 作为基础模型基线的一行对比，防 reviewer 挑剔。

### 统计/可复现
- [ ] 置换检验 n_perm=200（最小 p=0.005）已在 §2.3 说明；确认 pooled-FDR 流程在文稿与代码一致。
- [ ] 90-config 口径（4/90 better、0 worse、86 n.s.）与 `robustness_results.csv` 一致（已核验）。

### 文章类型/长度
- [ ] Bioinformatics 可用 Original Paper 或 Application Notes（2页工具文，过短不适合本稿全框架）→ 选 **Original Paper**。
- [ ] Genome Biology 用 **Methodology/Research Article**；其格式首投灵活（flexible formatting）。

## 六、直接投稿策略
**主投 Bioinformatics Original Paper** → 若被拒再投 **Genome Biology**（先修 C1/C2/C3）→ 仍不顺则 **PLOS Comp Biol**（最稳，对口 IGNITE 类）。
代码公开是 Bioinformatics 通关前提，建议**下一步立即**：(a) 修 C1/C2/C3 重嵌 docx；(b) 确认 GitHub 仓库 public + 补 README/环境；(c) 出 Bioinformatics Cover Letter + 调整 Declarations。
