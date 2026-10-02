# -*- coding: utf-8 -*-
"""Build Cover_Letter_iScience.docx — retargeted from the Bioinformatics cover letter."""
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study/Cover_Letter_iScience.docx"

doc = Document()
sec = doc.sections[0]
sec.left_margin = Cm(2.54); sec.right_margin = Cm(2.54)
sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)
st = doc.styles["Normal"]
st.font.name = "Times New Roman"; st.font.size = Pt(11)

def para(text="", bold=False, italic=False, align=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        r.bold = bold; r.italic = italic
        r.font.name = "Times New Roman"; r.font.size = Pt(11)
    return p

def body(text):
    para(text, space_after=10)

# Date
para("August 4, 2026")
para("")
# Editor block
para("iScience Editorial Office")
para("Cell Press")
para("Cambridge, MA, USA")
para("")
para("Dear iScience Editor,")
para("")

# Submission line
body("We submit our original research article, \u201cRecovering Temporal Regulatory Rewiring: "
     "An Interpretable Graph-Based Virtual Perturbation Framework Applied to Ischemic Stroke,\u201d "
     "by Ming Luo, Yimin Mei, Wangyang Ye, and Wenwu Huang, for consideration as a Research Article in iScience.")

# Why the work / framing
body("Virtual-perturbation tools are usually scored by how accurately they predict a held-out "
     "perturbation. That single score hides the question most biologists actually have: which "
     "regulatory edges change, and why. TSC-GNN works the other way around. It recovers edge-level "
     "rewiring of gene-regulatory networks from multi-timepoint single-cell transcriptomes, then "
     "follows the same transition through master regulators, cell\u2013cell communication, and candidate "
     "repurposable drugs. We applied it to ischemic stroke, using mouse cohorts sampled from 24 h to "
     "14 d after occlusion, and recovered the expected repair programme (Sox10 to myelin, \u0394W = +0.51) "
     "with cross-cohort reproducibility (\u03c1 = 0.48\u20130.55) and human conservation (SOX10 to myelin OR = 27).")

# The uncomfortable result
body("The result that anchors the paper is uncomfortable but, in our view, useful. Across 90 benchmark "
     "configurations a fixed causal graph with a linear readout beat a matched linear baseline in only "
     "4 and never did worse, so the graph brings no consistent predictive advantage. What it buys is "
     "legibility: only a graph can trace a change back to a specific edge and present it as a testable "
     "hypothesis. We separate prediction from interpretation and rank every claim on a five-level "
     "evidence ladder, from cross-cohort reproducibility up to causal support that is gated by biological context.")

# Why iScience
body("iScience is the right venue because its scope spans method and application across the life "
     "sciences, and the journal explicitly values transparent, reproducible, and even negative or "
     "constraining results. The framing here \u2014 a benchmark that honestly reports what a graph does "
     "and does not buy \u2014 is exactly the kind of methodological contribution iScience was built to "
     "publish. The analysis is quantitative throughout and built to be reproduced: the code is public "
     "at https://github.com/ming13333/tsc-gnn, every run carries a SHA-256 manifest, and all results "
     "are deterministic under a fixed seed.")

# Compliance / declarations
body("This manuscript is original, has not been published, and is not under consideration elsewhere. "
     "No related manuscripts are under consideration or in preparation by any of the authors. All "
     "authors have approved the manuscript and consent to submission to iScience. A Data and Code "
     "Availability statement is included in the manuscript. The authors declare no competing interests. "
     "The manuscript complies with iScience\u2019s policy on the use of generative AI in manuscript "
     "preparation; any such use is disclosed within the manuscript.")

# Reviewers
para("We suggest the following reviewers (full contact details provided in the submission system). "
     "Developers of tools directly benchmarked in the manuscript were excluded to avoid biased review:",
     space_after=6)
reviewers = [
    ("Cole Trapnell", "Professor, Department of Genome Sciences, University of Washington, Seattle, USA", "coletrap@uw.edu"),
    ("Yvan Saeys", "Associate Professor (VIB \u2013 Ghent University), Ghent, Belgium", "Yvan.Saeys@ugent.be"),
    ("Romain Lopez", "Assistant Professor, Courant Institute / Center for Genomics and Systems Biology, New York University, USA", "romain.lopez@nyu.edu"),
    ("Holger Heyn", "ICREA Professor, Single-Cell Genomics Group, CNAG-CRG, Barcelona, Spain", "hheyn@cnag.eu"),
    ("Lana X. Garmire", "Professor, Department of Computational Medicine & Bioinformatics, University of Michigan, Ann Arbor, USA", "garmire@umich.edu"),
]
for name, inst, email in reviewers:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.1
    r = p.add_run(f"{name} \u2014 {inst}; {email}")
    r.font.name = "Times New Roman"; r.font.size = Pt(11)

para("")
body("Thank you for considering our work. We look forward to your response.")

# Signature
para("Sincerely,", space_after=2)
para("Wenwu Huang, on behalf of all authors", space_after=2)
para("Corresponding Author / Lead Contact", space_after=2)
para("Department of Neurosurgery, The Fifth Affiliated Hospital of Wenzhou Medical University "
     "(Lishui Central Hospital), Lishui, Zhejiang, China, 323000", space_after=2)
para("Email: hwenwu321@gmail.com")

doc.save(OUT)
print("Saved:", OUT)
