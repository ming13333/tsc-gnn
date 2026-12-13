11 December 2026

To the Editor
*BMC Bioinformatics*

**Re: Submission of a Research article — "Decomposing TF–Target Coupling Change in Single-Cell Data: A Fixed-Prior Framework with Evidence Grading, Applied to Ischemic Stroke"**

Dear Editor,

We submit the above manuscript for consideration as a Research article in *BMC Bioinformatics*.

**What the paper is about.** Single-cell atlases now resolve when and where cells change after injury, but the regulatory interpretation of those changes is almost always reported as a single quantity — a network score, a regulon activity, a perturbed latent state — without saying which parts of that network the data can actually support. Our manuscript addresses that reporting problem rather than adding another predictor. We describe a framework that decomposes transcription-factor–target coupling change onto a fixed, literature-curated directed prior, and then states, at each of six evidence levels, what the resulting numbers establish and what they do not. The coupling statistic is a differential Pearson correlation restricted to prior edges. It is a descriptive decomposition of co-expression change, not an inferred causal rewiring, and we say so in the title of the relevant section, in the abstract, and in the evidence table.

**What the paper reports, including what failed.** Applied to mouse ischaemic stroke across three cohorts, the framework recovers an inflammatory–vascular–hypoxic program whose master-regulator rankings reproduce across cohorts (ρ = 0.48–0.55) and in an independent dataset (ρ = 0.48). Two results bound the method, and we report both with the same prominence as the positive ones. First, a fixed graph with a linear readout confers no stable predictive advantage over a matched linear baseline: 4 of 90 configurations reach significance, all from one seed's combinatorial split, none favouring the baseline. Second, individual edges do not reproduce across replicate libraries (Jaccard = 0.000; ΔW ρ = +0.007), and at the resolution of four sequencing libraries per arm the smallest attainable permutation p is 2/70 = 0.029, so per-edge FDR cannot be reached for an edge set of this size. What survives replicate-level testing is a property of the edge set: a 9.1-fold excess over the joint permutation null overall, 6.8-fold within microglia and 2.5-fold across endothelium as a whole. The pre-specified subtype control fails (EC1 alone, 1.8-fold, exact p = 0.057), and we report it as a failure rather than moving to a stratum that worked; the excess cannot therefore be attributed to a single endothelial subtype. We take some care to keep these two kinds of statement apart throughout.

We believe this is the contribution a reader of *BMC Bioinformatics* can use. Groups routinely print edge lists from single-cell data and interpret them as rewiring. The framework and its evidence ladder give that practice a vocabulary: here is the level at which a claim is being made, here is what that level requires, and here is what the design cannot deliver. The decision rules, the permutation null and the thresholds were fixed before any value was inspected and are deposited with the code, so the negative results are reproducible rather than rhetorical.

**Why this journal.** The manuscript describes a computational model and a set of tools for the analysis of biological data, which is the scope stated in the journal's aims, and it does not depend for its value on a claim of superior accuracy. We were also guided by the journal's explicit policy that editorial decisions are not based on the perceived interest or impact of a study. Our central result is a boundary, and a journal that evaluates scientific validity rather than expected impact is the right place for it. The work is entirely computational and uses only publicly deposited data; all code is archived on Zenodo (concept DOI 10.5281/zenodo.21289783, resolving to the latest version, which contains the replicate-level scripts and a one-page reproduction guide) and GitHub, and every dataset is identified by accession number in the Declarations.

**Journal policy matters.**
- *Use of AI tools.* Generative AI tools were used in a supportive capacity only: language editing of author-written text, assistance in writing and debugging analysis code, verification of bibliographic metadata, and discussion of alternative statistical formulations. They were not used to generate research hypotheses, conclusions, figures or reference entries, they determined no analytical decision, and they are not listed as authors. The full account is given in the Methods (subsection "Use of generative AI tools"); a detailed item-by-item account is available from the corresponding author on request.
- *Data availability.* All datasets are public and listed with accessions; the code and the frozen decision rules are deposited.
- *Competing interests.* The authors declare none.
- *Prior publication.* The manuscript is not published and is not under consideration elsewhere.
- *Authorship.* All authors have read and approved the submitted version and agree to its submission to *BMC Bioinformatics*.

This manuscript has not been submitted to a special issue or collection.

Thank you for considering our work.

Yours sincerely,

Ming Luo
Department of Neurosurgery
Lishui Central Hospital, the Fifth Affiliated Hospital of Wenzhou Medical University
Lishui 323000, Zhejiang, China
Email: lm962272@gmail.com
ORCID: 0009-0005-4834-179X

On behalf of all authors: Wenwu Huang (hwenwu321@gmail.com, ORCID 0009-0008-8080-8777) and Ming Luo (lm962272@gmail.com, ORCID 0009-0005-4834-179X)
