# BMC Bioinformatics 投稿包（`BMC_submission_package/`）

生成时间：2026-12-15 14:10（**封面信按审稿意见重写 + 两处口径核销**：封面信首段改为 9.14× vs 9.23× 的匹配随机对照叙事，删去 4/90、Jaccard、65%、12v12 估算与政策引语；正文改 p=0.086 归属（实为 EC 分层 1.5×，全细胞为 2/70）、strict `>` 口径 3 处、BH 表述 3 处、残余与深度伪对照措辞）｜ 源稿：`manuscript_bmc_v1.md`（20,384 词 / 64 文献 / 摘要 338 词 / 9 图 / 2 表）+ `Supplementary_BMC_v1.md`

**署名（2026-12-12 定）**：两位作者，Wenwu Huang（第一作者，ORCID 0009-0008-8080-8777）、Ming Luo（通讯作者，ORCID 0009-0005-4834-179X，lm962272@gmail.com）。原 Yimin Mei、Wangyang Ye 已从作者列表移除，CRediT 贡献声明按两人重写。

## 一、包内容与投稿系统对应字段

| 文件 | 投稿系统字段 | 说明 |
|---|---|---|
| `01_Manuscript_BMC_v1.docx` | Manuscript（主文件） | 含标题页（两位作者、ORCID、邮箱、通讯作者）、摘要、正文、Methods（含 AI 使用披露）、Declarations（含图件原创声明）、64 条参考文献、图例；9 张图按 14–15 cm 内嵌供审阅 |
| `02_Additional_file_1.docx` | Additional file 1 | 补充图 S1–S2 + 表 S1–S14（S2 为完整 24 项检验；**S14 为匹配先验与深度审计**）+ 补充正文 S1–S4（**已补实体内容，非占位**）；不把图注与表注拆成单独文件 |
| `Additional_file_2_edges_2d_sham_vs_2d_stroke.csv` | Additional file 2 | 处理对比 per-edge 全表（3,697 可估边，含 r_A/r_B、ΔW_z/r、pooled ΔW、p_exact、BH q） |
| `Additional_file_3_edges_2d_stroke_vs_14d_stroke.csv` | Additional file 3 | 时间对比 per-edge 全表（4,289 边） |
| `Additional_file_4_edges_2d_sham_vs_14d_stroke.csv` | Additional file 4 | 14 d 节点损伤对比 per-edge 全表（3,745 边，W2c） |
| `Additional_file_5_matched_priors.csv` | Additional file 5 | Figure 9 / Table S14 的 4,600 个匹配随机先验 fold 值（9 个对照 × 各自随机集数，含真实 fold 与 E） |
| `03_Cover_Letter.txt` | Cover letter（文本框粘贴） | **2026-12-15 版（首行日期 15 December 2026）**：纯文本，`**` `*` `#` 残留 0；`03_Cover_Letter.md` 为源。首段 = 965 vs 105.6（9.14×）落在 400 匹配随机（9.23×，p=0.66）内；不再含 4/90、Jaccard、65%、43 边、政策引语与“事前固定”承诺 |
| `Figures/Fig1–9.eps` `.tif` | Figure files | 主图 9 张，EPS 为矢量（首选），TIFF 为位图备用 |
| `Figures/FigS1–S2.eps` `.tif` | Figure files | 补充图 2 张；若并入 Additional file 则不必单独上传 |

## 二、数字卡（与稿件逐项一致）

- 正文 **20,384 词**；Abstract→Conclusions **14,084 词**；摘要 **338 词**（限 350）；关键词 7 个
- 图 **9** 张、表 **2** 张、参考文献 **64** 条（Vancouver，编号 1–64，正文全部引用、无缺号、编号严格按首次出现顺序；脚本 `renumber_refs_a_route.py` 自检 1..64 连续）
- 附加文件 **5** 个（Additional file 1 = 补充材料 docx；2–4 = per-edge CSV；**5 = 匹配随机先验 fold 序列**）。文字改动后行号整体漂移，`review_packet.md` 第 4 节已按 42 条锚点重生成（末行 L421）
- 一级章节 10 个（Abstract / Background / Results / Discussion / Conclusions / Methods / List of abbreviations / Declarations / References / Figure legends）
- 一致性校验：`check_packet.py` **105 项全通过**（42 行锚点 + 数值卡 + 路径）

## 三、图件规格

| 文件 | EPS 版面（矢量） | TIFF（位图备用） |
|---|---|---|
| `Fig1.eps` / `Fig1.tif` | 159×123 mm | 1873×1446 px, 300 dpi → 159×122 mm |
| `Fig2.eps` / `Fig2.tif` | 179×83 mm | 2113×978 px, 316 dpi → 170×79 mm |
| `Fig3.eps` / `Fig3.tif` | 184×176 mm | 2168×2075 px, 324 dpi → 170×163 mm |
| `Fig4.eps` / `Fig4.tif` | 161×86 mm | 1900×1015 px, 300 dpi → 161×86 mm |
| `Fig5.eps` / `Fig5.tif` | 206×80 mm | 2429×948 px, 363 dpi → 170×66 mm |
| `Fig6.eps` / `Fig6.tif` | 186×88 mm | 2194×1036 px, 328 dpi → 170×80 mm |
| `Fig7.eps` / `Fig7.tif` | 151×177 mm | 1780×2092 px, 300 dpi → 151×177 mm |
| `Fig8.eps` / `Fig8.tif` | 158×190 mm | 1860×2244 px, 300 dpi → 157×190 mm |
| `Fig9.eps` / `Fig9.tif` | 170×130 mm | 2826×2152 px, 422 dpi → 170×130 mm |
| `FigS1.eps` / `FigS1.tif` | 100×101 mm | 1178×1192 px, 300 dpi → 100×101 mm |
| `FigS2.eps` / `FigS2.tif` | 225×223 mm | 5315×5262 px, 794 dpi → 170×168 mm |

