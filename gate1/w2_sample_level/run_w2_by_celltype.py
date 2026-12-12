#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
W2b 细胞类型分层：检验 2d Sham vs 2d Stroke 的边集富集是否由细胞构成漂移驱动
规则同 FROZEN_RULES.md；仅改变分析子集（parent 细胞类型）
"""
import os, csv, gzip, itertools, math
import numpy as np
from collections import defaultdict
from scipy.stats import binom

BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
DET_MIN = 0.01; MIN_CELLS = 150

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
sel = [r for r in libs if (r["timepoint"], r["arm"]) in (("2d","Sham"), ("2d","Stroke"))]
na = sum(1 for r in sel if r["arm"] == "Sham"); nb = len(sel) - na

edges = []
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A","B"):
        s,t = r["source"].strip(), r["target"].strip()
        if s and t and s != t: edges.append((s,t))
edges = sorted(set(edges))
need = sorted({g for e in edges for g in e}); needset=set(need)

def load(row):
    d = os.path.join(DATA, row["gsm"])
    mf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    par, n= {}, 0
    with gzip.open(os.path.join(d, mf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            par[m[""]] = m.get("parent") or "NA"
    rows=[]; bc=None; first=True
    with gzip.open(os.path.join(d, cf), "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            i = line.find(",")
            if i < 0: continue
            nm = line[:i].strip().strip('"')
            if nm.startswith('"') and nm.endswith('"'): nm = nm[1:-1]
            if first:
                bc = [b.strip().strip('"') for b in line[i+1:].strip().split(",")]
                first = False; continue
            if nm not in needset: continue
            v = np.fromstring(line[i+1:].replace('"',''), sep=",")
            if v.size == len(bc): rows.append((nm, v.astype(np.float32)))
    return {"genes":[g for g,_ in rows], "X":np.vstack([v for _,v in rows]) if rows else None,
            "par":np.array([par.get(b,"NA") for b in bc])}

print("loading", len(sel), "libraries ...")
L = [load(r) for r in sel]
genes = sorted(set.intersection(*[set(x["genes"]) for x in L]))
gi = {g:i for i,g in enumerate(genes)}

def run(mask_fn, label):
    Xs = []
    for x in L:
        m = mask_fn(x["par"])
        if m.sum() < MIN_CELLS: return dict(stratum=label, status=f"skip(<{MIN_CELLS} cells in some lib)", E=0)
        Xs.append(x["X"][:, m])
    nl = len(Xs); ncell = [x.shape[1] for x in Xs]
    det = [{g: float((X[gi[g]]>0).mean()) for g in genes} for X in Xs]
    est = [(s,t) for (s,t) in edges if s in gi and t in gi
           and all(det[k][s]>=DET_MIN and det[k][t]>=DET_MIN for k in range(nl))]
    if len(est) < 50: return dict(stratum=label, status="skip(<50 estimable edges)", E=len(est))
    S = np.zeros((len(est), nl, 6))
    for k,X in enumerate(Xs):
        for st in range(0,len(est),400):
            ch=est[st:st+400]
            A=X[[gi[s] for s,_ in ch]]; B=X[[gi[t] for _,t in ch]]
            n=X.shape[1]
            S[st:st+len(ch),k,0]=n; S[st:st+len(ch),k,1]=A.sum(1); S[st:st+len(ch),k,2]=B.sum(1)
            S[st:st+len(ch),k,3]=(A*A).sum(1); S[st:st+len(ch),k,4]=(B*B).sum(1); S[st:st+len(ch),k,5]=(A*B).sum(1)
    n_,sx,sy,sxx,syy,sxy = [S[...,i] for i in range(6)]
    with np.errstate(invalid="ignore",divide="ignore"):
        r = (n_*sxy-sx*sy)/np.sqrt((n_*sxx-sx*sx)*(n_*syy-sy*sy))
    r = np.clip(r,-0.999,0.999); good = np.isfinite(r).all(1); r = r[good]
    z = np.arctanh(r)
    obs = z[:,na:].mean(1)-z[:,:na].mean(1); tot = z.sum(1)
    M = np.array([[1 if i in c else 0 for i in range(nl)] for c in itertools.combinations(range(nl),na)])
    dW = (tot[:,None]-2*(z@M.T))/na
    p = (np.abs(dW)>=np.abs(obs)[:,None]-1e-12).sum(1)/len(M)
    pmin = 2.0/len(M); k = int((p<=pmin+1e-9).sum())
    return dict(stratum=label, status="ok", E=len(p), pmin=round(pmin,4), n_floor=k,
                expected=round(len(p)*pmin,1), xfold=round(k/(len(p)*pmin),2),
                binom_p=f"{binom.sf(k-1,len(p),pmin):.2e}",
                cells="/".join(str(c) for c in ncell), med_abs_dW=round(float(np.median(np.abs(obs))),3))

out = [run(lambda p: np.ones_like(p,bool), "all cells (mixed)")]
for ct in ["MdC","Mg","EC","DC","Gran"]:
    out.append(run(lambda p, c=ct: p==c, ct))

with open(os.path.join(BASE,"W2b_celltype_enrichment.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=["stratum","status","E","pmin","n_floor","expected","xfold","binom_p","cells","med_abs_dW"])
    w.writeheader()
    for o in out: w.writerow(o)
for o in out: print(o)
