# -*- coding: utf-8 -*-
"""深度匹配检验：先在原始 counts 上锁定边集，再 binomial thinning；uniform=全部细胞同深度，pseudo=纯深度伪对照。

标准化：y = log1p( counts / nCount_RNA * 1e4 )，nCount_RNA 取 metadata 的全转录组总 counts
（Seurat LogNormalize 同式）。检出率仍用**原始 counts > 0** 判定。

其余口径同 feas_v7：逐库 Pearson -> Fisher-z -> 4 库均值差、C(8,4)=70 分配、
端点检出率 1%、W3-R1 细胞门槛 50、随机集保留 TF 出度并匹配 target 检出率分箱。
只读，不写稿件。
"""
import os, csv, gzip, itertools, time, json
from collections import defaultdict
import numpy as np

ROOT = r"C:/D/workbuddy/科研/虚拟敲除/gate1"
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
DET_MIN = 0.01
MIN_CELLS = 50
SCALE = 1e4
NRAND = int(os.environ.get("NRAND", "200"))
STRATA = os.environ.get("STRATA", "all,Mg,EC").split(",")
CONTRAST = os.environ.get("CONTRAST", "injury")   # injury: 2d Sham vs 2d Stroke | time: 2d Stroke vs 14d Stroke
NORM = os.environ.get("NORM", "logcpm")           # logcpm | raw
PAIR = os.environ.get("PAIR", "real")             # real: 换 target（默认）| shuf: 只打乱 source–target 配对
MODE = os.environ.get("MODE", "uniform")              # uniform: 全部细胞降到同一深度 | pseudo: 每条件 2 最深库降采样，构造纯深度伪对照
DS = int(os.environ.get("DOWNSAMPLE", "300"))         # 目标全转录组深度（counts/cell）
t0 = time.time()

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
grp = defaultdict(list)
for r in libs:
    grp[(r["timepoint"], r["arm"])].append(r)
if CONTRAST == "time":
    order = grp[("2d", "Stroke")] + grp[("14d", "Stroke")]
else:
    order = grp[("2d", "Sham")] + grp[("2d", "Stroke")]
assert len(order) == 8, len(order)

edges = set()
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A", "B"):
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t:
            edges.add((s, t))
edges = sorted(edges)
needset = {g for e in edges for g in e}
need = sorted(needset)


