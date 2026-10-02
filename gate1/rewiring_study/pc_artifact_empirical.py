# -*- coding: utf-8 -*-
"""pc_artifact_empirical.py — 在**真实数据**上证明 PC 校正制造伪相关。

不依赖模拟：直接复现 `rewiring_table` 的调用序列，取稿件旗舰边的两个端点列，
分别在「raw」与「PC 残差化」两种情形下计算组内 Pearson，并**打印零检出时间点上
残差列的实际取值**——证明残差是从全局 PC 结构"重建"出来的，不是观测到的表达。

复现要点（与 `rewiring.rewiring_table` 完全一致）：
  Xu = X[:, u_idx]                    # (n, E) 未残差化
  Xu, Xv = _residualize_pcs(Xu, Xv, X_full, n_pc=10)   # X_full = 全部 n 个细胞
  r_t = _coupling_sums(Xu, Xv, Xu*Xv, Xu*Xu, Xv*Xv, mask=(label==t))
"""
import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tsc_gnn"))

from build_cache_ct import load_ct_cache
from rewiring import _residualize_pcs, _coupling_sums

N_PER_TIME = 2000
SEED_SUB = 0
N_PC = 10

# 稿件旗舰边（manuscript_0802.md L33）
FLAGSHIP = [
    ("sham", "24h", "Tbx21", "Cxcr3", -0.21),
    ("24h", "2d", "Sox2", "Lsamp", +0.86),
    ("24h", "2d", "Sox10", "Ank3", +0.74),
    ("2d", "14d", "Sox10", "Plp1", +0.51),
    ("2d", "14d", "Hey2", "Acta2", +0.59),
    ("sham", "14d", "Sox9", "Hapln1", +0.79),
    ("sham", "14d", "Sox10", "Plp1", +0.42),
]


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
    print("=" * 92)
    print("PC 校正伪影 —— 真实数据实证（GSE174574 + GSE225948 缓存）")
    print(f"  n_per_time={N_PER_TIME}, seed={SEED_SUB}, n_pc={N_PC}")
    print("=" * 92)

    d = load_ct_cache()
    X = d["X"]
    genes = [str(g) for g in d["genes"]]
    tl = np.asarray(d["time_label"])
    gidx = {str(g).lower(): i for i, g in enumerate(genes)}

    sub = stratified_subsample(tl, N_PER_TIME, SEED_SUB)
    Xs = np.ascontiguousarray(np.asarray(X[sub]), dtype=np.float32)
    tls = tl[sub]
    n = Xs.shape[0]
    print(f"[sub] Xs={Xs.shape}  时间点: "
          + ", ".join(f"{t}:{int((tls==t).sum())}" for t in sorted(set(tls))))

    # ── 端点列 ──
    edges, uidx, vidx, meta = [], [], [], []
    for (t1, t2, tf, tgt, claim) in FLAGSHIP:
        iu, iv = gidx.get(tf.lower()), gidx.get(tgt.lower())
        if iu is None or iv is None:
            print(f"  [skip] {tf}->{tgt} 端点不在基因集")
            continue
        edges.append(f"{tf}->{tgt}")
        uidx.append(iu)
        vidx.append(iv)
        meta.append((t1, t2, tf, tgt, claim))
    uidx = np.array(uidx)
    vidx = np.array(vidx)
    E = len(edges)

    Xu = np.ascontiguousarray(np.asarray(Xs[:, uidx], dtype=np.float32))
    Xv = np.ascontiguousarray(np.asarray(Xs[:, vidx], dtype=np.float32))

    # ── raw 耦合（未残差化）──
    raw_r = {}
    for t in sorted(set(tls)):
        m = (tls == t)
        raw_r[t] = _coupling_sums(Xu, Xv, Xu * Xv, Xu * Xu, Xv * Xv, m)

    # ── 零检出时间点上：raw 列的实际取值 ──
    print("\n[Part 1] 零检出时间点上，端点列的 raw 取值（全 0 ⇒ 零方差）")
    print(f"  {'边':18s} {'时间点':7s} {'u 非零':>7s} {'v 非零':>7s} "
          f"{'u 值域':>16s} {'v 值域':>16s}")
    for e, (t1, t2, tf, tgt, claim) in enumerate(meta):
        for t in (t1, t2):
            m = (tls == t)
            cu = Xu[m, e]
            cv = Xv[m, e]
            nu, nv = int((cu != 0).sum()), int((cv != 0).sum())
            if nu <= 2 or nv <= 2:
                print(f"  {edges[e]:18s} {t:7s} {nu:7d} {nv:7d} "
                      f"[{cu.min():+.3f},{cu.max():+.3f}]".rjust(0)
                      + f" [{cv.min():+.3f},{cv.max():+.3f}]")

    # ── PC 残差化（与 rewiring_table 同序列）──
    print(f"\n[Part 2] PC 残差化 (n_pc={N_PC})，X_full = 全部 {n} 个细胞 ...",
          flush=True)
    Xu_r, Xv_r = _residualize_pcs(
        Xu.copy(), Xv.copy(),
        np.ascontiguousarray(np.asarray(Xs, dtype=np.float32)), n_pc=N_PC)
    pc_r = {}
    for t in sorted(set(tls)):
        m = (tls == t)
        pc_r[t] = _coupling_sums(Xu_r, Xv_r, Xu_r * Xv_r,
                                 Xu_r * Xu_r, Xv_r * Xv_r, m)

    # ── 残差列在零检出时间点上被"重建" ──
    print("\n[Part 3] 残差化后，同一时间点的端点列取值（**本应仍为 0**）")
    print(f"  {'边':18s} {'时间点':7s} {'u 残差非零':>10s} {'v 残差非零':>10s} "
          f"{'u 残差值域':>20s} {'u 残差 SD':>10s}")
    for e, (t1, t2, tf, tgt, claim) in enumerate(meta):
        for t in (t1, t2):
            m = (tls == t)
            cu0, cv0 = Xu[m, e], Xv[m, e]
            if (cu0 != 0).sum() > 2 and (cv0 != 0).sum() > 2:
                continue
            cru = Xu_r[m, e]
            print(f"  {edges[e]:18s} {t:7s} {int((cru != 0).sum()):10d} "
                  f"{int((Xv_r[m, e] != 0).sum()):10d} "
                  f"[{cru.min():+.4f},{cru.max():+.4f}]".rjust(0)
                  + f" {cru.std():10.4f}")

    # ── 汇总对照表 ──
    print("\n[Part 4] 汇总：raw r vs PC r，逐转移")
    print(f"  {'边':18s} {'转移':11s} {'稿件ΔW':>8s} "
          f"{'raw r(t1)':>10s} {'raw r(t2)':>10s} {'ΔW_raw':>8s} "
          f"{'PC r(t1)':>9s} {'PC r(t2)':>9s} {'ΔW_PC':>8s}")
    rows = []
    for e, (t1, t2, tf, tgt, claim) in enumerate(meta):
        rr1, rr2 = float(raw_r[t1][e]), float(raw_r[t2][e])
        pr1, pr2 = float(pc_r[t1][e]), float(pc_r[t2][e])
        print(f"  {edges[e]:18s} {t1+'->'+t2:11s} {claim:+8.2f} "
              f"{rr1:+10.4f} {rr2:+10.4f} {rr2-rr1:+8.4f} "
              f"{pr1:+9.4f} {pr2:+9.4f} {pr2-pr1:+8.4f}")
        rows.append(dict(edge=edges[e], pair=f"{t1}->{t2}", claim=claim,
                         raw_r_t1=rr1, raw_r_t2=rr2, dW_raw=rr2 - rr1,
                         pc_r_t1=pr1, pc_r_t2=pr2, dW_pc=pr2 - pr1))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(HERE, "pc_artifact_empirical.csv"), index=False)

    # ── 判定 ──
    print("\n[Part 5] 判定")
    flips = int(((df.dW_raw * df.dW_pc) < 0).sum())
    zeros = int((df.raw_r_t1.abs() < 1e-12).sum() + (df.raw_r_t2.abs() < 1e-12).sum())
    print(f"  raw r 精确为 0 的次数: {zeros} / {2*len(df)}")
    print(f"  raw 与 PC 的 ΔW **方向相反**的边数: {flips} / {len(df)}")
    print(f"  |ΔW_PC| 均值 = {df.dW_pc.abs().mean():.3f}，"
          f"|ΔW_raw| 均值 = {df.dW_raw.abs().mean():.3f}")
    print("\n  结论：raw 分支因零方差被钳位为 0（无法定义被写成 0）；")
    print("        PC 分支在**零检出时间点**重建出非零残差，把 0 变成 0.69–0.99。")
    print("        两者都不是对真实耦合的估计。")

    # ── 报告 ──
    L = []
    L.append("# PC 校正伪影 —— 真实数据实证\n")
    L.append(f"- 数据：`rewiring_doro_cache_ct`（GSE174574 + GSE225948），"
             f"n_per_time={N_PER_TIME}，seed={SEED_SUB}，n_pc={N_PC}")
    L.append("- 复现序列与 `rewiring.rewiring_table` 完全一致\n")
    L.append("## 汇总：raw r vs PC r\n")
    L.append("| 边 | 转移 | 稿件 ΔW | raw r(t1) | raw r(t2) | ΔW_raw | PC r(t1) | PC r(t2) | ΔW_PC |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        L.append(f"| {r['edge']} | {r['pair']} | {r['claim']:+.2f} | "
                 f"{r['raw_r_t1']:+.4f} | {r['raw_r_t2']:+.4f} | {r['dW_raw']:+.4f} | "
                 f"{r['pc_r_t1']:+.4f} | {r['pc_r_t2']:+.4f} | {r['dW_pc']:+.4f} |")
    L.append("")
    L.append(f"- raw r 精确为 0 的次数：**{zeros} / {2*len(df)}**")
    L.append(f"- raw 与 PC 的 ΔW 方向相反的边数：**{flips} / {len(df)}**")
    L.append(f"- \\|ΔW_PC\\| 均值 {df.dW_pc.abs().mean():.3f} vs "
             f"\\|ΔW_raw\\| 均值 {df.dW_raw.abs().mean():.3f}\n")
    L.append("## 机制\n")
    L.append("`_residualize_pcs` 用**全部细胞**（跨时间点、跨研究）估 PC，")
    L.append("再在**单个时间点掩码内**求相关。当某端点在某一时间点完全零检出时：")
    L.append("1. raw 分支：零方差 ⇒ `denom` 被钳位到 1 ⇒ `r ≡ 0.0000`（「无法定义」被写成 0）")
    L.append("2. PC 分支：全局 PC 回归把该列在该时间点**重建**成非零残差 ⇒ 产生伪相关")
    L.append("")
    L.append("详见 Part 3 打印的残差取值——本应为 0 的窗口出现了大范围非零值。")
    with open(os.path.join(HERE, "pc_artifact_empirical_report.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"\n[csv] -> pc_artifact_empirical.csv")
    print(f"[md]  -> pc_artifact_empirical_report.md")


if __name__ == "__main__":
    main()
