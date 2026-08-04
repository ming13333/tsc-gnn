# 扩展期刊匹配报告（10 本）— Patterns desk reject 后转投筛选

**稿件**：*Recovering Temporal Regulatory Rewiring: An Interpretable Graph-Based Virtual Perturbation Framework Applied to Ischemic Stroke*
**性质**：纯计算方法学（无湿实验）+ 真实公共 scRNA-seq 数据 + GitHub 开源代码；诚实核心结论 = 图方法预测不优于线性（4/90 显著），价值在**可解释的边级重布线**。
**生成日期**：2026-07-30 ｜ 数据来源：各刊官网/Clarivate JCR 2024/X-MOL/LetPub/Ablesci/Enterscholar（指标以 2024 JCR 为准，部分含 2025 实时值）。

---

## 一、10 本期刊指标总表（影响因子 / 发文量 / 分区 / OA / APC）

| # | 期刊 | 出版方 | IF2024 | JCR Q / 中科院 | 年发文量 | OA 模式 | APC(约) | 对口方法+scRNA? |
|---|------|--------|--------|---------------|----------|---------|---------|----------------|
| 1 | **Bioinformatics (Oxford)** | OUP / ISCB | **5.4** | Q1 / 大类生物 2–3区 | **≈730** | 混合（81% Gold OA） | OA $3.8k(可选) | ★★★★★ 本家刊 |
| 2 | **Genome Biology** | BMC/SN | **9.4** | Q1 / 1区 Top | **≈320–440** | 全 OA (99%) | $4.4k | ★★★★☆ 方法+生物学洞见 |
| 3 | **PLOS Computational Biology** | PLOS / ISCB | **3.6–3.8** | Q1(计生) / 2区 | **≈740** | 全 OA (CC BY) | $2,655 | ★★★★★ 方法刊，明言"无需实验验证" |
| 4 | **Nucleic Acids Research (NAR)** | OUP | **13.1** | Q1 / 2区 Top | **≈1,250** | 混合(93–99% OA) | OA $4.5k(可选) | ★★★★☆ 设 Computational biology + Methods Online |
| 5 | **BMC Bioinformatics** | BMC/SN | **3.3** | Q2–Q3 / 非 Top | **≈600–900†** | 全 OA | $2.29k | ★★★★★ 范围完全吻合(算法/软件/工具) |
| 6 | **Cell Systems** | Cell Press | **7.7** | Q1 / 1区 | **≈90–110** | 可选 OA(24–32%) | OA $5.2k(可选) | ★★★★☆ 系统生物/工具资源，同社需防 desk reject |
| 7 | **GigaScience** | OUP/BGI | **3.9** | Q1(综合) / 2区 | **≈110–120** | 全 OA(Diamond) | $2,512 | ★★★★☆ 开放数据/可复现导向 |
| 8 | **Genome Medicine** | BMC/SN | **11.2** | Q1 / 1区 | **≈140–150** | 全 OA (99%) | $4.4k | ★★★☆☆ 偏临床转化，收 methodology |
| 9 | **BMC Genomics** | BMC/SN | **3.7** | Q2–Q3 / 非 Top | **≈900–1,000†** | 全 OA | $2.29k | ★★★☆☆ 基因组/转录组方法 |
| 10 | **Scientific Reports** | Springer Nature | **3.9** | Q1(综合) / 3区 | **≈22,000+** | 全 OA | $2,590 | ★★☆☆☆ 广谱保底，无聚焦 |

> † BMC Bioinformatics / BMC Genomics 的精确年发文量在检索中未取到干净值，按 BMC 系列大体量估算；其余均为检索所得。
> IF 冲突说明：NAR 个别来源列 2024=16.6（实为 2023 值），采用 x-mol/bioxbio/enterscholar 一致的 **13.1**；Cell Systems 采用 2024 JCR **7.7**（scijournal 的 6.01 为 2025 估算值）。

---

## 二、综合评分排名（journal-finder 默认权重：主题 35% / 认可度 25% / 指标 20% / 低风险 15% / 专题 5%）

