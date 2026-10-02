# -*- coding: utf-8 -*-
"""apply_detection_filter.py — 把「检出率过滤」施加到稿件原始 rewiring 结果上。

目的：量化返修影响面 —— 稿件 Table 1 / Fig 3 里 8/28/19/36 条显著边，
      在加入检出率过滤后还剩多少？哪些旗舰边必须撤下？

判定规则（与 `返修发现_v2` 一致）：
  边 (TF u → target v) 在转移 (t1→t2) 上，
  若 min{ det(u,t1), det(u,t2), det(v,t1), det(v,t2) } < min_detect，
  则判为 **not estimable**，从显著集中剔除。
  det(g,t) = 基因 g 在时间点 t 的非零细胞占比（在**全量缓存**上算，比子样本稳）。

输入：
  --csv    逐边结果（默认 `_flagship_audit_full.csv`，保真复现版）
  --cache  带元数据的缓存（默认 `rewiring_doro_cache_ct_*`）
输出：
  detection_filter_result.json / detection_filter_report.md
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

FLAGSHIP = [
    ("sham", "24h", "Tbx21", "Cxcr3", -0.21),
    ("24h", "2d", "Sox2", "Lsamp", +0.86),
    ("24h", "2d", "Sox10", "Ank3", +0.74),
    ("2d", "14d", "Sox10", "Plp1", +0.51),
    ("2d", "14d", "Hey2", "Acta2", +0.59),
    ("sham", "14d", "Sox9", "Hapln1", +0.79),
    ("sham", "14d", "Sox10", "Plp1", +0.42),
]


def load_ct():
    from build_cache_ct import load_ct_cache
    return load_ct_cache(load_X=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(HERE, "_flagship_audit_full.csv"))
    ap.add_argument("--min-detect", type=float, default=0.01)
    a = ap.parse_args()

    print("=" * 78)
    print(f"检出率过滤：{os.path.basename(a.csv)}  (min_detect={a.min_detect:.1%})")
    print("=" * 78)

    df = pd.read_csv(a.csv)
    print(f"[in] {df.shape[0]} 条边 × {df.shape[1]} 列")

    d = load_ct()
    X = d["X"]
    genes = [str(g) for g in d["genes"]]
    tl = np.asarray(d["time_label"])
    n = len(tl)
    gidx = {str(g).lower(): i for i, g in enumerate(genes)}

    # ── 逐基因逐时间点检出率（全量）──
    print("[detect] 计算全库逐基因检出率 ...", flush=True)
    det = {}
    for t in sorted(set(tl)):
        m = (tl == t)
        det[t] = (np.asarray(X[m]) != 0).sum(axis=0) / max(int(m.sum()), 1)
        print(f"   {t:5s} n={int(m.sum()):6d}")

    def rate(gene, t):
        i = gidx.get(str(gene).lower())
        return np.nan if i is None else float(det[t][i])

    # ── 标注 ──
    for (t1, t2) in TRANSITIONS:
        md, est = [], []
        for _, r in df.iterrows():
            v = min(rate(r["tf"], t1), rate(r["tf"], t2),
                    rate(r["target"], t1), rate(r["target"], t2))
            md.append(v)
            est.append(bool(v >= a.min_detect) if not np.isnan(v) else False)
        df[f"min_detect_{t1}_{t2}"] = md
        df[f"estimable_{t1}_{t2}"] = est

    # ── 显著边：过滤前 / 后 ──
    print(f"\n[Part A] pooled q<0.05 显著边：过滤前 / 后")
    print(f"  {'转移':12s} {'过滤前':>7s} {'可估计边':>9s} {'过滤后':>7s} "
          f"{'被剔除':>7s} {'保留率':>7s}")
    summary = {}
    for (t1, t2) in TRANSITIONS:
        q = df[f"q_pooled_{t1}_{t2}"].values
        est = df[f"estimable_{t1}_{t2}"].values.astype(bool)
        sig = q < 0.05
        n_before = int(sig.sum())
        n_after = int((sig & est).sum())
        n_est = int(est.sum())
        keep = n_after / n_before if n_before else float("nan")
        summary[f"{t1}->{t2}"] = dict(before=n_before, estimable_edges=n_est,
                                      after=n_after, dropped=n_before - n_after,
                                      keep_rate=keep)
        print(f"  {t1+'->'+t2:12s} {n_before:7d} {n_est:9d} {n_after:7d} "
              f"{n_before - n_after:7d} {keep:7.1%}")
    tot_b = sum(v["before"] for v in summary.values())
    tot_a = sum(v["after"] for v in summary.values())
    print(f"  {'合计':12s} {tot_b:7d} {'':9s} {tot_a:7d} "
          f"{tot_b - tot_a:7d} {tot_a/tot_b:7.1%}")

    # ── 旗舰边 ──
    print(f"\n[Part B] 稿件旗舰边的可估计性")
    print(f"  {'转移':11s} {'边':18s} {'稿件ΔW':>8s} {'ΔW(raw)':>8s} "
          f"{'min检出':>9s} {'q':>9s} {'判定':>12s}")
    fs = []
    for (t1, t2, tf, tgt, claim) in FLAGSHIP:
        sel = df[(df["tf"].str.lower() == tf.lower()) &
                 (df["target"].str.lower() == tgt.lower())]
        if len(sel) == 0:
            print(f"  {t1+'->'+t2:11s} {tf+'->'+tgt:18s} {claim:+8.2f}  [不在测试集]")
            fs.append(dict(pair=f"{t1}->{t2}", edge=f"{tf}->{tgt}", claim=claim,
                           verdict="not in tested set"))
            continue
        r = sel.iloc[0]
        md = r[f"min_detect_{t1}_{t2}"]
        est = bool(r[f"estimable_{t1}_{t2}"])
        verdict = "可估计" if est else "NOT ESTIMABLE"
        print(f"  {t1+'->'+t2:11s} {tf+'->'+tgt:18s} {claim:+8.2f} "
              f"{r[f'dW_raw_{t1}_{t2}']:+8.2f} {md:9.4f} "
              f"{r[f'q_pooled_{t1}_{t2}']:9.2e} {verdict:>12s}")
        fs.append(dict(pair=f"{t1}->{t2}", edge=f"{tf}->{tgt}", claim=claim,
                       dw=float(r[f"dW_{t1}_{t2}"]),
                       dw_raw=float(r[f"dW_raw_{t1}_{t2}"]),
                       min_detect=float(md) if not np.isnan(md) else None,
                       q=float(r[f"q_pooled_{t1}_{t2}"]), estimable=est,
                       verdict=verdict))

    # ── 过滤后各转移 Top 边（供改写 Results 用）──
    print(f"\n[Part C] 过滤后各转移 Top 8 边（按 |ΔW|，仅可估计）")
    tops = {}
    for (t1, t2) in TRANSITIONS:
        est = df[f"estimable_{t1}_{t2}"].values.astype(bool)
        q = df[f"q_pooled_{t1}_{t2}"].values
        sub = df[est].reindex(
            df[est][f"dW_{t1}_{t2}"].abs().sort_values(ascending=False).index).head(8)
        print(f"\n  --- {t1} -> {t2} ---")
        lst = []
        for _, r in sub.iterrows():
            qv = float(r[f"q_pooled_{t1}_{t2}"])
            print(f"    {str(r['tf']):>8s} -> {str(r['target']):<8s} "
                  f"ΔW={r[f'dW_{t1}_{t2}']:+.3f} q={qv:.2e} "
                  f"min检出={r[f'min_detect_{t1}_{t2}']:.3f}"
                  + ("  **" if qv < 0.05 else ""))
            lst.append(dict(tf=str(r["tf"]), target=str(r["target"]),
                            dw=float(r[f"dW_{t1}_{t2}"]), q=qv,
                            min_detect=float(r[f"min_detect_{t1}_{t2}"]),
                            sig=bool(qv < 0.05)))
        tops[f"{t1}->{t2}"] = lst

    out = dict(min_detect=a.min_detect, csv=os.path.basename(a.csv),
               summary=summary, flagship=fs, top_edges=tops,
               totals=dict(before=tot_b, after=tot_a,
                           keep_rate=tot_a / tot_b if tot_b else None))
    with open(os.path.join(HERE, "detection_filter_result.json"), "w",
              encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, default=float)

    # ── 报告 ──
    L = []
    L.append("# 检出率过滤对稿件结果的影响\n")
    L.append(f"- 输入：`{os.path.basename(a.csv)}`（保真复现，显著边 8/28/19/36 与稿件一致）")
    L.append(f"- 过滤阈值：min_detect = {a.min_detect:.1%}")
    L.append("- 规则：边端点在该转移的任一时间点检出率 < 阈值 ⇒ not estimable\n")

    L.append("## 1. 显著边保留情况\n")
    L.append("| 转移 | 过滤前 q<0.05 | 可估计边数 | 过滤后 | 被剔除 | 保留率 |")
    L.append("|---|---|---|---|---|---|")
    for k, v in summary.items():
        L.append(f"| {k} | {v['before']} | {v['estimable_edges']} | "
                 f"{v['after']} | {v['dropped']} | {v['keep_rate']:.1%} |")
    L.append(f"| **合计** | **{tot_b}** | | **{tot_a}** | "
             f"**{tot_b-tot_a}** | **{tot_a/tot_b:.1%}** |")
    L.append("")

    L.append("## 2. 稿件旗舰边的可估计性\n")
    L.append("| 转移 | 边 | 稿件 ΔW | ΔW(raw) | min 检出率 | q | 判定 |")
    L.append("|---|---|---|---|---|---|---|")
    for r in fs:
        if r.get("verdict") == "not in tested set":
            L.append(f"| {r['pair']} | {r['edge']} | {r['claim']:+.2f} | | | | 不在测试集 |")
        else:
            L.append(f"| {r['pair']} | {r['edge']} | {r['claim']:+.2f} | "
                     f"{r['dw_raw']:+.2f} | {r['min_detect']:.4f} | "
                     f"{r['q']:.2e} | {r['verdict']} |")
    L.append("")

    L.append("## 3. 过滤后可用的 Top 边（供改写 Results）\n")
    for k, lst in tops.items():
        L.append(f"### {k}\n")
        L.append("| TF | target | ΔW | q | min 检出率 | 显著 |")
        L.append("|---|---|---|---|---|---|")
        for r in lst:
            L.append(f"| {r['tf']} | {r['target']} | {r['dw']:+.3f} | "
                     f"{r['q']:.2e} | {r['min_detect']:.3f} | "
                     f"{'**' if r['sig'] else ''} |")
        L.append("")

    with open(os.path.join(HERE, "detection_filter_report.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"\n[json] -> detection_filter_result.json")
    print(f"[md]   -> detection_filter_report.md")


if __name__ == "__main__":
    main()
