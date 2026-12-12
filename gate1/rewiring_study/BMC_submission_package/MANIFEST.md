# BMC Bioinformatics 投稿包（`BMC_submission_package/`）

生成时间：2026-12-12 15:55 ｜ 源稿：`manuscript_bmc_v1.md`（18,134 词 / 58 文献 / 摘要 342 词）+ `Supplementary_BMC_v1.md`

**署名（2026-12-12 定）**：两位作者，Wenwu Huang（第一作者，ORCID 0009-0008-8080-8777）、Ming Luo（通讯作者，ORCID 0009-0005-4834-179X，lm962272@gmail.com）。原 Yimin Mei、Wangyang Ye 已从作者列表移除，CRediT 贡献声明按两人重写。

## 一、包内容与投稿系统对应字段

| 文件 | 投稿系统字段 | 说明 |
|---|---|---|
| `01_Manuscript_BMC_v1.docx` | Manuscript（主文件） | 含标题页（两位作者、ORCID、邮箱、通讯作者）、摘要、正文、Methods（含 AI 使用披露）、Declarations（含图件原创声明）、58 条参考文献、图例；8 张图按 14–15 cm 内嵌供审阅 |
| `02_Additional_file_1.docx` | Additional file 1 | 补充图 S1–S2 + 表 S1–S13（**S2 已扩为完整 24 项检验**）+ 补充正文 S1–S4（**已补实体内容，非占位**）；不把图注与表注拆成单独文件 |
| `Additional_file_2_edges_2d_sham_vs_2d_stroke.csv` | Additional file 2 | 处理对比 per-edge 全表（3,697 可估边，含 r_A/r_B、ΔW_z/r、pooled ΔW、p_exact、BH q） |
| `Additional_file_3_edges_2d_stroke_vs_14d_stroke.csv` | Additional file 3 | 时间对比 per-edge 全表（4,289 边） |
| `Additional_file_4_edges_2d_sham_vs_14d_stroke.csv` | Additional file 4 | 14 d 节点损伤对比 per-edge 全表（3,745 边，W2c） |
| `03_Cover_Letter.md` | Cover letter（文本框粘贴） | 系统为纯文本输入框，从 md 粘贴后需去掉 `**`/`#` 标记 |
| `Figures/Fig1–8.eps` `.tif` | Figure files | 主图 8 张，EPS 为矢量（首选），TIFF 为位图备用 |
| `Figures/FigS1–S2.eps` `.tif` | Figure files | 补充图 2 张；若并入 Additional file 则不必单独上传 |

## 二、数字卡（与稿件逐项一致）

- 正文 **18,134 词**；Abstract→Conclusions **12,411 词**；摘要 **342 词**（限 350）；关键词 7 个
- 图 **8** 张、表 **2** 张、参考文献 **58** 条（Vancouver，编号 1–58，正文全部引用、无缺号、编号严格按首次出现顺序）
- 附加文件 **4** 个（Additional file 1 = 补充材料 docx；2–4 = per-edge CSV），正文与 S12 注释均已改为指向它们
- 一级章节 10 个（Abstract / Background / Results / Discussion / Conclusions / Methods / List of abbreviations / Declarations / References / Figure legends）
- 一致性校验：`check_packet.py` **101 项全通过**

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
| `FigS1.eps` / `FigS1.tif` | 100×101 mm | 1178×1192 px, 300 dpi → 100×101 mm |
| `FigS2.eps` / `FigS2.tif` | 225×223 mm | 5315×5262 px, 794 dpi → 170×168 mm |

EPS 由 SVG 矢量重渲染（cairo 1.18.4，PostScript Level 2，**无嵌入位图**），版面 >170 mm 的（Fig3、Fig5、Fig6）由排版按整栏缩放，矢量缩放无损失。TIFF 为 LZW 压缩、不重采样像素；dpi 元数据按"打印至 ≤170 mm 整栏"写入，故各图 dpi 不同但物理宽度一致。

## 四、尚未完成 / 需你确认

1. **Cover letter 需粘贴后清标记**：`03_Cover_Letter.md` 带 Markdown 粗体；系统文本框不解析，粘贴前需转纯文本。
2. **科研处书面确认分区口径**（BMC Bioinformatics 2025 升级版 4 区 / 2026 新锐版 3 区）。
3. ~~**ORCID 与通讯作者邮箱**~~ **已完成（2026-12-12）**：标题页已列两位作者 ORCID，通讯作者为 Ming Luo（lm962272@gmail.com），标题页、致谢、封面信三处一致。投稿系统内仍需逐位作者手工录入 ORCID（系统不读稿件）。
4. ~~**图片版权/许可声明**~~ **已完成（2026-12-12）**：Declarations 的 Availability 段已加“所有图均由作者由数据生成或原创矢量绘制，未复制第三方图像”一句。
5. **Suggested reviewers**：BMC 可选填，未准备。
