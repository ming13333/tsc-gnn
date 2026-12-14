# -*- coding: utf-8 -*-
"""第 2 条可行性核算：真实先验 vs 匹配随机先验，在库级 4v4 置换下的机时与初步效应。

只测速与管线，不改任何稿件文件。
用法：python feas_random_prior.py --edges 100  （小规模测速）
      python feas_random_prior.py --edges 0    （全量 3,697 边）
"""
import argparse, csv, time, json
import numpy as np

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
ap = argparse.ArgumentParser()
ap.add_argument("--edges", type=int, default=100, help="0 = 用全部真实边")
ap.add_argument("--nrand", type=int, default=0, help="额外跑几个匹配随机边集")
ap.add_argument("--seed", type=int, default=7)
args = ap.parse_args()

T0 = time.time()


def sec():
    return round(time.time() - T0, 1)


# ---------- 1. meta ----------
m = np.load(BASE + "/rewiring_doro_cache_ct_meta.npz", allow_pickle=True)
genes = [str(g) for g in m["genes"]]
sample = np.array([str(s) for s in m["sample"]])
time_label = np.array([str(t) for t in m["time_label"]])
condition = np.array([str(c) for c in m["condition"]])
print("[%ss] meta loaded: %d cells x %d genes" % (sec(), len(genes), 0))

sel = np.where((time_label == "2d"))[0]
libs = sorted(set(sample[sel]))
lib_sham = [l for l in libs if condition[sample == l][0] == "sham"]
lib_mcao = [l for l in libs if condition[sample == l][0] == "MCAO"]
print("[%ss] 2d cells %d | libraries %d (sham %d, MCAO %d)"
      % (sec(), len(sel), len(libs), len(lib_sham), len(lib_mcao)))

# ---------- 2. 真实边集 ----------
pf = BASE + "/BMC_submission_package/Additional_file_2_edges_2d_sham_vs_2d_stroke.csv"
edges = []
with open(pf, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        edges.append((row["source"], row["target"]))
if args.edges:
    edges = edges[:args.edges]
print("[%ss] edges: %d" % (sec(), len(edges)))

g2i = {g: i for i, g in enumerate(genes)}
pair_idx = [(g2i[s], g2i[t]) for s, t in edges if s in g2i and t in g2i]
print("[%ss] edges present in gene space: %d" % (sec(), len(pair_idx)))

# ---------- 3. 读表达子矩阵（只读 2d 细胞）----------
X = np.load(BASE + "/rewiring_doro_cache_ct_X.npy", mmap_mode="r")
tic = time.time()
Xc = np.asarray(X[sel], dtype=np.float32)
print("[%ss] X[2d] loaded %s in %.1fs (%.0f MB)"
      % (sec(), Xc.shape, time.time() - tic, Xc.nbytes / 1e6))

ti = np.array([p[0] for p in pair_idx])
tj = np.array([p[1] for p in pair_idx])
tic = time.time()
Xu = np.ascontiguousarray(Xc[:, ti])
Xv = np.ascontiguousarray(Xc[:, tj])
del Xc
E = Xu.shape[1]
Xu2 = Xu * Xu
Xv2 = Xv * Xv
Xuv = Xu * Xv
print("[%ss] 5 suff-stat built (E=%d) in %.1fs, %.0f MB"
      % (sec(), E, time.time() - tic, (Xu.nbytes * 5) / 1e6))

# ---------- 4. 70 种 4v4 分配 ----------
from itertools import combinations
lib_of_cell = np.array([libs.index(sample[c]) for c in sel])
alloc = []
for comb in combinations(range(8), 4):
    # 固定：每组 4 库；只保留含至少 1 sham 与 1 MCAO 的真实分配？不——穷举全部 C(8,4)
    alloc.append(comb)
print("[%ss] allocations: %d" % (sec(), len(alloc)))

obs_A = set(libs.index(l) for l in lib_sham)


def dw_for(mask_A):
    """mask_A: 细胞级 bool。返回 ΔW = r_B - r_A。"""
    nA = int(mask_A.sum())
    nB = mask_A.size - nA
    if nA < 5 or nB < 5:
        return None
    mA = mask_A.astype(np.float32)
    mB = 1.0 - mA
    out = []
    for M, mm, n in ((Xu, mA, nA), (Xv, mA, nA), (Xuv, mA, nA),
                     (Xu2, mA, nA), (Xv2, mA, nA)):
        out.append(mm @ M)
    sxA, syA, sxyA, sx2A, sy2A = out
    out = []
    for M, mm, n in ((Xu, mB, nB), (Xv, mB, nB), (Xuv, mB, nB),
                     (Xu2, mB, nB), (Xv2, mB, nB)):
        out.append(mm @ M)
    sxB, syB, sxyB, sx2B, sy2B = out

    def rr(n, sx, sy, sxy, sx2, sy2):
        cov = n * sxy - sx * sy
        vx = np.maximum(n * sx2 - sx * sx, 0.0)
        vy = np.maximum(n * sy2 - sy * sy, 0.0)
        d = np.sqrt(vx * vy)
        d[d < 1e-8] = 1.0
        return np.clip(cov / d, -1, 1)

    return rr(nB, sxB, syB, sxyB, sx2B, sy2B) - rr(nA, sxA, syA, sxyA, sx2A, sy2A)


tic = time.time()
DW = np.zeros((len(alloc), E), dtype=np.float32)
for k, comb in enumerate(alloc):
    inA = np.isin(lib_of_cell, comb)
    d = dw_for(inA)
    DW[k] = d if d is not None else np.nan
dt70 = time.time() - tic
print("[%ss] 70 allocations x E=%d done in %.1fs  (%.2f ms per alloc*edge-cell)"
      % (sec(), E, dt70, dt70 / 70 * 1000))

obs_k = [k for k, c in enumerate(alloc) if set(c) == obs_A]
print("observed allocation index:", obs_k)

# 边集统计：以 |ΔW| 的极值为准（复现稿件的 "达下限边数" 逻辑）
absDW = np.abs(DW)
kmax = absDW.max(axis=1)          # 每个分配的 max|ΔW|
obs_i = obs_k[0]
n_floor = int((absDW[obs_i] >= absDW[obs_i].max() - 1e-12).sum())
print("observed max|dW| = %.4f ; edges at its floor = %d" % (absDW[obs_i].max(), n_floor))

np.save(BASE + "/_feas_DW.npy", DW)
summary = dict(edges=E, n_alloc=len(alloc), dt70_s=round(dt70, 2),
               load_s=None, peak_MB=round((Xu.nbytes * 5) / 1e6, 0),
               elapsed_s=sec())
json.dump(summary, open(BASE + "/_feas_timing.json", "w"), indent=1)
print("\nTIMING", json.dumps(summary))
