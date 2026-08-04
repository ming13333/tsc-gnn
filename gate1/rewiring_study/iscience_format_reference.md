# iScience 研究论文格式参考

**来源论文**: "A unique malignant cell type per patient tumor encoded in each cancer cell transcriptome"
**DOI**: 10.1016/j.isci.2026.115139
**期刊卷期**: iScience, Volume 29, Issue 4, 17 April 2026

---

## 一、顶层结构（按出现顺序）

```
Title
Authors + Affiliations
Highlights (3 个 bullet points)
Summary (即 Abstract，无 Structured 子标题)
Graphical Abstract (一张总结图)
Subject areas (关键词标签)
Introduction
Results (4 个子标题)
Discussion
Limitations of the study  ← 独立章节
Resource availability
  ├── Lead contact (段落)
  ├── Materials availability (段落)
  └── Data and code availability (3 个 bullet points)  ← 注意！
Acknowledgments
Author contributions
Declaration of interests
Declaration of generative AI and AI-assisted technologies
STAR★Methods
  ├── Key resources table (三列表格: REAGENT | SOURCE | IDENTIFIER)
  ├── Experimental model and study participant details
  ├── Method details (含下级子部分)
  └── Quantification and statistical analysis
Supplemental information (4 个文件列表)
References (方括号数字 [1], [1,2,3])
```

---

## 二、关键格式特征

### 1. Highlights（3 bullet points）
```text
- • 第一点
- • 第二点
- • 第三点
```

### 2. 参考文献引用格式
正文内引用：**方括号数字** `[1]`, `[1,2,3]`, `[5,7,8–10]`  
**不是** 上标 `^1^` 格式！

### 3. Resource Availability → Data and Code Availability 格式（关键！）
这是 **唯一使用 bullet points** 的部分：

```
### Data and code availability
- • [数据声明]: 列出所有 GEO accession numbers 及其他数据来源。
- • [代码声明]: 说明原始代码位置（DOI/Supplemental）。
- • Any additional information required to reanalyze the data reported in this 
  paper is available from the lead contact upon request.
```

每项是**完整句子段落**形式，不是短语。

Lead Contact 和 Materials Availability 使用**段落**（非 bullet points）。

### 4. STAR Methods 结构
```
Key resources table (三列: REAGENT | SOURCE | IDENTIFIER)
  └── 表格按类别分组（大写类别标题行），组内项目用分号分隔
Experimental model and study participant details
Method details
  └── 含多个子部分（如 Data acquisition, Unsupervised grouping analyses, ...）
Quantification and statistical analysis
```
**注意**：STAR Methods 中**没有**单独的 Resource Availability 子部分（已在主文）。

### 5. 图片引用
正文中使用括号格式：`(Figure 1A)`, `(Figures 2A–2D)`, `(Figure S1)`
图例格式：`Figure X. ` 后跟完整描述句

### 6. 论文样式
- 无独立 Abstract/TOC blurb/Keywords 等老式 Cell Press 块
- 无 Conclusion 独立章节（Discussion + Limitations 包含总结功能）
- 作者贡献使用 CRediT 分类法
- AI 声明单句: "No AI was used during the realization of this work."

---

## 三、对比 TSC-GNN v10 现状 → 需改动

| 特征 | iScience 标准 | v10 现状 | 操作 |
|------|-------------|---------|------|
| Highlights | 3 个 bullet points | 无 | **新增** |
| 引用格式 | `[1]` 方括号 | `^1^` 上标 | **全文替换** |
| D&C Availability | 3 bullet points | 连续段落 | **重构** |
| Limitations | 独立章节 | 在 4.4 内 | **拆出** |
| Conclusion | 无独立章节 | 有 | 合并或保留 |
| STAR Methods | KRT → Exp Model → Methods → Quant | 含 Resource Availability 子段 | **去重** |
| Graphical Abstract | 一张图 | 无 | 另做 |
