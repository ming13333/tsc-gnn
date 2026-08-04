# -*- coding: utf-8 -*-
"""Sixth trim pass — safety buffer via safe substring + verified full matches."""
import sys
SRC = "manuscript_v8.md"
text = open(SRC, encoding="utf-8").read()

# W1: safe substring (avoid superscript mismatch)
s_old = "(numpy 2.2.6 / scipy 1.15.3 / pandas 2.3.3), retaining cell-type composition"
s_new = "(numpy/scipy/pandas), retaining cell-type composition"
assert text.count(s_old) == 1, f"W1 substring count={text.count(s_old)}"
text = text.replace(s_old, s_new, 1)

REPL = [
    ('''SigCom LINCS: we queried `l1000_xpr` (CRISPR-KD, 140,603) and `l1000_oe` (33,782) with each TF's human DoRothEA program (≤500 targets).''',
     '''SigCom LINCS: we queried `l1000_xpr` (140,603 CRISPR-KD) and `l1000_oe` (33,782) with each TF's human DoRothEA program (≤500 targets).'''),

    ('''The graph's distinctive value is **interpretability**: a directed causal graph exposes *where* regulation remodels, at the resolution of individual TF→target edges, and *which* master regulators drive it, whereas a black-box linear or foundation-model readout compresses the perturbation to a single score and discards this structure.''',
     '''The graph's distinctive value is **interpretability**: a directed causal graph exposes *where* regulation remodels and *which* master regulators drive it, whereas a black-box linear or foundation-model readout compresses the perturbation to a single score and discards this structure.'''),

    ('''Rewiring was contrasted ischaemic vs control per cohort and time point (24 h, 48 h, 2 d, 14 d), reporting log₂(score_ischaemic/score_control).''',
     '''Rewiring was contrasted ischaemic vs control per cohort and time point (24 h, 48 h, 2 d, 14 d).'''),
]

errors=[]
for i,(old,new) in enumerate(REPL):
    c=text.count(old)
    if c!=1: errors.append((i,c,old[:70]))
if errors:
    print("ABORT:"); 
    for i,c,h in errors: print(f"  idx={i} count={c} {h!r}")
    sys.exit(1)
for old,new in REPL: text=text.replace(old,new,1)
open(SRC,"w",encoding="utf-8").write(text)
print("OK: applied W1 + 3 replacements")
