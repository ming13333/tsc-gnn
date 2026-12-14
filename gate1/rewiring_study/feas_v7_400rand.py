# -*- coding: utf-8 -*-
"""B 路线主对照：深度残差化后，真实 A+B 先验 vs 400 个匹配随机先验。

随机集：保留真实边的 TF 与 TF 出度，target 换成检出率同分箱（7 档 mindet）的随机基因，
E 与真实集完全相同。经验 p 分辨率 = 1/401 = 0.0025。

口径其余部分同 feas_v5 / run_w3_ec_robustness.py（原始 counts、逐库 Pearson -> Fisher-z、
4 库均值差、C(8,4)=70 分配、端点检出率 1%、W3-R1 细胞门槛 50）。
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
NRAND = int(os.environ.get("NRAND", "400"))
STRATA = os.environ.get("STRATA", "all,Mg,EC").split(",")
t0 = time.time()

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
grp = defaultdict(list)
for r in libs:
    grp[(r["timepoint"], r["arm"])].append(r)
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

gcommon = [g for g in need if all(g in m for m in mats)]
gi = {g: i for i, g in enumerate(gcommon)}
G = len(gcommon)
X = np.zeros((G, sum(ncell)), np.float32)
DEPTH = np.zeros(sum(ncell))
for k, m in enumerate(mats):
    off = sum(ncell[:k])
    X[:, off:off + ncell[k]] = np.vstack([m[g] for g in gcommon])
    DEPTH[off:off + ncell[k]] = DEP[k]
del mats

# ---- 逐细胞深度残差化：y_g = x_g - (a_g + b_g * log10(nCount)) ----
LC = np.log10(np.maximum(DEPTH, 1.0)).astype(np.float64)
Xr = np.empty_like(X)
for k in range(len(ncell)):
    off = sum(ncell[:k]); sl = slice(off, off + ncell[k])
    c = LC[sl]; c0 = c - c.mean(); sxx = float(c0 @ c0)
    seg = X[:, sl].astype(np.float64)
    if sxx <= 1e-9:
        Xr[:, sl] = seg.astype(np.float32)
        continue
    b = (seg @ c0) / sxx
    a = seg.mean(1) - b * c.mean()
    Xr[:, sl] = (seg - (a[:, None] + b[:, None] * c[None, :])).astype(np.float32)
# 注意：X 保留，检出率必须用原始 counts 判定（残差值有一半为负，不能用 >0）
print("[%.0fs] depth-residualised %d genes x %d cells" % (time.time() - t0, G, Xr.shape[1]), flush=True)

AO = [(gi[s], gi[t]) for s, t in edges if s in gi and t in gi]
M = np.zeros((70, 8))
for ci, c in enumerate(itertools.combinations(range(8), 4)):
    M[ci, list(c)] = 1
NPERM = M.shape[0]


def core(ti, tj, segs):
    """segs: 每库已按分层切好的 (G, n_k) 连续块"""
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
    r, ti, tj = r[good], ti[good], tj[good]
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
                pos=float((obs[floor] > 0).mean()) if k else None), (ti, tj, good)


out_all = []
for name in STRATA:
    keep = (lambda p: np.ones_like(p, bool)) if name == "all" else (lambda p: p == name)
    masks = [keep(PAR[k]) for k in range(8)]
    cnt = [int(m.sum()) for m in masks]
    if min(cnt) < MIN_CELLS:
        print("\n== %s SKIP (%s < %d)" % (name, cnt, MIN_CELLS), flush=True)
        out_all.append({"stratum": name, "status": "skip"})
        continue
    segs, off = [], 0
    for k in range(8):
        seg = Xr[:, off:off + ncell[k]][:, masks[k]]
        segs.append(np.ascontiguousarray(seg))
        off += ncell[k]
    det = np.zeros((G, 8), np.float32)
    for k in range(8):
        off = sum(ncell[:k])
        raw = X[:, off:off + ncell[k]][:, masks[k]]
        det[:, k] = (raw > 0).mean(1)
        del raw
    mindet = det.min(1)
    est = [(i, j) for i, j in AO if mindet[i] >= DET_MIN and mindet[j] >= DET_MIN]
    print("\n== %s | cells %s | E %d" % (name, cnt, len(est)), flush=True)

    ti0 = np.array([p[0] for p in est]); tj0 = np.array([p[1] for p in est])
    real, _ = core(ti0, tj0, segs)
    print("   REAL fold=%.3f floor=%d exp=%.1f pos=%.0f%%"
          % (real["fold"], real["floor"], real["exp"], 100 * (real["pos"] or 0)), flush=True)

    bins = np.digitize(mindet, [0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75])
    pool = defaultdict(list)
    for g_, b in enumerate(bins):
        if mindet[g_] >= DET_MIN:
            pool[b].append(g_)
    rng = np.random.default_rng(2026)
    folds, jit = [], []
    tstrat = time.time()
    for rep in range(NRAND):
        rp_t, seen = [], set()
        for i, j in est:
            cand = pool[bins[j]]
            for _ in range(40):
                pick = int(cand[rng.integers(len(cand))])
                if pick != i and (i, pick) not in seen:
                    break
            seen.add((i, pick))
            rp_t.append(pick)
        d, _ = core(ti0, np.array(rp_t), segs)
        folds.append(round(d["fold"], 4))
        jit.append(round(d["floor"] / d["exp"], 4))
        if (rep + 1) % 50 == 0:
            print("   [%d/%d] %.0fs | running mean %.3f  range %.2f-%.2f"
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
               rand_q50=round(float(np.percentile(fa, 50)), 4),
               rand_q975=round(float(np.percentile(fa, 97.5)), 4),
               n_rand=NRAND, exceed=exceed, emp_p=(1 + exceed) / (1 + NRAND),
               z_of_real=round(float((real["fold"] - fa.mean()) / (fa.std(ddof=1) + 1e-12)), 3),
               ratio_over_mean=round(real["fold"] / float(fa.mean()), 3),
               folds=folds, elapsed_s=round(time.time() - tstrat, 1))
    out_all.append(rec)
    print("   => REAL %.3fx vs rand %.3f +- %.3f (%.2f-%.2f) | exceed %d/%d | emp_p %.4f | ratio %.3f"
          % (real["fold"], fa.mean(), fa.std(ddof=1), fa.min(), fa.max(),
             exceed, NRAND, (1 + exceed) / (1 + NRAND), real["fold"] / fa.mean()), flush=True)

print("\n" + "=" * 92, flush=True)
print("%-6s %6s %6s %8s %10s %22s %8s %7s" %
      ("stratum", "E", "floor", "REAL", "rand mean±sd", "rand 2.5-97.5%", "emp_p", "ratio"), flush=True)
for o in out_all:
    if o.get("status") != "ok":
        print("%-6s %s" % (o["stratum"], o.get("status")), flush=True)
        continue
    print("%-6s %6d %6d %7.2fx %6.2f±%.2f %10.2f-%7.2f %8.4f %7.3f" %
          (o["stratum"], o["E"], o["floor"], o["real_fold"], o["rand_mean"], o["rand_sd"],
           o["rand_q025"], o["rand_q975"], o["emp_p"], o["ratio_over_mean"]), flush=True)
print("\nelapsed %.0fs" % (time.time() - t0), flush=True)
json.dump(out_all, open(os.path.join(ROOT, "rewiring_study", "_feas_400rand_depthresid.json"), "w"), indent=1)
print("saved _feas_400rand_depthresid.json", flush=True)
