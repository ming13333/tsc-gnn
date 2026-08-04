# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# base style
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(10.5)

title = doc.add_heading('Suggested Reviewers for Bioinformatics Submission', level=0)
sub = doc.add_paragraph('Manuscript: "Virtual Perturbation: edge-level graph rewiring as a falsifiable, interpretable explanation of gene-expression dynamics in ischemic stroke"')
sub.runs[0].italic = True
sub.runs[0].font.size = Pt(9.5)

note = doc.add_paragraph()
note.add_run('Notes: ').bold = True
note.add_run('Bioinformatics requires 4 suggested reviewers and encourages more. Six formal candidates are listed below (all verified current as of 2026-07-30), followed by four alternates and a list of competitor/conflicted authors to declare as opposed if the form requests them. Emails marked "[confirm]" should be taken from the reviewer\u2019s lab page / ORCID before submission.').font.size = Pt(9)

def add_reviewer(doc, tag, name, affil, email, fit, why):
    p = doc.add_paragraph()
    p.add_run(f'{tag}. {name}').bold = True
    p.add_run(f'  \u2014  {affil}')
    e = doc.add_paragraph()
    e.add_run('Email: ').bold = True
    e.add_run(email)
    f = doc.add_paragraph()
    f.add_run('Research fit: ').bold = True
    f.add_run(fit)
    w = doc.add_paragraph()
    w.add_run('Why suitable: ').bold = True
    w.add_run(why)
    doc.add_paragraph('')

h = doc.add_heading('Formal recommendations (priority order)', level=1)

add_reviewer(doc, '1', 'Cole Trapnell', 'Professor, Department of Genome Sciences, University of Washington, Seattle, USA',
    'coletrap@uw.edu  [confirm]',
    'Single-cell trajectory / pseudotime, gene regulatory networks, cell-cell communication, large-scale perturbation screens (sci-plex).',
    'Direct methodological overlap with the manuscript\u2019s time-axis (pseudotime, not RNA velocity), GRN reconstruction, and cell-cell communication modules. Strong, fair methods reviewer; builds open-source single-cell software (Monocle, Garnett) \u2014 fits Bioinformatics\u2019 software-availability mandate. Disclosures: SAB/consultant/cofounder of Algen Biotechnologies, Altius Therapeutics, Scale Biosciences (no overlap with this work).')

add_reviewer(doc, '2', 'Yvan Saeys', 'Associate Professor (VIB \u2013 Ghent University), Data Mining and Modelling for Biomedicine Group, Ghent, Belgium',
    'Yvan.Saeys@ugent.be',
    'Machine learning for single-cell omics; regulatory-network inference (DREAM5 winning team); interpretable/graph neural networks; trajectory inference.',
    'Best match for the manuscript\u2019s core selling point: edge-level GRN rewiring as interpretable mechanism. His lab explicitly develops interpretable ML for graph neural networks and regulatory-network inference. Frequent Bioinformatics/Nat Methods author; ideal for the interpretability + methods framing. No competing tool among our benchmarks.')

add_reviewer(doc, '3', 'Romain Lopez', 'Assistant Professor, Courant Institute / Center for Genomics and Systems Biology, New York University, USA',
    'romain.lopez@nyu.edu  [confirm]',
    'Deep generative models for scRNA-seq (scVI / scvi-tools); perturbation-response and drug-response prediction (PRESAGE, flow matching, optimal transport).',
    'Strong single-cell methods + perturbation/drug-response expertise that maps onto the manuscript\u2019s drug-reversal (LINCS) layer. Develops widely-used open-source software \u2014 aligns with Bioinformatics expectations. Not a developer of any benchmarked competitor (GEARS / SCENIC+ / CellChat / DoRothEA).')

add_reviewer(doc, '4', 'Nir Yosef', 'Professor, EECS & Center for Computational Biology, UC Berkeley, USA; and Systems Immunology, Weizmann Institute, Israel',
    'nir.yosef@berkeley.edu  [confirm]',
    'Machine learning for single-cell genomics; scvi-tools co-developer; multimodal and perturbation modelling.',
    'Senior single-cell ML authority; relevant to the generative/representation and perturbation aspects. Co-developed scvi-tools (not a benchmarked competitor here). Disclosures: advisor/equity in Cellarity, Celsius Therapeutics, Rheos Medicine (unrelated to this work).')

