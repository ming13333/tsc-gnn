# -*- coding: utf-8 -*-
"""第 2 条可行性核算 v2：加入检出率过滤（与可选的 PC 残差化），复现稿件 965 / 9.1x 口径。

用法：
  python feas_v2.py --mode filter         # 仅 1% 检出率过滤
  python feas_v2.py --mode filter_pc      # 过滤 + 全局 PC 残差化（稿件口径）
  python feas_v2.py --mode filter --rand 3  # 真实边集后再跑 3 个匹配随机边集
"""
import argparse, csv, time, json
from itertools import combinations
import numpy as np

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
ap = argparse.ArgumentParser()
ap.add_argument("--mode", default="filter")
ap.add_argument("--rand", type=int, default=0)
ap.add_argument("--npc", type=int, default=10)
ap.add_argument("--seed", type=int, default=11)
a = ap.parse_args()
T0 = time.time()


def sec():
    return round(time.time() - T0, 1)


m = np.load(BASE + "/rewiring_doro_cache_ct_meta.npz", allow_pickle=True)
genes = [str(g) for g in m["genes"]]
sample = np.array([str(s) for s in m["sample"]])
time_label = np.array([str(t) for t in m["time_label"]])
condition = np.array([str(c) for c in m["condition"]])
g2i = {g: i for i, g in enumerate(genes)}

sel = np.where(time_label == "2d")[0]
libs = sorted(set(sample[sel]))
lib_sham = [l for l in libs if condition[sample == l][0] == "sham"]
X = np.load(BASE + "/rewiring_doro_cache_ct_X.npy", mmap_mode="r")
Xc = np.asarray(X[sel], dtype=np.float32)
print("[%ss] X[2d] %s" % (sec(), Xc.shape))

sham_c = condition[sel] == "sham"
det_s = (Xc[sham_c] > 0).mean(0)
det_m = (Xc[~sham_c] > 0).mean(0)
mindet = np.minimum(det_s, det_m)
print("[%ss] detection computed; median %.3f" % (sec(), float(np.median(mindet))))

# PC 残差化（全局，与稿件相同；边集无关，只需一次）
if "pc" in a.mode:
    from scipy import linalg as spla
    tic = time.time()
    Xm = Xc - Xc.mean(0, keepdims=True)
    U, S, _ = spla.svd(Xm, full_matrices=False, overwrite_a=True, check_finite=False)
    PCs = (U[:, :a.npc] * S[:a.npc]).astype(np.float32)
    del U, S, Xm
    W = np.column_stack([np.ones(Xc.shape[0], dtype=np.float32), PCs]).astype(np.float32)
    beta = np.linalg.lstsq(W, Xc, rcond=None)[0]
    Xc = Xc - W @ beta
    del W, beta, PCs
    print("[%ss] PC residualised (%d PCs) in %.1fs" % (sec(), a.npc, time.time() - tic))

# 真实边集 + 过滤
pf = BASE + "/BMC_submission_package/Additional_file_2_edges_2d_sham_vs_2d_stroke.csv"
edges = []
with open(pf, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        edges.append((row["source"], row["target"]))
pairs = [(g2i[s], g2i[t]) for s, t in edges if s in g2i and t in g2i]
pairs = [(i, j) for i, j in pairs if mindet[i] >= 0.01 and mindet[j] >= 0.01]
print("[%ss] estimable edges (min endpoint detection >= 1%%): %d / %d"
      % (sec(), len(pairs), len(edges)))


def build(pairs):
    ti = np.array([p[0] for p in pairs])
    tj = np.array([p[1] for p in pairs])
    Xu = np.ascontiguousarray(Xc[:, ti])
    Xv = np.ascontiguousarray(Xc[:, tj])
    return Xu, Xv, Xu * Xu, Xv * Xv, Xu * Xv


def run70(pairs, tag):
    Xu, Xv, Xu2, Xv2, Xuv = build(pairs)
    E = Xu.shape[1]
    lib_of_cell = np.array([libs.index(sample[c]) for c in sel])
    obs_A = set(libs.index(l) for l in lib_sham)
    DW = np.zeros((70, E), dtype=np.float32)
    tic = time.time()
    for k, comb in enumerate(combinations(range(8), 4)):
        mA = np.isin(lib_of_cell, comb)
        nA = int(mA.sum()); nB = mA.size - nA
        if nA < 5 or nB < 5:
            continue
        vA = mA.astype(np.float32); vB = 1.0 - vA

        def r(n, v):
            sx = v @ Xu; sy = v @ Xv; sxy = v @ Xuv; sx2 = v @ Xu2; sy2 = v @ Xv2
            cov = n * sxy - sx * sy
            vx = np.maximum(n * sx2 - sx * sx, 0.0)
            vy = np.maximum(n * sy2 - sy * sy, 0.0)
            d = np.sqrt(vx * vy); d[d < 1e-8] = 1.0
            return np.clip(cov / d, -1, 1)
        DW[k] = r(nB, vB) - r(nA, vA)
    dt = time.time() - tic
    absDW = np.abs(DW)
    obs_i = [k for k, c in enumerate(combinations(range(8), 4)) if set(c) == obs_A][0]
    ge = (absDW >= absDW[obs_i][None, :] - 1e-6).sum(0)
    k2 = int((ge == 2).sum())
    exp = 2 * E / 70.0
    print("[%ss] %-8s E=%d  %d alloc in %.1fs  |  floor-edges=%d  expected=%.1f  FOLD=%.2fx"
          % (sec(), tag, E, DW.shape[0], dt, k2, exp, k2 / exp))
    del Xu, Xv, Xu2, Xv2, Xuv
    return dict(tag=tag, E=E, dt=round(dt, 1), k_floor=k2, expected=round(exp, 1),
                fold=round(k2 / exp, 2), DW=None)


res = [run70(pairs, "real")]
np.save(BASE + "/_feas_DW_v2.npy", np.load(BASE + "/_feas_DW.npy") if False else np.zeros(1))

# 匹配随机边集：保 TF 出度 + 端点检出率分箱
if a.rand:
    rng = np.random.default_rng(a.seed)
    from collections import Counter, defaultdict
    outdeg = Counter(s for s, t in edges)
    pool = [i for i in range(len(genes)) if mindet[i] >= 0.01]
    bins = np.digitize(mindet[pool], [0.02, 0.05, 0.1, 0.2, 0.5])
    pool_by_bin = defaultdict(list)
    for gi, b in zip(pool, bins):
        pool_by_bin[b].append(gi)
    for rep in range(a.rand):
        rp = []
        for s, t in edges:
            si = g2i[s]
            b = np.digitize(mindet[g2i[t]], [0.02, 0.05, 0.1, 0.2, 0.5])
            cand = pool_by_bin[b]
            rp.append((si, int(cand[rng.integers(len(cand))])))
        rp = [(i, j) for i, j in rp if mindet[i] >= 0.01 and mindet[j] >= 0.01]
        res.append(run70(rp, "rand%d" % (rep + 1)))

json.dump(res, open(BASE + "/_feas_v2_%s.json" % a.mode, "w"), indent=1)
print("\nELAPSED %.1fs" % (time.time() - T0))
print(json.dumps(res, indent=1))
