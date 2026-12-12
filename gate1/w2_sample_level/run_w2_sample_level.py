#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
W2 样本级重算：GSE225948 年轻组脑样本，库为独立单位
规则见同目录 FROZEN_RULES.md（R1–R10）
"""
import os, csv, gzip, itertools, math
import numpy as np
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
OUT = BASE
os.makedirs(OUT, exist_ok=True)
DET_MIN = 0.01

# ---------- 1. 选库 ----------
libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
grp = defaultdict(list)
for r in libs:
    grp[(r["timepoint"], r["arm"])].append(r)
for k in sorted(grp):
    print("group", k, "n_lib=", len(grp[k]))
A_KEYS = ("2d", "Sham"); B_KEYS = ("2d", "Stroke")
CMP1 = ("2d Sham vs 2d Stroke", grp[A_KEYS], grp[B_KEYS])
CMP2 = ("2d Stroke vs 14d Stroke", grp[B_KEYS], grp[("14d", "Stroke")])
ALL_LIBS = CMP1[1] + CMP1[2]   # 8 libraries (14d set is the same 8 minus one side; recompute per cmp)
print("cmp1:", len(CMP1[1]), "vs", len(CMP1[2]))

# ---------- 2. 先验边 ----------
edges = []
with open(PRIOR, encoding="utf-8") as f:
    rd = csv.DictReader(f, delimiter="\t")
    for r in rd:
        if r["confidence"] not in ("A", "B"):
            continue
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t:
            edges.append((s, t))
edges = sorted(set(edges))
need = sorted({g for e in edges for g in e})
print("prior A+B edges:", len(edges), "unique genes:", len(need))

# ---------- 3. 逐库读矩阵（只留 need 基因） ----------
def load_lib(row):
    gsm = row["gsm"]; d = os.path.join(DATA, gsm)
    metaf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cntf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    ct = {}
    with gzip.open(os.path.join(d, metaf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            ct[m[""]] = m.get("sub.celltype") or "NA"
    needset = set(need)
    rows, barcodes = [], None
    with gzip.open(os.path.join(d, cntf), "rt", encoding="utf-8", errors="replace") as fh:
        first = True
        for line in fh:
            i = line.find(",")
            if i < 0: continue
            name = line[:i].strip().strip('"')
            if first:
                barcodes = [b.strip().strip('"') for b in line[i+1:].strip().split(",")]
                first = False
                continue
            nm = name[1:-1] if name.startswith('"') else name
            if nm not in needset: continue
            vals = np.fromstring(line[i+1:].replace('"', ''), sep=",")
            if vals.size != len(barcodes): continue
            rows.append((nm, vals.astype(np.float32)))
    genes = [g for g, _ in rows]
    X = np.vstack([v for _, v in rows]) if rows else np.zeros((0, 0), np.float32)
    return {"gsm": gsm, "genes": genes, "X": X, "n": X.shape[1] if X.size else 0,
            "ct": np.array([ct.get(b, "NA") for b in barcodes]),
            "tp": row["timepoint"], "arm": row["arm"]}

print("loading 12 libraries ...")
loaded = {}
for r in sorted({x["gsm"]: x for x in (CMP1[1] + CMP1[2] + CMP2[2])}.values(), key=lambda z: z["gsm"]):
    loaded[r["gsm"]] = load_lib(r)
    print("  ", r["gsm"], r["timepoint"], r["arm"], loaded[r["gsm"]]["X"].shape)

def run_cmp(name, la, lb):
    L = [loaded[r["gsm"]] for r in (la + lb)]
    nl = len(L)
    # [FIX 2026-12-11] X 的行是库内文件序，不是 ASCII 序。
    # 旧写法 sorted(set.intersection(...)) 会把 ~100% 的基因错位（19,704 基因中 4,084/4,085 错），
    # 使先验边上的相关实际算成另外两个基因。改用库内载入序，并逐库建位置表。
    gsets = [set(l["genes"]) for l in L]
    genes = [g for g in L[0]["genes"] if all(g in s for s in gsets)]
    gi_lib = [{g: i for i, g in enumerate(l["genes"])} for l in L]
    gi = {g: i for i, g in enumerate(genes)}   # 仅用于边/基因名成员判断
    # 检出率
    det = [{g: float((L[k]["X"][gi_lib[k][g]] > 0).mean()) for g in genes} for k in range(nl)]
    # 可估计边
    est = []
    for (s, t) in edges:
        if s not in gi or t not in gi: continue
        if all(det[k][s] >= DET_MIN and det[k][t] >= DET_MIN for k in range(nl)):
            est.append((s, t))
    print(f"[{name}] genes {len(genes)}, estimable edges {len(est)} / {len(edges)}")

    # 逐库 sum 统计量
    S = np.zeros((len(est), nl, 6))
    for k, mi in enumerate(L):
        X = mi["X"]; n = X.shape[1]
        for st in range(0, len(est), 400):
            ch = est[st:st+400]
            ia = np.array([gi_lib[k][s] for s, _ in ch]); ib = np.array([gi_lib[k][t] for _, t in ch])
            A = X[ia]; B = X[ib]
            S[st:st+len(ch), k, 0] = n
            S[st:st+len(ch), k, 1] = A.sum(1)
            S[st:st+len(ch), k, 2] = B.sum(1)
            S[st:st+len(ch), k, 3] = (A*A).sum(1)
            S[st:st+len(ch), k, 4] = (B*B).sum(1)
            S[st:st+len(ch), k, 5] = (A*B).sum(1)
        del X

    def pearson(s):
        n, sx, sy, sxx, syy, sxy = s[..., 0], s[..., 1], s[..., 2], s[..., 3], s[..., 4], s[..., 5]
        vx = n*sxx - sx*sx; vy = n*syy - sy*sy
        cov = n*sxy - sx*sy
        with np.errstate(invalid="ignore", divide="ignore"):
            r = cov / np.sqrt(vx*vy)
        r[~np.isfinite(r)] = np.nan
        return np.clip(r, -0.999, 0.999)

    na, nb = len(la), len(lb)
    r_lib = pearson(S)                                  # (E, nl)
    good = np.isfinite(r_lib).all(1)                     # 任一边出现 NaN 则剔除
    r_lib = r_lib[good]; S = S[good]
    est = [e for e, g in zip(est, good) if g]
    z_lib = np.arctanh(r_lib)
    obs = np.nanmean(z_lib[:, na:], 1) - np.nanmean(z_lib[:, :na], 1)
    tot = np.nansum(z_lib, 1)
    M = np.zeros((70, nl)); combos = list(itertools.combinations(range(nl), na))
    for ci, c in enumerate(combos): M[ci, list(c)] = 1
    Za = np.where(np.isnan(z_lib), 0.0, z_lib)
    sumA = Za @ M.T
    # 置换统计量必须与观测统计量同式：mean_B - mean_A（本数据 na=nb=4，但按通式写以防误用）
    dW_all = (tot[:, None] - sumA) / nb - sumA / na
    p = (np.abs(dW_all) >= np.abs(obs)[:, None] - 1e-12).sum(1) / len(combos)

    # 池化细胞级（同一批库拼接）
    rs = S[:, :na].sum(1); rb = S[:, na:].sum(1)
    r_pool_a = pearson(rs); r_pool_b = pearson(rb)
    dW_pool = r_pool_b - r_pool_a

    def bh(pv):
        pv = np.asarray(pv, float); m = len(pv); o = np.argsort(pv)
        q = np.empty(m); prev = 1.0
        for i in range(m-1, -1, -1):
            prev = min(prev, pv[o[i]] * m / (i+1)); q[o[i]] = prev
        return q
    qv = bh(p)

    # 细胞级解析 p（同一批库拼接，仅用于量化膨胀）
    nA = float(rs[:, 0].sum()); nB = float(rb[:, 0].sum())
    with np.errstate(invalid="ignore", divide="ignore"):
        se = np.sqrt(1.0/(nA-3) + 1.0/(nB-3))
        zc = (np.arctanh(np.clip(r_pool_b, -0.999, 0.999)) -
              np.arctanh(np.clip(r_pool_a, -0.999, 0.999))) / se
    p_cell = np.array([math.erfc(abs(v)/math.sqrt(2)) for v in zc])
    q_cell = bh(p_cell)

    rows = []
    for i, (s, t) in enumerate(est):
        rows.append(dict(comparison=name, source=s, target=t,
                         r_A=np.nanmean(r_lib[i, :na]), r_B=np.nanmean(r_lib[i, na:]),
                         delta_W_z=obs[i], delta_W_r=math.tanh(obs[i]),
                         delta_W_pool_r=dW_pool[i],
                         p_exact_70=p[i], q_BH=qv[i],
                         p_cell=p_cell[i], q_cell=q_cell[i],
                         n_cells_A=nA, n_cells_B=nB))
    return rows, est, r_lib, obs, dW_pool, name

r1, est1, z1, obs1, pool1, n1 = run_cmp(CMP1[0], CMP1[1], CMP1[2])
r2, est2, z2, obs2, pool2, n2 = run_cmp(CMP2[0], CMP2[1], CMP2[2])

hdr = ["comparison","source","target","r_A","r_B","delta_W_z","delta_W_r","delta_W_pool_r",
       "p_exact_70","q_BH","p_cell","q_cell","n_cells_A","n_cells_B"]
def dump(rows, fn):
    with open(os.path.join(OUT, fn), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=hdr); w.writeheader()
        for r in sorted(rows, key=lambda x: x["p_exact_70"]):
            w.writerow({k: (round(r[k], 6) if isinstance(r[k], float) else r[k]) for k in hdr})
dump(r1, "W2_edges_sham2d_vs_stroke2d.csv")
dump(r2, "W2_edges_stroke2d_vs_14d.csv")

# ---------- 摘要 ----------
def summ(rows, est, obs, pool, r_lib, na, nb, name):
    p = np.array([r["p_exact_70"] for r in rows]); q = np.array([r["q_BH"] for r in rows])
    pcell = np.array([r["p_cell"] for r in rows]); qcell = np.array([r["q_cell"] for r in rows])
    from scipy.stats import binom
    ncomb = len(list(itertools.combinations(range(na+nb), na)))
    pmin = 2.0 / ncomb
    k = int((p <= pmin + 1e-9).sum())
    # 注：此处 binom_p 仅作描述性参考。边共享 TF / 靶基因 / 同一批库，非独立，
    # 独立伯努利假设不成立；边集层面的正式推断用联合置换零分布（W9/W10）。
    p_excess = float(binom.sf(k-1, len(p), pmin))
    tfs = defaultdict(list)
    for r in rows:
        tfs[r["source"]].append(abs(r["delta_W_r"]))
    tfr = sorted(((tf, max(v), len(v)) for tf, v in tfs.items() if len(v) >= 5), key=lambda x: -x[1])
    return dict(name=name, E=len(rows), pmin=pmin,
                n_p_le_pmin=int((p <= pmin + 1e-9).sum()),
                n_q05=int((q < 0.05).sum()),
                n_p01=int((p < 0.1).sum()),
                n_cell_q05=int((qcell < 0.05).sum()),
                p_excess=p_excess, expected_floor=len(p)*pmin,
                top=[(t, round(v, 4), c) for t, v, c in tfr[:12]],
                rho_pool_vs_sample=spearman(pool, [r["delta_W_r"] for r in rows]))

def spearman(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 5: return float("nan")
    ra = np.argsort(np.argsort(a[ok])); rb = np.argsort(np.argsort(b[ok]))
    return float(np.corrcoef(ra, rb)[0, 1])

s1 = summ(r1, est1, obs1, pool1, z1, len(CMP1[1]), len(CMP1[2]), n1)
s2 = summ(r2, est2, obs2, pool2, z2, len(CMP2[1]), len(CMP2[2]), n2)

with open(os.path.join(OUT, "W2_summary.txt"), "w", encoding="utf-8") as f:
    for s in (s1, s2):
        f.write(f"### {s['name']}\n")
        f.write(f"estimable edges = {s['E']}, p 分辨率下限 = {s['pmin']:.4f}\n")
        f.write(f"p <= pmin : {s['n_p_le_pmin']}  (零假设下期望 {s['expected_floor']:.1f}, 二项检验 p={s['p_excess']:.2e})\n")
        f.write(f"q_BH<0.05 : {s['n_q05']}   p<0.10 : {s['n_p01']}\n")
        f.write(f"细胞级 q<0.05（对照，仅量化膨胀）: {s['n_cell_q05']}\n")
        f.write(f"sample-level vs pooled-cell ΔW 排序 Spearman ρ = {s['rho_pool_vs_sample']:.3f}\n")
        f.write("TF 候选（max|ΔW_r|, 边数≥5）: " + ", ".join(f"{t}({v},{c})" for t, v, c in s['top']) + "\n\n")
print(open(os.path.join(OUT, "W2_summary.txt"), encoding="utf-8").read())
