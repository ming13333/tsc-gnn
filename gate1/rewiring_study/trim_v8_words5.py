# -*- coding: utf-8 -*-
"""Fifth (final) trim pass. Target <=6000 (incl fig legends)."""
import sys
SRC = "manuscript_v8.md"
text = open(SRC, encoding="utf-8").read()

REPL = [
    ('''Acute onset (sham→24 h, 8 edges):** weak but consistent damage/inflammatory coupling (e.g. *Tbx21→Cxcr3*, ΔW = −0.21). ''',
     '''Acute onset (sham→24 h, 8 edges):** damage/inflammatory coupling (e.g. *Tbx21→Cxcr3*, ΔW = −0.21). '''),

    ('''A GNN on a fixed prior-knowledge GRN yields edge-level rewiring *only if* the graph is causal and the readout interpretable; evaluated solely by accuracy, the advantage is invisible and the method reverts to a shallow predictor that cannot beat a linear baseline ^17^. **We separate accuracy-oriented from interpretability-oriented GNN use; TSC-GNN pursues the latter.**''',
     '''A GNN on a fixed prior-knowledge GRN yields edge-level rewiring *only if* the graph is causal and the readout interpretable; the method otherwise reverts to a shallow predictor that cannot beat a linear baseline ^17^. **We separate accuracy-oriented from interpretability-oriented GNN use; TSC-GNN pursues the latter.**'''),

    ('''microglia/macrophages as dominant senders and receivers (e.g. Ccl2→Ccr2, Cxcl10→Cxcr3, Tnf→Tnfrsf1a, C1qa→C1qb), mirroring the immune activation captured by the GRN layer.''',
     '''microglia/macrophages as dominant senders and receivers (e.g. Ccl2→Ccr2, Cxcl10→Cxcr3, Tnf→Tnfrsf1a, C1qa→C1qb)'''),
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
print(f"OK: applied {len(REPL)} replacements")