def load_lib(row):
    d = os.path.join(DATA, row["gsm"])
    mf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    par, depth = {}, []
    with gzip.open(os.path.join(d, mf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            par[m[""]] = m.get("parent") or "NA"
            depth.append(float(m["nCount_RNA"]))
    rows, bc, first = [], None, True
    with gzip.open(os.path.join(d, cf), "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            i = line.find(",")
            if i < 0:
                continue
            nm = line[:i].strip().strip('"')
            if first:
                bc = [b.strip().strip('"') for b in line[i + 1:].strip().split(",")]
                first = False
                continue
            if nm not in needset:
                continue
            v = np.fromstring(line[i + 1:].replace('"', ''), sep=",")
            if v.size == len(bc):
                rows.append((nm, v.astype(np.float32)))
    return ({nm: v for nm, v in rows}, len(bc),
            np.array([par.get(b, "NA") for b in bc]), np.array(depth))


mats, ncell, PAR, DEP = [], [], [], []
for r in order:
    dd, n, pa, de = load_lib(r)
    mats.append(dd); ncell.append(n); PAR.append(pa); DEP.append(de)
print("[%.0fs] loaded 8 libraries (%d cells)" % (time.time() - t0, sum(ncell)), flush=True)
med0 = [float(np.median(DEP[k])) for k in range(8)]
print("[%.0fs] library median depth BEFORE: %s" % (time.time() - t0, ["%.0f" % x for x in med0]), flush=True)
if MODE == "pseudo":
    arms = [r["arm"] for r in order]
    thin = set()
    for a in sorted(set(arms)):
        idx = sorted([k for k in range(8) if arms[k] == a], key=lambda k: -med0[k])
        thin.update(idx[:2])
    perm = sorted(thin) + [k for k in range(8) if k not in thin]
    mats = [mats[k] for k in perm]; ncell = [ncell[k] for k in perm]
    PAR = [PAR[k] for k in perm]; DEP = [DEP[k] for k in perm]
    order = [order[k] for k in perm]
    THIN_IDX = set(range(4))
    print("pseudo-contrast: shallow arm = %s | deep arm = %s" % (perm[:4], perm[4:]), flush=True)
    print("   arms within shallow: %s | within deep: %s"
          % ([r["arm"] for r in order[:4]], [r["arm"] for r in order[4:]]), flush=True)
else:
    THIN_IDX = set(range(8))

gcommon = [g for g in need if all(g in m for m in mats)]
gi = {g: i for i, g in enumerate(gcommon)}
G = len(gcommon)
RAW = np.zeros((G, sum(ncell)), np.float32)
DEPTH = np.zeros(sum(ncell))
for k, m in enumerate(mats):
    off = sum(ncell[:k])
    RAW[:, off:off + ncell[k]] = np.vstack([m[g] for g in gcommon])
    DEPTH[off:off + ncell[k]] = DEP[k]
del mats


AO = [(gi[s], gi[t]) for s, t in edges if s in gi and t in gi]
M = np.zeros((70, 8))
for ci, c in enumerate(itertools.combinations(range(8), 4)):
    M[ci, list(c)] = 1
NPERM = M.shape[0]


def core(ti, tj, segs):
    E = len(ti)
    S = np.zeros((E, 8, 6), np.float64)
    for k, seg in enumerate(segs):
        A = seg[ti]; B = seg[tj]
        S[:, k, 0] = seg.shape[1]
        S[:, k, 1] = A.sum(1, dtype=np.float64); S[:, k, 2] = B.sum(1, dtype=np.float64)
        S[:, k, 3] = (A * A).sum(1, dtype=np.float64); S[:, k, 4] = (B * B).sum(1, dtype=np.float64)
        S[:, k, 5] = (A * B).sum(1, dtype=np.float64)
        del A, B
    n, sx, sy, sxx, syy, sxy = [S[..., i] for i in range(6)]
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (n * sxy - sx * sy) / np.sqrt((n * sxx - sx * sx) * (n * syy - sy * sy))
    r[~np.isfinite(r)] = np.nan
    np.clip(r, -0.999, 0.999, out=r)
    good = np.isfinite(r).all(1)
    r = r[good]
    z = np.arctanh(r)
    obs = np.nanmean(z[:, 4:], 1) - np.nanmean(z[:, :4], 1)
    tot = np.nansum(z, 1)
    sumA = np.where(np.isnan(z), 0.0, z) @ M.T
    dW = (tot[:, None] - sumA) / 4 - sumA / 4
    p = (np.abs(dW) >= np.abs(obs)[:, None] - 1e-12).sum(1) / NPERM
    floor = np.abs(p - 2.0 / NPERM) < 1e-9
    Ef = r.shape[0]
    k = int(floor.sum())
    exp = 2.0 * Ef / NPERM
    return dict(E=Ef, floor=k, exp=exp, fold=k / exp,
                pos=float((obs[floor] > 0).mean()) if k else None)


# ---- 降采样前锁定边集（检出率用原始 counts 判定，保证前后同一批边）----
PREDET = {}
for name in STRATA:
    keep = (lambda p: np.ones_like(p, bool)) if name == "all" else (lambda p: p == name)
    masks = [keep(PAR[k]) for k in range(8)]
    cnt = [int(m.sum()) for m in masks]
    det = np.zeros((G, 8), np.float32)
    for k in range(8):
        off = sum(ncell[:k])
        raw = RAW[:, off:off + ncell[k]][:, masks[k]]
        det[:, k] = (raw > 0).mean(1)
        del raw
    PREDET[name] = (masks, cnt, det.min(1))
print("[%.0fs] pre-thinning detection locked" % (time.time() - t0), flush=True)

# ---- 深度匹配降采样 ----
f = np.ones(sum(ncell), np.float64)
for k in sorted(THIN_IDX):
    off = sum(ncell[:k]); sl = slice(off, off + ncell[k])
    f[sl] = np.minimum(1.0, DS / np.maximum(DEPTH[sl], 1.0))
rng_ds = np.random.default_rng(777)
for k in sorted(THIN_IDX):
    off = sum(ncell[:k]); sl = slice(off, off + ncell[k])
    RAW[:, sl] = rng_ds.binomial(RAW[:, sl].astype(np.int32), f[None, sl]).astype(np.float32)
med_after = []
for k in range(8):
    off = sum(ncell[:k]); sl = slice(off, off + ncell[k])
    med_after.append(float(np.median(DEPTH[sl] * f[sl])))
print("[%.0fs] thinning done (target %d on %d libs) | median depth AFTER: %s"
      % (time.time() - t0, DS, len(THIN_IDX), ["%.0f" % x for x in med_after]), flush=True)

# ---- 标准化（在降采样后的矩阵上做）----
if NORM == "raw":
    Y = RAW.copy()
    print("[%.0fs] NORM=raw on thinned counts" % (time.time() - t0), flush=True)
else:
    Y = np.empty_like(RAW)
    for k in range(len(ncell)):
        off = sum(ncell[:k]); sl = slice(off, off + ncell[k])
        tot = np.maximum(DEPTH[sl] * f[sl], 1.0).astype(np.float32)
        Y[:, sl] = np.log1p(RAW[:, sl] / tot[None, :] * np.float32(SCALE))
    print("[%.0fs] log1p(CPM) on thinned counts" % (time.time() - t0), flush=True)

out_all = []
for name in STRATA:
    masks, cnt, mindet = PREDET[name]
    if min(cnt) < MIN_CELLS:
        print("\n== %s SKIP (%s < %d)" % (name, cnt, MIN_CELLS), flush=True)
        out_all.append({"stratum": name, "status": "skip"})
        continue
    segs, off = [], 0
    for k in range(8):
        segs.append(np.ascontiguousarray(Y[:, off:off + ncell[k]][:, masks[k]]))
        off += ncell[k]
    est = [(i, j) for i, j in AO if mindet[i] >= DET_MIN and mindet[j] >= DET_MIN]
    print("\n== %s | cells %s | E %d" % (name, cnt, len(est)), flush=True)

    ti0 = np.array([p[0] for p in est]); tj0 = np.array([p[1] for p in est])
    real = core(ti0, tj0, segs)
    print("   REAL fold=%.3f floor=%d exp=%.1f pos=%.0f%%"
          % (real["fold"], real["floor"], real["exp"], 100 * (real["pos"] or 0)), flush=True)

    bins = np.digitize(mindet, [0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75])
    pool = defaultdict(list)
    for g_, b in enumerate(bins):
        if mindet[g_] >= DET_MIN:
            pool[b].append(g_)
    rng = np.random.default_rng(2026)
    folds = []
    tstrat = time.time()
    for rep in range(NRAND):
        if PAIR == "shuf":
            ti_r = ti0[rng.permutation(len(ti0))]
            d = core(ti_r, tj0, segs)
        else:
            rp_t, seen = [], set()
            for i, j in est:
                cand = pool[bins[j]]
                for _ in range(40):
                    pick = int(cand[rng.integers(len(cand))])
                    if pick != i and (i, pick) not in seen:
                        break
                seen.add((i, pick))
                rp_t.append(pick)
            d = core(ti0, np.array(rp_t), segs)
        folds.append(round(d["fold"], 4))
        if (rep + 1) % 50 == 0:
            print("   [%d/%d] %.0fs | running mean %.3f range %.2f-%.2f"
                  % (rep + 1, NRAND, time.time() - tstrat,
                     float(np.mean(folds)), min(folds), max(folds)), flush=True)
    fa = np.array(folds)
    exceed = int((fa >= real["fold"] - 1e-9).sum())
    rec = dict(stratum=name, status="ok", cells=cnt, E=real["E"], floor=real["floor"],
               exp=round(real["exp"], 2), real_fold=round(real["fold"], 4),
               real_pos=round(real["pos"] or 0, 3),
               rand_mean=round(float(fa.mean()), 4), rand_sd=round(float(fa.std(ddof=1)), 4),
               rand_min=round(float(fa.min()), 4), rand_max=round(float(fa.max()), 4),
               rand_q025=round(float(np.percentile(fa, 2.5)), 4),
               rand_q975=round(float(np.percentile(fa, 97.5)), 4),
               n_rand=NRAND, exceed=exceed, emp_p=(1 + exceed) / (1 + NRAND),
               z_of_real=round(float((real["fold"] - fa.mean()) / (fa.std(ddof=1) + 1e-12)), 3),
               ratio_over_mean=round(real["fold"] / float(fa.mean()), 3),
               normalisation=("raw counts on thinned matrix" if NORM == "raw"
                              else "log1p(CPM x1e4, nCount_RNA) on thinned matrix"),
               folds=folds, elapsed_s=round(time.time() - tstrat, 1))
    out_all.append(rec)
    print("   => REAL %.3fx vs rand %.3f +- %.3f (%.2f-%.2f) | exceed %d/%d | emp_p %.4f | ratio %.3f"
          % (real["fold"], fa.mean(), fa.std(ddof=1), fa.min(), fa.max(),
             exceed, NRAND, (1 + exceed) / (1 + NRAND), real["fold"] / fa.mean()), flush=True)

print("\n" + "=" * 100, flush=True)
print("%-6s %6s %6s %8s %18s %16s %8s %7s %6s" %
      ("stratum", "E", "floor", "REAL", "rand mean±sd", "rand 2.5-97.5%", "emp_p", "ratio", "pos"), flush=True)
for o in out_all:
    if o.get("status") != "ok":
        print("%-6s %s" % (o["stratum"], o.get("status")), flush=True)
        continue
    print("%-6s %6d %6d %7.2fx %9.2f±%.2f %8.2f-%6.2f %8.4f %7.3f %5.0f%%" %
          (o["stratum"], o["E"], o["floor"], o["real_fold"], o["rand_mean"], o["rand_sd"],
           o["rand_q025"], o["rand_q975"], o["emp_p"], o["ratio_over_mean"],
           100 * o["real_pos"]), flush=True)
print("\nelapsed %.0fs" % (time.time() - t0), flush=True)
json.dump(out_all, open(os.path.join(ROOT, "rewiring_study", "_feas_%s_%s_%s_%s_ds%d_%drand.json" % (CONTRAST, NORM, PAIR, MODE, DS, NRAND)), "w"), indent=1)
print("saved _feas_%s_%s_%s_%s_ds%d_%drand.json" % (CONTRAST, NORM, PAIR, MODE, DS, NRAND), flush=True)