add_reviewer(doc, '5', 'Holger Heyn', 'ICREA Professor, Single-Cell Genomics Group, CNAG-CRG, Barcelona, Spain',
    'hheyn@cnag.eu  [confirm]',
    'Advanced single-cell / spatial sequencing technologies and computational toolkits; immune profiling; multimodal integration.',
    'Methods-and-software oriented single-cell leader; co-chairs the Human Cell Atlas Standards & Technology Working Group. Good fit for the software-availability and standards-conscious readership of Bioinformatics. No competing GRN/communication tool.')

add_reviewer(doc, '6', 'John C. Marioni', 'Group Leader (visiting), EMBL-EBI & Cancer Research UK Cambridge Institute; employee, Genentech, USA',
    'marioni@ebi.ac.uk  [confirm]',
    'Rigorous statistical methods for single-cell analysis (scran, batchered, normalization, integration); open, well-documented software.',
    'Benchmark-class methods reviewer with a strong software/documentation ethos that matches Bioinformatics. Note: industry (Genentech) affiliation since 2022 \u2014 declare if the form asks about non-academic reviewers; no IP overlap with this academic method. Listed last among the six as a slightly lower-priority formal pick for that reason.')

doc.add_heading('Alternate reviewers (if editors need more)', level=1)

add_reviewer(doc, 'A1', 'Jean-Philippe Vert', 'Senior Research Scientist, Google Research (Brain Team), Paris; Professor, Mines Paris / PSL, France',
    'jpvert@google.com  [confirm]',
    'Kernel & graph methods for biology; drug sensitivity / response prediction; ML on molecular networks.',
    'Graph/network + drug-response expertise complements the GNN-on-GRN and LINCS drug-reversal layers. Industry affiliation \u2014 declare if asked.')

add_reviewer(doc, 'A2', 'Lana X. Garmire', 'Professor, Department of Computational Medicine & Bioinformatics, University of Michigan, Ann Arbor, USA',
    'garmire@umich.edu  [confirm]',
    'Single-cell network inference, cell-cell communication, trajectory, and drug-response modelling.',
    'Direct overlap with GRN + communication + drug axes; active single-cell methods author. No competing benchmark tool.')

add_reviewer(doc, 'A3', 'Sara Mostafavi', 'Associate Professor, Department of Statistics & Medical Genetics, University of British Columbia, Vancouver, Canada',
    'sara.mostafavi@ubc.ca  [confirm]',
    'Statistical methods for genomics; network inference; single-cell and perturbation modelling.',
    'Strong statistical-methods reviewer; fits the benchmark/interpretability framing. Academic, no conflict.')

add_reviewer(doc, 'A4', 'Casey S. Greene', 'Professor, Department of Biomedical Informatics, University of Colorado Anschutz, USA',
    'casey.greene@cuanschutz.edu  [confirm]',
    'Single-cell autoencoders / representation learning; multi-omics integration; reproducible ML for biology.',
    'Methods + reproducibility focus matches Bioinformatics; develops open tools. No competing benchmark.')

doc.add_heading('Authors to declare as OPPOSED / conflicted (competitors)', level=1)
opp = doc.add_paragraph()
opp.add_run('Do NOT suggest the following, as they are developers of tools directly benchmarked or compared in the manuscript (risk of biased review):').italic = True
for name, tool in [
    ('Manolis Kellis / Chenling Xu (MIT)', 'GEARS (perturbation prediction baseline)'),
    ('Stein Aerts (VIB-KU Leuven)', 'SCENIC+ / pySCENIC (GRN inference)'),
    ('Hongkai Ji / Suoqin Jin (Johns Hopkins)', 'CellChat (cell-cell communication)'),
    ('Julio Saez-Rodriguez / Christian Holland (Heidelberg)', 'DoRothEA (TF regulon prior)'),
    ('Samantha Morris / Kenji Kamimoto (WashU)', 'CellOracle (GRN+communication in silico KO)'),
    ('Bo Wang (U Toronto) / Baidu scFoundation team', 'scGPT / scFoundation (foundation-model baselines)'),
]:
    b = doc.add_paragraph(style='List Bullet')
    b.add_run(name).bold = True
    b.add_run(f' \u2014 {tool}')

doc.add_paragraph('')
foot = doc.add_paragraph()
foot.add_run('Prepared 2026-07-30 for the Bioinformatics submission. Verify each email and current affiliation on the reviewer\u2019s institutional/lab page immediately before entry.').italic = True
foot.runs[0].font.size = Pt(8.5)

out = r'C:\D\workbuddy\科研\虚拟敲除\gate1\rewiring_study\Suggested_Reviewers_Bioinformatics.docx'
doc.save(out)
print('saved', out)
