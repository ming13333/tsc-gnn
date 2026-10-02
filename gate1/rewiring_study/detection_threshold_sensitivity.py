# -*- coding: utf-8 -*-
"""detection_threshold_sensitivity.py — 检出率阈值该定多少？用数据回答。

背景：返修方案里用了 min_detect = 1% 的「检出率过滤」，但 1% 是本项目自定。
     本脚本量化**换阈值对结果的实际影响**，并给出「伪影边占比」随阈值的变化，
     以便把阈值选择从「惯例抄一个」变成「有依据地选一个」。

为什么不能直接抄 DE 的惯例：
  主流默认值（Seurat FindMarkers min.pct = 0.01、LIANA expr_prop = 0.1、
  Scanpy filter_genes 教程常用 min_cells = 3）都是为**差异表达/配受体**设计的，
  判据是「这个基因在该细胞群里够不够表达」。
  而本项目的问题是 **一对基因在同一时间窗内能否估计 Pearson 相关**：
  只要一端零方差，相关系数就是 0/0，代码会把未定义静默写成 0，
  经全局 PC 残差化后又可能变成很大的伪相关。⇒ 判据不同，阈值不能直接移植。

本脚本回答三个问题：
  Q1 换阈值，显著边计数怎么变？（影响面）
  Q2 换阈值，「PC 声称有耦合但 raw 不支持」的边占比怎么变？（**核心判据**）
  Q3 每个阈值对应多少非零细胞？（把百分比翻译成可解释的细胞数）

伪影签名（两档，宽严并用）：
  severe（严格）：|PC| >= 0.20 且 |raw| < 0.05
      —— PC 声称存在**实质**耦合（>0.2），而 raw 几乎为零。这是旗舰边那一类。
  any_disagree（宽松）：|PC| >= 0.05 且 ( |raw| < 0.05 或 sign(PC) != sign(raw) )
      —— 宽档会包含大量「小平效应随机翻符号」，**不是干净的伪影指标**，
         仅用于看趋势，不能单独作为判据。

输入：rewiring_doro_cache_ct_X.npy / _meta.npz（全量缓存，算检出率）
      _flagship_audit_full.csv（逐边 ΔW(PC) / ΔW(raw) / q_pooled）
输出：gene_detection_rates.csv, detection_threshold_sensitivity_report.md / .json
"""
import os
import sys
import json
import argparse
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

TRANSITIONS = [("sham", "24h"), ("24h", "2d"), ("2d", "14d"), ("sham", "14d")]
THRESHOLDS = [0.0, 0.001, 0.0025, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2]
SUBSAMPLE = 2000          # 与 run_rewiring.py 的 n_per_time 一致
FLAGSHIP = [
    ("sham", "24h", "Tbx21", "Cxcr3"), ("24h", "2d", "Sox2", "Lsamp"),
    ("24h", "2d", "Sox10", "Ank3"), ("2d", "14d", "Sox10", "Plp1"),
    ("2d", "14d", "Hey2", "Acta2"), ("sham", "14d", "Sox9", "Hapln1"),
    ("sham", "14d", "Sox10", "Plp1"),
]


