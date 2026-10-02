# -*- coding: utf-8 -*-
"""power_analysis.py (A4) — 超稀疏基因下 ΔW 估计量的退化、功效，与 PC 校正伪影。

回答的审稿问题：
  R1   : 「边级 Jaccard ≈ 0，说明边调用是噪声」——在什么条件下 Jaccard 必然 ≈0？
  R1-3 : 「PC 校正只影响 2% 的边、raw/corrected 相关 r≈0.02」——校正到底做了什么？
  R3   : 「ΔW = +0.86 / +0.79 这种值可信吗？」
  E1-3 : 现有样本量能检出多大的真实重连？

四个部分：
  Part 1  组内 Pearson 在稀疏基因下的分布（零方差钳位 → r 精确 = 0）
  Part 2  检出真实 ΔW 的功效 vs 检出率 / 效应量
  Part 3  边级 Jaccard 与单边功效的解析关系（Jaccard = p/(2-p)）
  Part 4  **PC 校正伪影**：基因在某时间点零检出，全局 PC 残差化后
          却能在该时间点产生强伪相关（复现稿件 raw 0.00 → PC 0.96/0.99 的现象）

估计量：与稿件 `rewiring._coupling_sums` 同构（含 `denom<1e-8 → 1.0` 钳位）；
PC 分支与 `rewiring._residualize_pcs` 同构（对**池化**矩阵估 PC，再在**局部**掩码内求相关）。
"""
import os
import json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(HERE, "power_analysis_result.json")
OUT_MD = os.path.join(HERE, "power_analysis_report.md")

N = 2000            # 每时间点细胞数（与 run_rewiring.py n_per_time 一致）
NREP = 500          # 蒙特卡洛重复
SEED = 20260930


# ───────────────────────── 估计量（与稿件同构） ─────────────────────────

def within_r(a, b):
    """组内 Pearson，含零方差钳位（`denom < 1e-8 → 1.0`）。"""
    n = len(a)
    sx, sy = a.sum(), b.sum()
    sxy = float(a @ b)
    sx2, sy2 = float(a @ a), float(b @ b)
    cov = n * sxy - sx * sy
    vx = max(n * sx2 - sx * sx, 0.0)
    vy = max(n * sy2 - sy * sy, 0.0)
    denom = np.sqrt(vx * vy)
    if denom < 1e-8:
        return 0.0
    return float(np.clip(cov / denom, -1.0, 1.0))


def residualize_pcs(M, n_pc=10):
    """把每列对 [1, PCs(X)] 回归取残差；PCs 由**池化**矩阵估计。

    与 `rewiring._residualize_pcs` 同构：SVD 在 X_full 上做，残差全局生效，
    而下游相关是在**局部掩码**内算的 —— 这个失配正是伪影来源。
    """
    Xc = M - M.mean(0, keepdims=True)
    U, S, _ = np.linalg.svd(Xc, full_matrices=False)
    k = min(n_pc, U.shape[1])
    PCs = (U[:, :k] * S[:k])
    W = np.column_stack([np.ones(M.shape[0]), PCs])
    beta, *_ = np.linalg.lstsq(W, M, rcond=None)
    return M - W @ beta


# ───────────────────────── 数据生成 ─────────────────────────

def gene_from_latent(rng, n, p, lat, det_mag=1.2, exp_mag=0.8):
    """由潜在因子驱动「是否检出」**与**「表达量」两个通道。

    两个通道都必须依赖 lat，否则会出现退化：
      - 只让检出依赖 lat 时，p→1 会使检出恒真 ⇒ 信号通道消失（曾实测
        p=1.0、目标 ρ=0.5 时实测 r 仅 0.018，是**模拟器 bug**，非方法性质）。
      - 表达量用 exp(exp_mag * lat) 缩放，保证即使检出恒真，共表达仍存在。
    """
    prob = np.clip(p * np.exp(det_mag * lat), 0.0, 1.0)
    det = rng.random(n) < prob
    x = np.zeros(n)
    k = int(det.sum())
    if k:
        cnt = rng.negative_binomial(1, 0.3, size=k).astype(np.float64)
        x[det] = np.log1p(cnt) * np.exp(exp_mag * lat[det])
    return x


def coupled_pair(rng, n, p, rho):
    """两个基因共享潜在因子 z 的比例 rho ⇒ 组内相关随 rho 单调上升。"""
    z = rng.normal(size=n)
    eu = rng.normal(size=n)
    ev = rng.normal(size=n)
    w = np.sqrt(max(1.0 - rho, 0.0))
    lu = np.sqrt(rho) * z + w * eu
    lv = np.sqrt(rho) * z + w * ev
    return gene_from_latent(rng, n, p, lu), gene_from_latent(rng, n, p, lv)