EPS 由 SVG 矢量重渲染（cairo 1.18.4，PostScript Level 2，**无嵌入位图**），版面 >170 mm 的（Fig3、Fig5、Fig6）由排版按整栏缩放，矢量缩放无损失。TIFF 为 LZW 压缩、不重采样像素；dpi 元数据按"打印至 ≤170 mm 整栏"写入，故各图 dpi 不同但物理宽度一致。

## 三之二、2026-12-13 第二轮质控记录

**去 AI 痕迹（14 处，行数 390 未变，行号锚点零漂移）**

| 类型 | 处数 | 处理 |
|---|---|---|
| `serves as` | 3 → 0 | 改 `is`（Ischemic stroke is the proof-of-concept / is the noise control / is the within-animal control） |
| `rather than` 长对仗 | 59 → 50 | 改 `, not ...` 短对比（annotation substrate / conjecture / sequencing libraries / reconstructed / recorded / under-powered 六处） |
| 冗余 `therefore` | 20 → 16 | 删 4 处不承担推导的（EC1 报告、re-estimated、took the null、heterogeneity attenuates） |
| 段尾三重排比 | 1 段 | Discussion L168 结尾 "in unit of analysis / in model system / in temporal resolution" 三连 `rather than` 改为三句长短不一的陈述 |

守则：每处断言唯一命中、数字多重集不变、行数不变（脚本 `deai_pass_bmc.py`，备份 `manuscript_bmc_v1.md.bak_pre_deai3_20261213`）。
本轮实测仍为 0 的高频 AI 标志：`Taken together` / `In other words` / `Collectively` / `Overall,` / `It is important to note` / 段首 `Notably|Additionally|Critically`。

**Crossref 核验（58/58）**

- 新脚本 `crossref_remap_bmc.py`：不依赖旧 `doi_table.md` 的编号，直接以整行 `query.bibliographic` 检索，题名覆盖率 ×0.65 + 第一作者姓 ×0.2 + 年份±1 ×0.15 打分，压低预印本权重。
- 结果：**58 条著录信息（题名/年/卷/起始页）全部与 Crossref 一致，0 处需改稿**。表见 `crossref_check/doi_table_bmc.md`，报告见 `report_bmc.md`。
- 关键更正：第 3 条 Garcia-Bonilla 原检索命中同名 bioRxiv 预印本（10.1101/2023.03.31.535150），正式版为 **10.1038/s41590-023-01711-x**（Nat Immunol 2024;25:357-370），与稿件一致。
- 另 7 条（7/8/27/35/54/55 及已并入的 41）为 online-first 与印本年份差 1 年，稿件取印本年、卷号一致，无需改。
- **旧 `crossref_check/doi_table.md` 已作废**：其编号映射停留在 12-11 之前，稿件重编号后未同步，会给出 38 条假警报，勿再使用。

## 三之三、2026-12-14 A 路线（论证定位变更，非数字微调）

- **撤下**：9.1× / 6.8× / 2.5× / 1.8× 四个边集超额，以及"治疗是时间的 7 倍"与第二节点 7.0× 的论证。
- **加上**：`### Matched-prior and depth controls`（Results）、`### Matched-prior, normalisation and depth-matching controls`（Methods）、Fig 9、Table S14、Additional file 5、Table 1 note (b)(c)。
- **改写**：标题、摘要 Results/Conclusions、Reporting conventions、原 L47–L50、时序小节首句、Table 1 的 L0/L1/L2 三行、Discussion 第三/第四条贡献与 Edge instability 节、Limitations 的时间轴段 + 新增"审计的边界"段、Conclusions、Availability、封面信。
- **撤回的第二个数字**：L2 的 marker 富集 OR 15–110；改为 70 个靶基因中 1 个少突 marker（OR 49.5，匹配零分布 p = 0.025），神经元与小胶质 marker 0/70（p = 1.00），脚本 `l2_marker_null.py`。
- **新文献 6 条**（Zimmerman / Squair / Hafemeister / Townes / Luecken / Yang）已 Crossref 核验（DOI 均对上），全文重编号 58 → 64。

## 四、尚未完成 / 需你确认

1. ~~**Cover letter 需粘贴后清标记**~~ **已完成（2026-12-13；2026-12-15 重写）**：`03_Cover_Letter.txt` 标记残留 0；日期已改为 15 December 2026。**遗留**：若实际提交日不同请改首行；信中引用的 GitHub tag v1.1.3 与 Zenodo concept DOI 在提交前需按 `MEMORY.md §7` 核实（v1.1.3 尚未上 Zenodo）。
2. **科研处书面确认分区口径**（BMC Bioinformatics 2025 升级版 4 区 / 2026 新锐版 3 区）。
3. ~~**ORCID 与通讯作者邮箱**~~ **已完成（2026-12-12）**：标题页已列两位作者 ORCID，通讯作者为 Ming Luo（lm962272@gmail.com），标题页、致谢、封面信三处一致。投稿系统内仍需逐位作者手工录入 ORCID（系统不读稿件）。
4. ~~**图片版权/许可声明**~~ **已完成（2026-12-12）**：Declarations 的 Availability 段已加“所有图均由作者由数据生成或原创矢量绘制，未复制第三方图像”一句。
5. **Suggested reviewers**：BMC 可选填，未准备。
