#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round 7 safety trim for manuscript_v8.md.
Goal: remove ~80 redundant words so the EXCL count (exclude Abstract+References,
include Figure Legends) sits comfortably under 6000 on BOTH whitespace and token
metrics, without touching the L1-L5 evidence skeleton.
Every replacement is asserted to match exactly once -> zero silent corruption.
"""
import io, sys

PATH = "manuscript_v8.md"

# (old, new) -- each old must occur exactly once
REPL = [
    # R1: 3.6 redundant clause (rewiring axis already covered in 3.3-3.5)
    ("; the myelin-regeneration axis is recovered independently by the rewiring analysis (3.3\u20133.5). The signature",
     ". The signature"),
    # R2: 3.6 tighten duplicate-counting honesty disclosure
    ("A preliminary duplicate-counting scheme had spuriously suggested p = 0.048; we corrected this and do **not** claim significant enrichment.",
     "We corrected a preliminary duplicate-counting artefact (spurious p = 0.048) and do **not** claim significant enrichment."),
    # R3: 3.9 drop illustrative LR example list (axes already named)
    (" (e.g. Ccl2\u2192Ccr2, Cxcl10\u2192Cxcr3, Tnf\u2192Tnfrsf1a, C1qa\u2192C1qb)",
     ""),
    # R4: 4.1 remove redundant "treat TSC-GNN as ... framework built around interpretability, preferring"
    ("We therefore treat TSC-GNN as a virtual-perturbation framework built around interpretability, preferring DoRothEA's directed graph because only it renders rewiring as an interpretable \"whose regulation is enhanced/weakened\" statement.",
     "we therefore prefer DoRothEA's directed graph because only it renders rewiring as an interpretable \"whose regulation is enhanced/weakened\" statement."),
    # R6: 4.4 (Model capacity) de-duplicate reproducibility detail already in Methods 2.9/2.10
    ("Reproducibility relies on a `mygene` Ensembl-to-symbol mapping (Internet on first run; a pre-computed cache as Table S4 lets the pipeline run offline), a pinned `bbb_gnn` conda environment, and a manifest with cache SHA-256; the pipeline is released on GitHub with a Binder-ready notebook.",
     "Reproducibility relies on a pre-computed cache (Table S4) for offline Ensembl-to-symbol mapping, a pinned conda environment, and a SHA-256 manifest; the pipeline is released on GitHub."),
    # R8: Fig 8 legend drop redundant "the 18 program-linked pairs are in Table S10" (covered in 3.9 / Table S10)
    ("; the 18 program-linked pairs are in Table S10. The 24 h point",
     ". The 24 h point"),
    # R16: 4.4 (CellChat) drop duplicated Thrombospondin/Pericyte convergence detail (covered in 3.9 / line 107)
    (" (Thrombospondin, Pericyte\u2192Pericyte converge; 3.9, Supplementary Fig. S2)",
     ""),
    # R18: 3.4 drop redundant rho/Sox10 exemplar clause (restated in 3.4 next sentences)
    ("; the \u03c1 reflects TFs that drive rewiring in general, with *Sox10* the clean cross-cohort-reproduced exemplar.",
     "."),
    # R25: 4.3 trim rhetorical tail of module-level paradigm sentence
    ("TSC-GNN thus belongs to the module-level hypothesis-generation paradigm rather than earlier edge-level causality claims that failed adoption ^18, 36, 38^.",
     "TSC-GNN thus belongs to the module-level hypothesis-generation paradigm ^18, 36, 38^."),
]

def wc_ws(text):
    return len(text.split())
def wc_rx(text):
    import re
    return len(re.findall(r"[A-Za-z0-9_\u00d7\u00d7\-\+/]+", text))

def excl_counts(text):
    lines = text.splitlines(keepends=True)
    def find(needle):
        for i,l in enumerate(lines):
            if l.strip().startswith("##") and needle.lower() in l.lower():
                return i
        return None
    ai, ri, fi = find("abstract"), find("references"), find("figure legends")
    na = next((i for i in range(ai+1,len(lines)) if lines[i].strip().startswith("##") and "abstract" not in lines[i].lower()), None)
    abs_sec = lines[ai+1:na]
    ref_sec = lines[ri+1:(fi if fi else len(lines))]
    tot = wc_ws(text); aw = wc_ws("".join(abs_sec)); rw = wc_ws("".join(ref_sec))
    totr = wc_rx(text); awr = wc_rx("".join(abs_sec)); rwr = wc_rx("".join(ref_sec))
    return tot-aw-rw, totr-awr-rwr

with io.open(PATH, encoding="utf-8") as f:
    txt = f.read()

before_ws, before_rx = excl_counts(txt)
print(f"BEFORE  EXCL ws={before_ws}  rx={before_rx}")

for i,(old,new) in enumerate(REPL):
    c = txt.count(old)
    if c != 1:
        sys.stderr.write(f"ABORT: R{i} count={c}\n")
        sys.exit(1)
    txt = txt.replace(old, new, 1)

after_ws, after_rx = excl_counts(txt)
print(f"AFTER   EXCL ws={after_ws}  rx={after_rx}")
print(f"delta   ws={before_ws-after_ws}  rx={before_rx-after_rx}")
print(f"ws under 6000? {'PASS' if after_ws<6000 else 'FAIL'} (buffer {6000-after_ws})")
print(f"rx under 6000? {'PASS' if after_rx<6000 else 'FAIL'} (buffer {6000-after_rx})")

with io.open(PATH, "w", encoding="utf-8") as f:
    f.write(txt)
print("WROTE manuscript_v8.md")