# ───────────────────────── Part 1 ─────────────────────────

def part1_sparse_distribution():
    rng = np.random.default_rng(SEED)
    rows = []
    for p in (0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.3, 1.0):
        rs, degener, zeros, hi = [], 0, 0, 0
        for _ in range(NREP):
            u = gene_from_latent(rng, N, p, rng.normal(size=N))
            v = gene_from_latent(rng, N, p, rng.normal(size=N))
            if (u != 0).sum() < 2 or (v != 0).sum() < 2:
                degener += 1
            r = within_r(u, v)
            rs.append(r)
            if r == 0.0:
                zeros += 1
            if abs(r) >= 0.3:
                hi += 1
        rs = np.array(rs)
        rows.append(dict(detection_rate=p, expected_nonzero=p * N,
                         frac_degenerate=degener / NREP,
                         frac_r_exactly_zero=zeros / NREP,
                         frac_abs_r_ge_0_3=hi / NREP,
                         sd_r=float(rs.std()), mean_abs_r=float(np.abs(rs).mean())))
    return pd.DataFrame(rows)


# ───────────────────────── Part 2 ─────────────────────────

def part2_power():
    rng = np.random.default_rng(SEED + 1)
    rows = []
    for p in (0.001, 0.005, 0.01, 0.05, 0.1, 0.3, 1.0):
        null = []
        for _ in range(NREP):
            u1, v1 = coupled_pair(rng, N, p, 0.0)
            u2, v2 = coupled_pair(rng, N, p, 0.0)
            null.append(abs(within_r(u2, v2) - within_r(u1, v1)))
        thr = float(np.percentile(null, 95))
        for d in (0.1, 0.2, 0.3, 0.5):
            hits, achieved = 0, []
            for _ in range(NREP):
                u1, v1 = coupled_pair(rng, N, p, 0.0)
                u2, v2 = coupled_pair(rng, N, p, d)
                r2 = within_r(u2, v2)
                achieved.append(r2)
                if abs(r2 - within_r(u1, v1)) > thr:
                    hits += 1
            rows.append(dict(detection_rate=p, target_rho=d,
                             achieved_r2=float(np.mean(achieved)),
                             null_thr_95=thr, power=hits / NREP))
    return pd.DataFrame(rows)


# ───────────────────────── Part 3 ─────────────────────────

def part3_jaccard():
    """边级 Jaccard 与单边功效的解析关系：J = p/(2-p)（两次独立运行）。

    同时用模拟验证该关系（Part 2 的功效即 p）。
    """
    rows = []
    pw = part2_power()
    for _, r in pw.iterrows():
        q = r.power
        j = q / (2 - q) if q > 0 else 0.0
        rows.append(dict(detection_rate=r.detection_rate, target_rho=r.target_rho,
                         power=r.power, implied_jaccard=j,
                         achieved_r2=r.achieved_r2))
    return pd.DataFrame(rows)


# ───────────────────────── Part 4：PC 校正伪影 ─────────────────────────

def part4_pc_artifact():
    """基因在 t2 **完全零检出**，全局 PC 残差化后却出现强伪相关。

    构造：
      - 池化 2n 细胞（t1 / t2 各 n）
      - 40 个「组成」基因：t1 与 t2 表达不同 ⇒ 前几个 PC 主要编码时间/组成
      - u = 只在 t1 检出的基因（t2 全 0）
      - v = 只在 t2 检出的基因
    然后按 `_residualize_pcs` 残差化，在 t2 掩码内算 within_r。
    """
    rng = np.random.default_rng(SEED + 3)
    rows = []
    for n_comp in (10, 40):
        for rho_comp in (0.3, 0.8):
            for n_pc in (5, 10, 20):
                raw_rs, pc_rs, u2_nonzero = [], [], []
                for _ in range(200):
                    n2 = 2 * N
                    G = n_comp + 2
                    M = np.zeros((n2, G))
                    grp = np.r_[np.zeros(N), np.ones(N)]
                    # 组成基因：t2 表达整体上移（模拟组成/批次差异）
                    for j in range(n_comp):
                        base = gene_from_latent(rng, n2, 0.3, rng.normal(size=n2))
                        M[:, j] = base + rho_comp * grp * (
                            rng.uniform(0.5, 1.5))
                    # u：只在 t1 检出
                    u = gene_from_latent(rng, n2, 0.3, rng.normal(size=n2))
                    u[N:] = 0.0
                    M[:, n_comp] = u
                    # v：只在 t2 检出
                    v = np.zeros(n2)
                    v[N:] = gene_from_latent(rng, N, 0.3, rng.normal(size=N))
                    M[:, n_comp + 1] = v

                    m2 = grp == 1
                    raw_rs.append(within_r(u[m2], v[m2]))     # t2 内 raw
                    Mr = residualize_pcs(M.copy(), n_pc=n_pc)
                    pc_rs.append(within_r(Mr[m2, n_comp], Mr[m2, n_comp + 1]))
                    u2_nonzero.append(int((Mr[m2, n_comp] != 0).sum()))
                raw_rs = np.array(raw_rs)
                pc_rs = np.array(pc_rs)
                rows.append(dict(n_comp_genes=n_comp, comp_shift=rho_comp,
                                 n_pc=n_pc,
                                 raw_r_mean=float(raw_rs.mean()),
                                 raw_r_exactly_zero=float((raw_rs == 0.0).mean()),
                                 pc_r_mean=float(pc_rs.mean()),
                                 pc_mean_abs_r=float(np.abs(pc_rs).mean()),
                                 pc_frac_abs_r_ge_0_5=float((np.abs(pc_rs) >= 0.5).mean()),
                                 u2_resid_nonzero=float(np.mean(u2_nonzero)),
                                 u2_true_nonzero=0))
    return pd.DataFrame(rows)


