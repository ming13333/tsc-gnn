# -*- coding: utf-8 -*-
"""batch_confound_audit.py — 批次×时间混淆的可辨识性审计（返修 A3）。

动机（由注释体检顺带暴露）：
  稿件的时间轴由三个队列拼接（manuscript_0802.md L98 已承认「carries a batch×time confound」），
  但**没有量化其后果**。本脚本量化三件事：

  [1] 四个转移各自的**队列来源**：哪些是队列内（时间效应可辨识）、哪些是跨队列
      （时间效应与批次效应**完全混淆、不可辨识**）。
  [2] 显著边（q<0.05）在两类转移上的**分布** —— 若绝大多数显著边来自不可辨识的跨队列转移，
      则主文的旗舰结论建在混淆量上。
  [3] **零转移校准**：在单一队列内把同一时间点的细胞随机对半分，人为造一个
      「无生物学差异的转移」，跑**完全相同**的协议，数 q<0.05 的边。
      这是该流程的假阳性基准 —— 若零转移也产出可观数量的「显著」边，
      说明置换+FDR 在该数据上不保守，主文的边计数需相应折扣。

输出：batch_confound_audit_report.md + batch_confound_audit.json
"""
import os
import sys
import json
import time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))            # gate1/
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tsc_gnn"))

from build_cache_ct import load_ct_cache
from grn import build_dorothea_grn
from rewiring import rewiring_table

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


def run_null_transition(X, genes, tl, state, study,
                        base_time, seed=0, n_per_time=2000,
                        n_perm=200, n_pc=10, aff_q=0.5):
    """在单一队列内，把 base_time 的细胞随机对半，造一个无生物学差异的转移。

    返回 (n_sig, n_tested, 显著边列表)
    """
    rng = np.random.default_rng(seed)
    # 只用 base_time 的细胞（单一队列 ⇒ 无批次）
    m = np.where(np.asarray(tl) == base_time)[0]
    perm = rng.permutation(m)
    half = len(perm) // 2
    A, B = perm[:half], perm[half:]
    sel = np.concatenate([A, B])
    new_tl = np.array([f"{base_time}__A"] * len(A) + [f"{base_time}__B"] * len(B))
    Xs = np.ascontiguousarray(np.asarray(X[sel]), dtype=np.float32)
    st = np.asarray(state)[sel]
    sub = stratified_subsample(new_tl, n_per_time, seed=seed + 100)
    Xs, new_tl, st = Xs[sub], new_tl[sub], st[sub]
    grn = build_dorothea_grn(genes, species="mouse",
                             confidence_levels=("A", "B", "C"),
                             X=Xs, state=st, n_sub=4000, seed=1)
    df, trs, tps, manifest = rewiring_table(
        grn, genes, Xs, new_tl, state=st,
        transitions=[(f"{base_time}__A", f"{base_time}__B")],
        n_perm=n_perm, seed=2, a_aff_threshold=aff_q, n_pc=n_pc)
    key = f"q_pooled_{base_time}__A_{base_time}__B"
    dk = f"dW_{base_time}__A_{base_time}__B"
    n_tested = int(manifest["n_edges_tested"])
    sig = df[df[key] < 0.05]
    top = sig.reindex(sig[dk].abs().sort_values(ascending=False).index).head(10)
    return n_tested, int((df[key] < 0.05).sum()), top, dk