| 排名 | 期刊 | 主题 | 认可 | 指标 | 低风险 | 专题 | **综合分** | 建议 |
|---|------|------|------|------|--------|------|-----------|------|
| 1 | Bioinformatics | 95 | 90 | 70 | 85 | 60 | **85.5** | 🟢 主投 |
| 2 | Genome Biology | 85 | 95 | 88 | 55 | 70 | **82.9** | 🟡 冲刺(修 C1/C2/C3) |
| 3 | PLOS Comp Biol | 92 | 85 | 62 | 88 | 65 | **82.3** | 🟢 主投(友好) |
| 4 | NAR | 82 | 95 | 92 | 45 | 80 | **81.6** | 🟡 高分挑战 |
| 5 | BMC Bioinformatics | 90 | 70 | 58 | 92 | 75 | **78.2** | 🟢 稳妥 |
| 6 | Cell Systems | 78 | 92 | 82 | 50 | 65 | **77.5** | 🟡 同社谨慎 |
| 7 | GigaScience | 80 | 68 | 64 | 85 | 70 | **74.1** | 🟢 可复现叙事契合 |
| 8 | Genome Medicine | 62 | 90 | 90 | 50 | 70 | **73.2** | 🟠 偏临床，次选 |
| 9 | BMC Genomics | 70 | 68 | 60 | 88 | 70 | **70.2** | 🟠 次选 |
| 10 | Scientific Reports | 50 | 80 | 65 | 90 | 70 | **67.5** | ⚪ 保底 |

---

## 三、逐刊适配说明（与本稿的契合点 / 风险）

1. **Bioinformatics (Oxford)** — 计算方法+scRNA 的"本家"。ISCB 官方刊，设 Application Notes / Method 栏目；GRN 推断(GRIT)、GRN+虚拟扰动(IGNITE) 类文章直接对口。要求真实数据+对比 SOTA+软件可用，我们三项满足。**硬门槛**：GitHub 仓库须 public+README+环境文件。
2. **Genome Biology** — 高分 OA，收 methods & software tools；跨物种(mouse→human) L3 + CellChat 可撑生物学叙事。**风险**：门槛高、接受慢(~270d)，**投前必修 C1/C2/C3**。
3. **PLOS Computational Biology** — ISCB 姊妹刊，明确 "experimental validation not required"，对纯计算方法最友好；CC BY 全 OA。**最省心主投之一**。
4. **NAR** — 有 Computational biology 栏目 + NAR Methods Online + 每年 7 月 Web Server issue，方法友好且 IF 高。**风险**：本质是核酸分子刊，竞争激烈、bar 极高。
5. **BMC Bioinformatics** — 收稿范围逐字吻合（novel computational algorithms, software, models, tools, ML/AI for biological data）；首决快(5d)、接受率高、APC 低。**最稳妥落地选择**。
6. **Cell Systems** — Cell Press 同社，比 Patterns 更偏机制/系统，"broadly useful tools or resources" 契合 benchmark 定位。**风险**：同社 desk-reject 文化，且年发文仅~100，送审难。
7. **GigaScience** — 以 open/FAIR data + reproducibility + utility 为发表标准，与我们的可复现主轴高度契合；有 "Simulated and synthetic data" 专题征稿。**注意**：2025-09 BGI 撤掉国际编辑/策展团队，声誉有小幅不确定性。
8. **Genome Medicine** — neurogenomics / precision medicine 方向契合卒中，且收 methodology/software。**偏临床转化**，本稿方法重、转化轻，匹配度一般；IF 虽高但非最优落点。
9. **BMC Genomics** — 基因组/转录组+novel methods；体量大、易中。**偏 wet-genomics**，纯计算方法略显错位。
10. **Scientific Reports** — 广谱 Nature 子刊，33% 接受率、送审稳；但无领域聚焦，难以凸显方法贡献，**仅作保底**。

---

## 四、投前必修（跨刊通用，非新计算）

- **C1/C2/C3（CellChat 口径）**：§3.9 "24h 仅 3/86 条、三时轴实为 2d↔14d" + "117→46 LR 对" 须如实修订，否则 GB/Cell Systems/NAR 任一都会被同一处绊倒。
- **GitHub 公开化**：Bioinformatics/NAR 的软件可用性硬要求——仓库须 public + README + requirements/environment 文件。当前 SSH 公钥未配、未 push，需先解决。
- **Declaration of interests 小节**须补进稿件（DI 表单已生成）。
- **23 条 DOI pending** 需复核（Crossref/PubMed E-utilities）。

---

## 五、推荐路径

- **首选双投组合**：Bioinformatics（主）+ PLOS Computational Biology（并行友好备选）——两刊均为方法本家、对纯计算宽容、desk-reject 风险显著低于 Patterns。
- **冲刺**：Genome Biology（修 C1/C2/C3 后）。
- **高分挑战**：NAR（若想冲 IF，需强化方法新颖性论述）。
- **保底**：BMC Bioinformatics / GigaScience（稳妥落地）。
- **不主投**：Scientific Reports（除非前序全拒）。

> 报告：`JOURNAL_MATCH_2026-07-30.md`（前次 5 刊版）已扩展为本次 10 刊版。