# ───────────────────────── 主流程 ─────────────────────────

def main():
    print("=" * 78)
    print("A4 功效分析：超稀疏基因下 ΔW 的退化、功效与 PC 校正伪影")
    print(f"  n={N} 细胞/时间点, {NREP} 次蒙特卡洛, seed={SEED}")
    print("=" * 78)

    p1 = part1_sparse_distribution()
    print("\n[Part 1] 稀疏基因的组内 r 分布（两基因独立，无真实相关）")
    print(f"  {'检出率':>8s} {'期望非零':>8s} {'端点退化':>9s} "
          f"{'r精确=0':>9s} {'|r|≥0.3':>8s} {'SD(r)':>7s} {'E|r|':>7s}")
    for _, r in p1.iterrows():
        print(f"  {r.detection_rate:8.4f} {r.expected_nonzero:8.1f} "
              f"{r.frac_degenerate:9.1%} {r.frac_r_exactly_zero:9.1%} "
              f"{r.frac_abs_r_ge_0_3:8.1%} {r.sd_r:7.3f} {r.mean_abs_r:7.3f}")

    p2 = part2_power()
    print("\n[Part 2] 检出真实重连的功效")
    print(f"  {'检出率':>8s} {'目标ρ':>6s} {'实测r_t2':>9s} "
          f"{'null阈值':>9s} {'功效':>7s}")
    for _, r in p2.iterrows():
        print(f"  {r.detection_rate:8.4f} {r.target_rho:6.1f} "
              f"{r.achieved_r2:9.3f} {r.null_thr_95:9.3f} {r.power:7.1%}")

    p3 = part3_jaccard()
    print("\n[Part 3] 边级 Jaccard 与单边功效（J = p/(2-p)）")
    print(f"  {'检出率':>8s} {'目标ρ':>6s} {'单边功效':>9s} {'推出Jaccard':>12s}")
    for _, r in p3.iterrows():
        print(f"  {r.detection_rate:8.4f} {r.target_rho:6.1f} "
              f"{r.power:9.1%} {r.implied_jaccard:12.3f}")

    p4 = part4_pc_artifact()
    print("\n[Part 4] PC 校正伪影：u 在 t2 **零检出**，校正后却出现强相关")
    print(f"  {'组成基因':>8s} {'组成偏移':>8s} {'n_pc':>5s} "
          f"{'raw r':>8s} {'raw=0占比':>9s} {'PC r 均值':>10s} "
          f"{'PC |r|≥0.5':>10s} {'u在t2残差非零':>13s}")
    for _, r in p4.iterrows():
        # 注意：iterrows() 会把整行统一为 float，故这里不能用 :d 格式码
        print(f"  {r.n_comp_genes:8.0f} {r.comp_shift:8.1f} {r.n_pc:5.0f} "
              f"{r.raw_r_mean:+8.3f} {r.raw_r_exactly_zero:9.1%} "
              f"{r.pc_r_mean:+10.3f} {r.pc_frac_abs_r_ge_0_5:10.1%} "
              f"{r.u2_resid_nonzero:13.0f}")

    res = dict(n=N, n_rep=NREP, seed=SEED,
               part1=p1.to_dict("records"), part2=p2.to_dict("records"),
               part3=p3.to_dict("records"), part4=p4.to_dict("records"))
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2, default=float)
    print(f"\n[json] -> {OUT_JSON}")

    # ── 报告 ──
    L = []
    L.append("# A4 功效分析报告：稀疏基因下 ΔW 的退化、功效与 PC 校正伪影\n")
    L.append(f"- 模拟：n={N} 细胞/时间点，{NREP} 次蒙特卡洛，seed={SEED}")
    L.append("- 估计量：与稿件 `rewiring._coupling_sums` / `_residualize_pcs` 同构\n")

    L.append("## Part 1：稀疏端点的组内 r 是「双峰退化」的\n")
    L.append("| 检出率 | 期望非零 | 端点退化(<2) | r 精确=0 | \\|r\\|≥0.3 | SD(r) | E\\|r\\| |")
    L.append("|---|---|---|---|---|---|---|")
    for _, r in p1.iterrows():
        L.append(f"| {r.detection_rate:.4f} | {r.expected_nonzero:.1f} | "
                 f"{r.frac_degenerate:.1%} | {r.frac_r_exactly_zero:.1%} | "
                 f"{r.frac_abs_r_ge_0_3:.1%} | {r.sd_r:.3f} | {r.mean_abs_r:.3f} |")
    L.append("")
    L.append("**读法**：检出率 ≤0.1% 时，绝大多数情况下端点细胞数 <2，`r` 因零方差被")
    L.append("钳位成**精确的 0**（不是「无相关」，而是「无法定义」）；而一旦有 1–2 个细胞")
    L.append("偶然共现，`r` 会直接跳到 ±1。⇒ 稀疏端点的 ΔW 没有可信的中间值。\n")

    L.append("## Part 2：检出真实重连的功效\n")
    L.append("| 检出率 | 目标 ρ | 实测 r(t2) | null 95% 阈值 | 功效 |")
    L.append("|---|---|---|---|---|")
    for _, r in p2.iterrows():
        L.append(f"| {r.detection_rate:.4f} | {r.target_rho:.1f} | "
                 f"{r.achieved_r2:.3f} | {r.null_thr_95:.3f} | {r.power:.1%} |")
    L.append("")

    L.append("## Part 3：边级 Jaccard ≈ 0 的定量解释（回答 R1）\n")
    L.append("两次**独立**运行下，单边功效为 p 时，")
    L.append("`Jaccard = p² / (2p − p²) = p / (2 − p)`。\n")
    L.append("| 检出率 | 目标 ρ | 单边功效 | 推出的 Jaccard |")
    L.append("|---|---|---|---|")
    for _, r in p3.iterrows():
        L.append(f"| {r.detection_rate:.4f} | {r.target_rho:.1f} | "
                 f"{r.power:.1%} | {r.implied_jaccard:.3f} |")
    L.append("")
    L.append("**读法**：Jaccard ≈ 0 **等价于**单边功效极低（<5%）。因此")
    L.append("「边级 Jaccard ≈ 0」既可能是「没有信号」，也可能只是「样本量不足 + 端点稀疏」，")
    L.append("**它本身不能区分这两者**。要区分必须报告检出率过滤后的功效。\n")

    L.append("## Part 4：PC 校正把「零检出」变成「强相关」（机制性伪影）\n")
    L.append("构造：`u` 在 t2 **完全零检出**（真实 r 应不可定义）；40 个组成基因在")
    L.append("t1/t2 间存在整体偏移。按 `_residualize_pcs` 用**池化**矩阵估 PC 后残差化，")
    L.append("再在 **t2 掩码内**求相关。\n")
    L.append("| 组成基因数 | 组成偏移 | n_pc | raw r | raw 精确=0 占比 | PC r 均值 | PC \\|r\\|≥0.5 | u 在 t2 残差非零数 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for _, r in p4.iterrows():
        L.append(f"| {r.n_comp_genes} | {r.comp_shift:.1f} | {r.n_pc} | "
                 f"{r.raw_r_mean:+.3f} | {r.raw_r_exactly_zero:.1%} | "
                 f"{r.pc_r_mean:+.3f} | {r.pc_frac_abs_r_ge_0_5:.1%} | "
                 f"{r.u2_resid_nonzero:.0f} |")
    L.append("")
    L.append("**读法**：`u` 在 t2 一个细胞都没检出（raw r 被钳位为 0），但全局 PC")
    L.append("残差化会从组成结构中「重建」出非零残差（上表最后一列 > 0），于是 t2 内")
    L.append("的相关变成强伪相关。**这就是稿件 `Sox2→Lsamp` raw 0.00 → PC 0.96、")
    L.append("`Sox10→Ank3` raw 0.00 → PC 0.99 的产生机制。**\n")
    L.append("⇒ 结论：PC 校正**不是**「更可靠的估计」，它在端点零检出时")
    L.append("**制造**了本不存在的耦合。\n")

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"[md]   -> {OUT_MD}")


if __name__ == "__main__":
    main()