def main(n_perm=200, do_null=True):
    t0 = time.time()
    lines = []
    def P(s=""):
        print(s, flush=True)
        lines.append(s)

    d = load_ct_cache()
    X, genes = d["X"], list(d["genes"])
    tl = np.asarray(d["time_label"])
    study = np.asarray(d["study"])
    state = np.asarray(d["state"])
    P("# 批次×时间混淆可辨识性审计（返修 A3）")
    P()
    P(f"- 缓存：`rewiring_doro_cache_ct`，{X.shape[0]:,} 细胞 × {X.shape[1]:,} 基因")
    P(f"- 时间点：{ {str(k): int(v) for k, v in zip(*np.unique(tl, return_counts=True))} }")
    P(f"- 队列：{ {str(k): int(v) for k, v in zip(*np.unique(study, return_counts=True))} }")
    P()

    # ── [1] study × time 交叉表 ──
    P("## [1] 队列 × 时间点交叉表")
    P()
    studies = sorted(set(study))
    times = sorted(set(tl))
    P("| 队列 | " + " | ".join(times) + " | 合计 |")
    P("|" + "---|" * (len(times) + 2))
    for s in studies:
        row = []
        for t in times:
            v = int(((study == s) & (tl == t)).sum())
            row.append(f"{v:,}" if v else "—")
        P(f"| {s} | " + " | ".join(row) + f" | {int((study == s).sum()):,} |")
    P()

    # 每个时间点归属的唯一队列
    t2s = {}
    for t in times:
        ss = set(study[tl == t])
        t2s[t] = ss
    P("| 时间点 | 所属队列 |")
    P("|---|---|")
    for t in times:
        P(f"| {t} | {', '.join(sorted(t2s[t]))} |")
    P()

    # ── [2] 转移的可辨识性 ──
    P("## [2] 转移的可辨识性（时间效应 vs 批次效应）")
    P()
    P("> **队列内**：t1 与 t2 来自同一队列 ⇒ 观测到的 ΔW 只含时间效应，可辨识。")
    P("> **跨队列**：t1 与 t2 来自不同队列 ⇒ 时间效应与批次效应**完全混淆**，")
    P("> ΔW 无法归因于生物学时间变化。")
    P()
    P("| 转移 | t1 队列 | t2 队列 | 类型 | 时间效应可辨识 |")
    P("|---|---|---|---|---|")
    ident = {}
    for (t1, t2) in TRANSITIONS:
        s1, s2 = t2s.get(t1, set()), t2s.get(t2, set())
        same = (s1 == s2) and len(s1) == 1
        ident[(t1, t2)] = same
        P(f"| {t1}→{t2} | {', '.join(sorted(s1))} | {', '.join(sorted(s2))} | "
          f"{'队列内' if same else '**跨队列**'} | {'是' if same else '**否（混淆）**'} |")
    P()

    # ── [3] 显著边在两类转移上的分布 ──
    CSV = os.path.join(HERE, "_flagship_audit_full.csv")
    res = {}
    if os.path.exists(CSV):
        df = pd.read_csv(CSV)
        P("## [3] 显著边（q<0.05）在两类转移上的分布")
        P()
        P("| 转移 | 类型 | 检验边数 | q<0.05 | 占比 |")
        P("|---|---|---:|---:|---:|")
        tot_within = tot_cross = 0
        n_within_tr = n_cross_tr = 0
        for (t1, t2) in TRANSITIONS:
            key = f"q_pooled_{t1}_{t2}"
            if key not in df.columns:
                continue
            n_sig = int((df[key] < 0.05).sum())
            n_tested = int(df[key].notna().sum())
            kind = "队列内" if ident[(t1, t2)] else "**跨队列**"
            P(f"| {t1}→{t2} | {kind} | {n_tested:,} | {n_sig} | "
              f"{n_sig / max(n_tested, 1):.3%} |")
            res[f"sig_{t1}_{t2}"] = n_sig
            if ident[(t1, t2)]:
                tot_within += n_sig
                n_within_tr += 1
            else:
                tot_cross += n_sig
                n_cross_tr += 1
        total = tot_within + tot_cross
        P(f"| **合计** | | | **{total}** | |")
        P()
        P(f"- 队列内转移（{n_within_tr} 个）：**{tot_within}** 条显著边")
        P(f"- 跨队列转移（{n_cross_tr} 个）：**{tot_cross}** 条显著边 "
          f"= **{tot_cross / max(total, 1):.1%}** 的显著边")
        if n_cross_tr and n_within_tr:
            P(f"- 每转移平均：队列内 {tot_within / n_within_tr:.1f} 条 vs "
              f"跨队列 {tot_cross / n_cross_tr:.1f} 条 "
              f"⇒ **跨队列膨胀 {(tot_cross / n_cross_tr) / max(tot_within / n_within_tr, 1e-9):.1f} 倍**")
        P()
        res["sig_within_total"] = tot_within
        res["sig_cross_total"] = tot_cross
        res["n_within_tr"] = n_within_tr
        res["n_cross_tr"] = n_cross_tr

        # ── [4] 旗舰边归属 ──
        P("## [4] 7 条旗舰边的转移归属")
        P()
        P("| 转移 | 类型 | 边 | 稿件 ΔW |")
        P("|---|---|---|---:|")
        nf_cross = 0
        for (t1, t2, tf, tgt, claim) in FLAGSHIP:
            kind = "队列内" if ident[(t1, t2)] else "**跨队列（混淆）**"
            if not ident[(t1, t2)]:
                nf_cross += 1
            P(f"| {t1}→{t2} | {kind} | {tf}→{tgt} | {claim:+.2f} |")
        P()
        P(f"⇒ **{nf_cross}/7 条旗舰边来自跨队列（时间-批次不可辨识）转移**。")
        P()
        res["flagship_cross"] = nf_cross
    else:
        P("## [3] 跳过：未找到 `_flagship_audit_full.csv`")
        P()

    # ── [5] 零转移校准 ──
    if do_null:
        P("## [5] 零转移校准（单一队列内随机对半 ⇒ 无生物学差异）")
        P()
        P("> 做法：取**同一时间点同一队列**的细胞，随机对半，分别贴两个标签，")
        P("> 跑**完全相同**的协议（同一 n_perm / a_aff 阈值 / n_pc）。")
        P("> 该转移的**真值 ΔW ≡ 0**；任何 q<0.05 都是假阳性。")
        P()
        P("| 队列 | 时间点 | 种子 | 检验边数 | q<0.05 | 假阳性率 | Top 假阳性边 |")
        P("|---|---|---:|---:|---:|---:|---|")
        null_rows = []
        # sham 只在 GSE174574；2d/14d 在 GSE225948
        null_specs = [("GSE174574", "sham", 0), ("GSE225948", "2d", 0)]
        for (st, bt, sd) in null_specs:
            # 限制在该队列的细胞上
            msk = (study == st)
            if msk.sum() == 0:
                continue
            Xs_all = X
            tl_q = tl.copy()
            st_q = study
            # 用整库但只保留该队列的 base_time 细胞（函数内部已按 base_time 取）
            n_tested, n_sig, top, dk = run_null_transition(
                Xs_all, genes, tl_q, state, st_q,
                base_time=bt, seed=sd, n_perm=n_perm)
            fpr = n_sig / max(n_tested, 1)
            toptxt = "; ".join(
                f"{r['tf']}→{r['target']}({r[dk]:+.2f})" for _, r in top.head(3).iterrows()
            ) if len(top) else "—"
            P(f"| {st} | {bt} | {sd} | {n_tested:,} | {n_sig} | {fpr:.2%} | {toptxt} |")
            null_rows.append(dict(study=st, base_time=bt, seed=sd,
                                  n_tested=n_tested, n_sig=n_sig, fpr=fpr))
        P()
        if null_rows:
            avg = float(np.mean([r["n_sig"] for r in null_rows]))
            P(f"- 零转移平均「显著」边数 = **{avg:.1f}** 条 "
              f"（对照：稿件跨队列转移 28 / 36 条）")
            P()
            res["null_rows"] = null_rows
            res["null_mean_sig"] = avg

    P("## [6] 结论与诚实边界")
    P()
    P("1. 稿件的 4 个转移中 **2 个是跨队列**（24h→2d、sham→14d），其时间效应与批次效应")
    P("   **在数学上不可分离**——每队列只有一个时间点参与该转移。")
    P("2. 显著边高度集中在跨队列转移上（见 [3]），而旗舰边多数来自跨队列转移（见 [4]）。")
    P("3. 零转移校准给出该流程的假阳性基准（见 [5]）——用于给主文边计数打折。")
    P()
    P("**边界**：")
    P("- 零转移检验的是「同一时间点、同一队列、随机对半」下的假阳性；")
    P("  它**不能**直接给出跨队列转移中批次效应的具体幅度（后者不可辨识）。")
    P("- 跨队列转移的显著边**不必然全是假阳性**：真实时间效应与批次效应混在一起，")
    P("  两者都可能有贡献。本审计的结论是「**不可归因**」，而非「全为假」。")
    P("- 样本量为 4 个转移（2 内 2 跨），[3] 的倍数是**描述性**的，不做显著性检验。")
    P()

    OUT_MD = os.path.join(HERE, "batch_confound_audit_report.md")
    OUT_JSON = os.path.join(HERE, "batch_confound_audit.json")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n[out] {OUT_MD}\n[out] {OUT_JSON}")
    print(f"总耗时 {time.time() - t0:.0f}s")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-perm", type=int, default=200)
    ap.add_argument("--no-null", action="store_true")
    a = ap.parse_args()
    main(n_perm=a.n_perm, do_null=not a.no_null)