def compute_detection():
    """逐基因逐时间点检出率（非零细胞占比），在全量缓存上算。"""
    from build_cache_ct import load_ct_cache
    d = load_ct_cache(load_X=True)
    X, genes = d["X"], [str(g) for g in d["genes"]]
    tl = np.asarray(d["time_label"])
    rows = {}
    print(f"[cache] X={X.shape}  genes={len(genes)}  timepoints={sorted(set(tl))}",
          flush=True)
    for t in sorted(set(tl)):
        m = (tl == t)
        rows[str(t)] = (np.asarray(X[m]) != 0).sum(axis=0) / max(int(m.sum()), 1)
        print(f"   {str(t):6s} n={int(m.sum()):7d}", flush=True)
    det = pd.DataFrame(rows, index=genes)
    det.index.name = "gene"
    return det


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(HERE, "_flagship_audit_full.csv"))
    ap.add_argument("--reuse", action="store_true",
                    help="复用已算好的 gene_detection_rates.csv")
    a = ap.parse_args()

    det_path = os.path.join(HERE, "gene_detection_rates.csv")
    if a.reuse and os.path.exists(det_path):
        det = pd.read_csv(det_path, index_col=0)
        print(f"[reuse] {det_path} {det.shape}")
    else:
        det = compute_detection()
        det.to_csv(det_path)
        print(f"[saved] {det_path} {det.shape}")

    df = pd.read_csv(a.csv)
    print(f"[in] {os.path.basename(a.csv)}: {len(df)} edges")
    low = {str(g).lower(): g for g in det.index}

    # ── 逐边逐转移的 min 检出率 ──
    for (t1, t2) in TRANSITIONS:
        r1 = det[t1].reindex([low.get(str(x).lower()) for x in df["tf"]]).values
        r1b = det[t2].reindex([low.get(str(x).lower()) for x in df["tf"]]).values
        r2 = det[t1].reindex([low.get(str(x).lower()) for x in df["target"]]).values
        r2b = det[t2].reindex([low.get(str(x).lower()) for x in df["target"]]).values
        md = np.nanmin(np.vstack([r1, r1b, r2, r2b]), axis=0)
        df[f"min_detect_{t1}_{t2}"] = md

    # ── 阈值扫描 ──
    scan = []
    for th in THRESHOLDS:
        rec = {"min_detect": th,
               "implied_nonzero_cells_per_2000": round(th * SUBSAMPLE, 1),
               "per_transition": {}, "flagship_estimable": 0, "flagship_total": 0}
        tot_before = tot_after = 0
        severe_tot = wide_tot = sig_tot = zero_tot = 0
        raw_abs_med, pc_abs_med = [], []
        for (t1, t2) in TRANSITIONS:
            md = df[f"min_detect_{t1}_{t2}"].values
            est = np.where(np.isnan(md), False, md >= th)
            q = df[f"q_pooled_{t1}_{t2}"].values
            pc = df[f"dW_{t1}_{t2}"].values
            raw = df[f"dW_raw_{t1}_{t2}"].values
            sig = q < 0.05
            n_b, n_a = int(sig.sum()), int((sig & est).sum())
            # 伪影签名（只在通过过滤的显著边里统计）
            keep = sig & est
            severe = keep & (np.abs(pc) >= 0.20) & (np.abs(raw) < 0.05)
            wide = keep & (np.abs(pc) >= 0.05) & (
                (np.abs(raw) < 0.05) | (np.sign(pc) != np.sign(raw)))
            rec["per_transition"][f"{t1}->{t2}"] = {
                "sig_before": n_b, "estimable_edges": int(est.sum()),
                "sig_after": n_a,
                "severe_share": (float(severe.sum() / n_a) if n_a else None),
                "wide_share": (float(wide.sum() / n_a) if n_a else None),
                "n_zero_detect": int((md[keep] == 0).sum()) if n_a else 0}
            tot_before += n_b
            tot_after += n_a
            severe_tot += int(severe.sum())
            wide_tot += int(wide.sum())
            sig_tot += n_a
            zero_tot += int((md[keep] == 0).sum()) if n_a else 0
            if n_a:
                raw_abs_med.extend(np.abs(raw[keep]).tolist())
                pc_abs_med.extend(np.abs(pc[keep]).tolist())
        rec["total_sig_before"] = tot_before
        rec["total_sig_after"] = tot_after
        rec["severe_share_after"] = (severe_tot / sig_tot) if sig_tot else None
        rec["wide_share_after"] = (wide_tot / sig_tot) if sig_tot else None
        rec["n_zero_detect_after"] = zero_tot
        rec["median_abs_raw_after"] = float(np.median(raw_abs_med)) if raw_abs_med else None
        rec["median_abs_pc_after"] = float(np.median(pc_abs_med)) if pc_abs_med else None
        # 旗舰边存活数
        for (t1, t2, tf, tgt) in FLAGSHIP:
            sel = df[(df["tf"].str.lower() == tf.lower()) &
                     (df["target"].str.lower() == tgt.lower())]
            if not len(sel):
                continue
            rec["flagship_total"] += 1
            v = sel.iloc[0][f"min_detect_{t1}_{t2}"]
            if not np.isnan(v) and v >= th:
                rec["flagship_estimable"] += 1
        scan.append(rec)

    out = {"csv": os.path.basename(a.csv), "thresholds": THRESHOLDS,
           "subsample": SUBSAMPLE, "scan": scan}
    with open(os.path.join(HERE, "detection_threshold_sensitivity.json"), "w",
              encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, default=float)

    # ── 报告 ──
    L = []
    L.append("# 检出率阈值敏感性分析（min_detect 该定多少）\n")
    L.append(f"- 输入：`{os.path.basename(a.csv)}`（{len(df)} 条边）+ 全量缓存检出率")
    L.append(f"- 每个时间点抽样 {SUBSAMPLE} 细胞（与 `run_rewiring.py` 一致）")
    L.append("- 严重伪影签名（**判据**）：`|PC| >= 0.20 且 |raw| < 0.05`")
    L.append("- 宽档不一致签名（**仅看趋势**）：`|PC| >= 0.05 且 ( |raw| < 0.05 或 sign(PC) != sign(raw) )`\n")
    L.append("## 1. 阈值扫描总表\n")
    L.append("| min_detect | 折算非零细胞/2000 | 可估计边(合计) | 显著边(过滤后) | "
             "**严重伪影占比** | 宽档不一致占比 | 零检出边数 | 中位 \\|raw\\| | 中位 \\|PC\\| | 旗舰边可估计 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in scan:
        n_est = sum(v["estimable_edges"] for v in r["per_transition"].values())
        sev, wid = r["severe_share_after"], r["wide_share_after"]
        sev_txt = "—" if sev is None else f"{sev:.1%}"
        wid_txt = "—" if wid is None else f"{wid:.1%}"
        raw_med, pc_med = r["median_abs_raw_after"], r["median_abs_pc_after"]
        raw_txt = "—" if raw_med is None else f"{raw_med:.3f}"
        pc_txt = "—" if pc_med is None else f"{pc_med:.3f}"
        L.append(f"| **{r['min_detect']:.2%}** | {r['implied_nonzero_cells_per_2000']:.0f} | "
                 f"{n_est} | **{r['total_sig_after']}** | {sev_txt} | {wid_txt} | "
                 f"{r['n_zero_detect_after']} | {raw_txt} | {pc_txt} | "
                 f"{r['flagship_estimable']}/{r['flagship_total']} |")
    L.append("")
    L.append("> **严重伪影** = `|PC| >= 0.20 且 |raw| < 0.05`（PC 声称实质耦合、raw 几乎为零，"
             "即旗舰边那一类）。**宽档不一致** = `|PC| >= 0.05 且 (|raw| < 0.05 或方向相反)`，"
             "含大量「小平效应随机翻符号」，**只用于看趋势，不可单独作判据**。\n")
    L.append("## 2. 逐转移的显著边计数（过滤后）\n")
    hdr = "| min_detect | " + " | ".join(f"{t1}→{t2}" for t1, t2 in TRANSITIONS) + " |"
    L.append(hdr)
    L.append("|---|" + "---:|" * len(TRANSITIONS))
    for r in scan:
        cells = " | ".join(str(r["per_transition"][f"{t1}->{t2}"]["sig_after"])
                           for t1, t2 in TRANSITIONS)
        L.append(f"| **{r['min_detect']:.2%}** | {cells} |")
    L.append("")
    L.append("## 3. 判读要点\n")
    L.append("- **严重伪影占比**是核心判据：它衡量「通过过滤的显著边里，有多少是 PC 校正"
             "在零/近零检出端点上制造出来的」。该占比随阈值升高而下降，"
             "**降到接近 0 且不再明显变化**的阈值，就是过滤的合理下限。")
    L.append("- **显著边中位 |raw|** 是第二个判据：真实耦合应当 |raw| ≈ |PC|。"
             "若中位 |raw| 远小于中位 |PC|，说明存活的显著边仍以伪影为主。")
    L.append("- 阈值不能无限提高：**可估计边数**与**显著边数**会一起下降，"
             "过高的阈值会把真实但表达偏低的边（如 TF 本身表达量低）一并剔除。"
             "因此取「伪影占比已降到平台 + 保留尽可能多的边」的平衡点。")
    L.append("")

    text = "\n".join(L) + "\n"
    text.encode("utf-8")  # 编码自检
    with open(os.path.join(HERE, "detection_threshold_sensitivity_report.md"), "w",
              encoding="utf-8") as f:
        f.write(text)
    print(text)
    print("[saved] detection_threshold_sensitivity_report.md / .json")


if __name__ == "__main__":
    main()
