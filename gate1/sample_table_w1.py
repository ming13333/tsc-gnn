#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
W1 样本表：GSE225948 cell -> library -> pool -> group 对照表 + 端点检出率 + 精确置换 p 下限
输出目录：gate1/rewiring_study/w1_sample_table/
"""
import csv, gzip, os, re, json
from collections import defaultdict, OrderedDict
from math import comb

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "GSE225948")
OUT  = os.path.join(BASE, "w1_sample_table")
os.makedirs(OUT, exist_ok=True)

GENES = ["Plp1","Lsamp","Ank3","Mbp","Mobp","Sox10","Tcf4","Limch1",
         "Klf4","Klf2","Thbd","Nos3","Erg","Fli1","Epas1","Slc7a5",
         "Cebpb","Il1b","Gata2","Tcf12","Sox2","Sox9"]
GSET = set(GENES)

def parse_tp(desc):
    m = re.match(r"\s*(\d+)\s*d", str(desc))
    return (m.group(1) + "d") if m else "NA"

def read_meta(path):
    rows = []
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        rd = csv.reader(f)
        hdr = [h.strip().strip('"') for h in next(rd)]
        for r in rd:
            if not r or r[0] == "":
                continue
            rows.append(dict(zip(hdr, [x.strip().strip('"') for x in r])))
    return rows

libs = []
per_ct = defaultdict(lambda: defaultdict(int))          # (groupkey) -> celltype -> n
det = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # gene -> groupkey -> [nz, total]

gsm_dirs = sorted([d for d in os.listdir(DATA) if d.startswith("GSM")])
for d in gsm_dirs:
    dpath = os.path.join(DATA, d)
    metaf = [x for x in os.listdir(dpath) if x.endswith("metadata.csv.gz")]
    cntf  = [x for x in os.listdir(dpath) if x.endswith("counts.csv.gz")]
    if not metaf or not cntf:
        continue
    meta = read_meta(os.path.join(dpath, metaf[0]))
    if not meta:
        continue
    r0 = meta[0]
    lib = {
        "gsm": d,
        "file": os.path.basename(cntf[0]),
        "study_ident": r0.get("study.ident", ""),
        "tissue": r0.get("tissue", ""),
        "age": r0.get("age", ""),
        "sex": r0.get("sex", ""),
        "treatment": r0.get("treatment", ""),
        "replicate": r0.get("Replicate", ""),
        "sample_desc": r0.get("Sample_description", ""),
        "timepoint": parse_tp(r0.get("Sample_description", "")),
        "n_cells": len(meta),
    }
    tr = str(lib["treatment"]).upper()
    lib["arm"] = "Sham" if tr.startswith("SHAM") else "Stroke"
    ag = str(lib["age"]).upper()
    lib["age_group"] = ("Aged" if ag.startswith("M") else
                        "Young" if ag.startswith("W") else "NA")
    bc2ct = {}
    for m in meta:
        bc2ct[m[""]] = m.get("sub.celltype") or m.get("parent") or "NA"
        per_ct[(lib["tissue"], lib["age_group"], lib["timepoint"], lib["arm"])][bc2ct[m[""]]] += 1
    libs.append(lib)

    # 端点检出：只读目标基因行
    nz = defaultdict(int); tot = defaultdict(int)
    with gzip.open(os.path.join(dpath, cntf[0]), "rt", encoding="utf-8", errors="replace") as f:
        rd = csv.reader(f)
        hdr = [h.strip().strip('"') for h in next(rd)][1:]
        ct_of_col = [bc2ct.get(b, "NA") for b in hdr]
        for row in rd:
            if not row:
                continue
            g = row[0].strip().strip('"')
            if g not in GSET:
                continue
            vals = row[1:]
            for j, ct in enumerate(ct_of_col):
                if j >= len(vals):
                    break
                v = vals[j]
                if v in ("", "0", "0.0", "NA"):
                    continue
                try:
                    if float(v) > 0:
                        nz[(g, ct)] += 1
                except ValueError:
                    pass
            tot[g] += len(hdr)
    gkey = (lib["tissue"], lib["age_group"], lib["timepoint"], lib["arm"])
    for (g, ct), c in nz.items():
        det[g][gkey][0] += c
    for g in tot:
        det[g][gkey][1] += tot[g]

# ---------- 输出 1：library 级 ----------
p1 = os.path.join(OUT, "W1_library_table.csv")
with open(p1, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["gsm","study_ident","tissue","age","age_group","sex","treatment",
                                      "arm","timepoint","replicate","n_cells","sample_desc","file"])
    w.writeheader()
    for l in libs:
        w.writerow({k: l[k] for k in w.fieldnames})

# ---------- 输出 2：组级（n 独立 pool、n 细胞、细胞类型） ----------
grp = defaultdict(lambda: {"n_lib": 0, "n_cell": 0, "reps": [], "gsm": [], "desc": []})
for l in libs:
    k = (l["tissue"], l["age_group"], l["timepoint"], l["arm"])
    g = grp[k]
    g["n_lib"] += 1; g["n_cell"] += l["n_cells"]
    g["reps"].append(str(l["replicate"])); g["gsm"].append(l["gsm"])
    g["desc"].append(l["sample_desc"])
p2 = os.path.join(OUT, "W1_group_table.csv")
with open(p2, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["tissue","age_group","timepoint","arm","n_libraries_independent_units",
                "n_cells","replicates","gsm","celltype_composition","sample_description"])
    for k in sorted(grp):
        g = grp[k]
        comp = "; ".join(f"{ct}:{n}" for ct, n in sorted(per_ct[k].items(), key=lambda x: -x[1]))
        w.writerow([*k, g["n_lib"], g["n_cell"], "|".join(sorted(set(g["reps"]))),
                    "|".join(g["gsm"]), comp, g["desc"][0]])

# ---------- 输出 3：端点检出（组级） ----------
p3 = os.path.join(OUT, "W1_endpoint_detection.csv")
with open(p3, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["gene","tissue","age_group","timepoint","arm","detected_cells","total_cells","detection_rate"])
    for g in GENES:
        for k in sorted(det[g]):
            nz, tt = det[g][k]
            if tt == 0: continue
            w.writerow([g, *k, nz, tt, round(nz/tt, 4)])

# ---------- 输出 4：设计的可识别性 & 精确置换 p 下限 ----------
def pfloor(n1, n2):
    if n1 <= 0 or n2 <= 0: return None
    return round(2.0 / comb(n1 + n2, n1), 4)

comparisons = []
ages  = sorted(set(k[1] for k in grp))
tps   = sorted(set(k[2] for k in grp))
tiss  = sorted(set(k[0] for k in grp))
for age in ages:
    for tis in tiss:
        # (a) 同一时间点内的处理效应
        for tp in tps:
            ks = [k for k in grp if k[0] == tis and k[1] == age and k[2] == tp]
            arms = set(k[3] for k in ks)
            if {"Sham", "Stroke"} <= arms:
                n1 = grp[(tis, age, tp, "Sham")]["n_lib"]
                n2 = grp[(tis, age, tp, "Stroke")]["n_lib"]
                comparisons.append([f"{tis} {age} {tp}: Sham({n1}) vs Stroke({n2})",
                                    n1, n2, pfloor(n1, n2), "组内处理效应（可识别）"])
        # (b) 同一臂内跨时间点
        for arm in ["Stroke", "Sham"]:
            avail = sorted(set(k[2] for k in grp if k[0] == tis and k[1] == age and k[3] == arm))
            for i in range(len(avail)):
                for j in range(i + 1, len(avail)):
                    a, b = avail[i], avail[j]
                    n1 = grp[(tis, age, a, arm)]["n_lib"]
                    n2 = grp[(tis, age, b, arm)]["n_lib"]
                    tag = ("纯时间漂移对照（无卒中）" if arm == "Sham"
                           else "同臂时间变化（无同期 sham 对照）")
                    comparisons.append([f"{tis} {age}: {arm} {a}({n1}) vs {b}({n2})",
                                        n1, n2, pfloor(n1, n2), tag])

p4 = os.path.join(OUT, "W1_comparisons_pfloor.csv")
with open(p4, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["comparison","n_units_A","n_units_B","min_two_sided_p_exact","identifiability"])
    for c in comparisons:
        w.writerow(c)

print("libs:", len(libs))
for k in sorted(grp):
    print(k, "n_lib=", grp[k]["n_lib"], "n_cell=", grp[k]["n_cell"])
print("wrote:", p1, p2, p3, p4)
