# -*- coding: utf-8 -*-
"""复现拼接轴 sham→14 d 的池化残差值（−0.238），与 _flagship_audit_full.csv 逐字对照。

为什么需要这一步
----------------
稿件 L56 里那句"存活边不保号"的论证依赖一个具体数值：
池化 + PC 残差 + sham 取自 GSE174574 / 14 d 取自 GSE225948 时，Cebpb→Il1b 的
ΔW = −0.238。此前只从审计表里读到它，没有独立重建。本脚本按审计脚本
(_flagship_edge_degeneracy_audit.py) 的同一条路径从零跑一遍：

    load_ct_cache()                       # 2.8 GB memmap，X = (35,630 × 19,704) float32
    stratified_subsample(n_per_time=2000, seed=0)
    build_dorothea_grn(ABC, n_sub=4000, seed=1)
    rewiring_table(n_perm=200, seed=2, a_aff_threshold=0.5, n_pc=10)

四个 transition 一起跑（pooled FDR 跨 transition 池化，单跑会让 q 口径不同）。
输出写到 _flagship_audit_repro.csv，不覆盖原始审计表。
"""
import os
import sys
import time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RS = os.path.join(os.path.dirname(HERE), "rewiring_study")
sys.path.insert(0, RS)
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tsc_gnn"))

from build_cache_ct import load_ct_cache
from grn import build_dorothea_grn
from rewiring import rewiring_table

TRANSITIONS = [("sham", "24h"), ("24h", "2d"), ("2d", "14d"), ("sham", "14d")]
EDGES = [("Cebpb", "Il1b"), ("Jun", "Tnf"), ("Jun", "Fas"),
         ("Egr1", "Ddx5"), ("Myc", "Pmaip1")]


def stratified_subsample(time_label, n_per_time, seed=0):
    rng = np.random.default_rng(seed)
    tl = np.asarray(time_label)
    idx = []
    for t in np.unique(tl):
        m = np.where(tl == t)[0]
        if len(m) > n_per_time:
            m = rng.choice(m, size=n_per_time, replace=False)
        idx.append(m)
    return np.concatenate(idx)


def main():
    t0 = time.time()
    print("=" * 78)
    print("复现拼接轴 pooled + PC 残差（sham→14 d）")
    print("=" * 78)

    d = load_ct_cache()
    X = d["X"]
    genes = list(d["genes"])
    tl = np.asarray(d["time_label"])
    state = np.asarray(d["state"])
    study = np.asarray(d["study"])
    print(f"[cache] X={X.shape} dtype={X.dtype} genes={len(genes)}")
    print(f"[cache] 原始字节 {X.shape[0] * X.shape[1] * 4 / 1e9:.2f} GB（dense float32）")

    sub = stratified_subsample(tl, 2000, seed=0)
    Xs = np.ascontiguousarray(np.asarray(X[sub]), dtype=np.float32)
    tls, states, stds = tl[sub], state[sub], study[sub]
    print(f"[sample] {Xs.shape}（每时间点 2,000，seed=0）")
    for t in sorted(set(tls)):
        m = (tls == t)
        us, cs = np.unique(stds[m], return_counts=True)
        print(f"  {t:5s} n={int(m.sum()):5d}  study: "
              + ", ".join(f"{a}:{b}" for a, b in zip(us, cs)))
    del X

    tg = time.time()
    grn = build_dorothea_grn(genes, species="mouse", confidence_levels=("A", "B", "C"),
                             X=Xs, state=states, n_sub=4000, seed=1)
    print(f"[GRN] edges={grn['n_edges']}  ({time.time()-tg:.0f}s)")

    df, _, _, manifest = rewiring_table(
        grn, genes, Xs, tls, state=states,
        transitions=TRANSITIONS, n_perm=200, seed=2,
        a_aff_threshold=0.5, n_pc=10)
    print(f"[rewiring] tested edges={manifest['n_edges_tested']}  ({time.time()-tg:.0f}s)")
    out = os.path.join(HERE, "_flagship_audit_repro.csv")
    df.to_csv(out, index=False)
    print(f"[save] {out}")

    # ── 与原始审计表逐字对照 ──
    ref_path = os.path.join(RS, "_flagship_audit_full.csv")
    ref = pd.read_csv(ref_path) if os.path.exists(ref_path) else None
    cols = ["r_sham", "r_14d", "dW_sham_14d", "r_raw_sham", "r_raw_14d",
            "dW_raw_sham_14d", "p_sham_14d", "q_pooled_sham_14d"]
    print("\n[sham→14d 五条边：本次复现]")
    print(f"  {'edge':14s} " + " ".join(f"{c:>15s}" for c in cols))
    rows = {}
    for tf, tgt in EDGES:
        sel = df[(df.tf.str.lower() == tf.lower()) & (df.target.str.lower() == tgt.lower())]
        if sel.empty:
            print(f"  {tf+'→'+tgt:14s}  [不在测试集]")
            continue
        rows[(tf, tgt)] = sel.iloc[0]
        r = sel.iloc[0]
        print(f"  {tf+'→'+tgt:14s} " + " ".join(f"{float(r[c]):15.4f}" for c in cols))

    if ref is not None:
        print("\n[逐字对照：|Δ| 最大差]")
        worst = 0.0
        for (tf, tgt), r in rows.items():
            sel = ref[(ref.tf.str.lower() == tf.lower()) & (ref.target.str.lower() == tgt.lower())]
            if sel.empty:
                print(f"  {tf}→{tgt}: 原始表无此边")
                continue
            q = sel.iloc[0]
            diffs = {c: abs(float(r[c]) - float(q[c])) for c in cols}
            worst = max(worst, max(diffs.values()))
            print(f"  {tf:6s}→{tgt:8s} max|Δ|={max(diffs.values()):.3e}  "
                  f"(dW {float(q['dW_sham_14d']):+.4f} vs {float(r['dW_sham_14d']):+.4f}; "
                  f"q {float(q['q_pooled_sham_14d']):.3e} vs {float(r['q_pooled_sham_14d']):.3e})")
        print(f"\n  全局最大绝对差 = {worst:.3e}  -> "
              + ("逐位一致" if worst < 1e-9 else "存在差异，需核查"))

    print(f"\n总耗时 {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
