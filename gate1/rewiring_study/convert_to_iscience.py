#!/usr/bin/env python3
"""Convert v9 CRM markdown to iScience format.
Changes: restore Fig 7,8 + Table 2 to main text; adjust Resource Availability."""
import io

PATH_IN  = "manuscript_v9_crm.md"
PATH_OUT = "manuscript_v10_iscience.md"

with io.open(PATH_IN, encoding="utf-8") as f:
    text = f.read()

print(f"v9 CRM in: {len(text)} chars, {len(text.split())} ws words")

# ---- 1. Restore figure refs in main text ----
# Change "Supplementary Figure S4" back to "Fig. 7"
text = text.replace("Supplementary Figure S4", "Fig. 7")
# Change "Supplementary Figure S3" back to "Fig. 8"  
text = text.replace("Supplementary Figure S3", "Fig. 8")
# Change Table S11 references back to Table 2
text = text.replace("Supplementary Table S11", "Table 2")

# ---- 2. Restore Fig 7 and Fig 8 in figure legends ----
# Insert Fig 7 and Fig 8 after Fig 6 legend
fig6_end = "GATA1 in-context failure bounds regulon interpretability.\n\n"
fig7_insert = """![Figure 7](figures/figure7_evidence_ladder.png)
**Figure 7. Five-level evidence ladder (L1\u2013L5) visual summary.** Schematic showing the escalation from technical reproducibility (L1) through biological coherence (L2), cross-species convergence (L3), translational convergence (L4), to program-level directional causal support (L5). See Table 1 for numerical details.

"""
fig8_insert = """![Figure 8](figures/cellchat_rewiring_heatmap.png)
**Figure 8. Cell\u2013cell communication (ligand\u2013receptor) rewiring across stroke transitions.** Heatmap of log\u2082(MCAO/sham) communication score for 22 ligand\u2013receptor pairs remodelled at both 2 d and 14 d; red = strengthening, blue = weakening. The 24 h point is powered by a second cohort (GSE197731), whose 24 h/48 h LR\u2013pair sets and cross-cohort pathway/cell-type convergence are shown in Supplementary Fig. S1. Related to 3.9.

"""

assert fig6_end in text, "Cannot find Fig 6 end marker!"
text = text.replace(fig6_end, fig6_end + fig7_insert + fig8_insert)

# ---- 3. Restore Table 2 in the Tables (in-text) section ----
# Current has only Table 1 mentioned. Add Table 2 back.
old_tables_note = "**Table 1.** Five-level evidence ladder"
new_tables_note = """**Table 1.** Five-level evidence ladder (L1\u2013L5): design, evidence type, and key result.
**Table 2.** Summary of significant rewiring edges per transition.
Table 1 and 2 are presented in the main text."""

# We need to find the exact Table 1 line and replace the surrounding text
# Find the section between figure legends heading and STAR Methods
# The Tables (in-text) note is at the end of figure legends
# In v9, it's: "**Table 1.** Five-level evidence ladder...\nTable 1 is in the main text...\n\n"
# We need to replace this to include Table 2

# Search for the Table 1 line in the figure legends area
t1_marker = "**Table 1.** Five-level evidence ladder (L1\u2013L5): design, evidence type, and key result.\n"
if t1_marker not in text:
    # Try with different newline
    t1_marker = "**Table 1.** Five-level evidence ladder (L1\u2013L5): design, evidence type, and key result."
    assert t1_marker in text, "Cannot find Table 1 in figure legends area!"

# Find what follows Table 1
idx = text.index(t1_marker)
# After Table 1, there should be "Table 1 is in the main text..." or similar
# Skip to the end of that line
end_of_t1 = text.index("\n", idx + len(t1_marker))
end_of_next = text.index("\n", end_of_t1 + 1)

# Build replacement
old_block = text[idx:end_of_next+1]
new_block = """**Table 1.** Five-level evidence ladder (L1\u2013L5): design, evidence type, and key result.
**Table 2.** Summary of significant rewiring edges per transition.
Table 1 and 2 are presented in the main text. Supplementary Tables S1\u2013S10 are provided in the Supplementary Materials.

"""
text = text.replace(old_block, new_block)

# ---- 4. Remove supplementary section (S3, S4, S11) since they're back in main ----
# Find and remove the supp section that lists S3, S4, S11
# But keep the original S1, S2 etc. info... actually the supp section in v9 CRM is entirely the new items
# Let's remove the standalone ## Supplementary Information block
supp_start = "\n## Supplementary Information\n"
if supp_start in text:
    supp_end = text.index(supp_start)
    # Find next ## after supp or end of file
    rest = text[supp_end + len(supp_start):]
    # The supplementary section ends at the next ## or EOF
    next_section = rest.find("\n## ")
    if next_section > 0:
        text = text[:supp_end] + rest[next_section:]
    else:
        text = text[:supp_end]

# Also handle "## Supplementary Figure and Table Legends"
supp_start2 = "\n## Supplementary Figure and Table Legends\n"
if supp_start2 in text:
    supp_end2 = text.index(supp_start2)
    rest2 = text[supp_end2 + len(supp_start2):]
    next_section2 = rest2.find("\n## ")
    if next_section2 > 0:
        text = text[:supp_end2] + rest2[next_section2:]
    else:
        text = text[:supp_end2]

# ---- 5. Update STAR Methods title/header note ----
# iScience format: STAR Methods is same. Keep as-is.

# ---- 6. Remove standalone Resource Availability from main text ----
# iScience puts Resource Availability in STAR Methods. 
# We can keep a brief "Resource Availability" note or remove it.
# Actually, iScience does include "Resource Availability" as a required component.
# Let's keep it but make it brief.

# ---- Verify key content ----
print(f"  Fig 7 in text: {'Fig. 7' in text}")
print(f"  Fig 8 in text: {'Fig. 8' in text}")
print(f"  Table 2 in text: {'Table 2' in text}")
print(f"  STAR Methods: {'STAR Methods' in text}")
print(f"  Resource Availability: {'Resource Availability' in text}")

with io.open(PATH_OUT, "w", encoding="utf-8") as f:
    f.write(text)

import re
wc_ws = len(text.split())
wc_rx = len(re.findall(r"[A-Za-z0-9_\u00d7\-\+/]+", text))
print(f"\n{iScience} v10 written:")
print(f"  {len(text)} chars, {wc_ws} ws words, {wc_rx} rx tokens")
print(f"  figures: {len(re.findall(r'!\[Figure \d\]', text))}")
