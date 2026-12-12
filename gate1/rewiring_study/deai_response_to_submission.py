# -*- coding: utf-8 -*-
"""
Re-apply the de-AI (humanizer) edits to the submission response letter.

WHY THIS EXISTS
---------------
Response_to_Reviewers_2026-10-01_submission.md is GENERATED from the working
master Response_to_Reviewers_2026-10-01.md by
restructure_response_to_submission.py.  Any edit made directly to the submission
file is therefore lost if that step is re-run.  The humanizing pass is kept here
as a separate, re-runnable step:

    python restructure_response_to_submission.py     # regenerate the submission
    python deai_response_to_submission.py            # re-apply the de-AI edits

The edit table lives in deai_edits.json.  The script is idempotent (an edit
whose result is already present is skipped) and refuses to write unless every
edit lands exactly once and no numeric token, change ID, table row or quoted
segment changes.
"""
import io, json, os, re, sys, shutil, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    HERE, "Response_to_Reviewers_2026-10-01_submission.md")
TABLE = os.path.join(HERE, "deai_edits.json")

norm = lambda s: re.sub(r"\s+", " ", s).strip()
num = lambda s: re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", s)
ids = lambda s: sorted(re.findall(r"`([A-Z]{1,4}\d+[a-z]?)`", s))
tbl = lambda s: [l for l in s.split("\n") if l.strip().startswith("|") and l.strip().endswith("|")]


def quotes(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    return [x.strip() for x in re.sub(r"\s+", " ", s).split('"')[1::2]]


def main():
    text = io.open(TARGET, encoding="utf-8").read()
    pairs = json.load(io.open(TABLE, encoding="utf-8"))
    paras = text.split("\n\n")

    index = {}
    for i, p in enumerate(paras):
        index.setdefault(norm(p), []).append(i)

    applied = skipped = 0
    drop = set()
    for e in pairs:
        old, new = e["old"], e["new"]
        on = norm(old)
        if new is not None and norm(new) in index:
            skipped += 1                       # already applied
            continue
        hit = [i for i in index.get(on, []) if i not in drop]
        if len(hit) != 1:
            print(f"ABORT: edit matched {len(hit)} paragraphs: {on[:70]!r}")
            return 1
        i = hit[0]
        if new is None:
            drop.add(i)
        else:
            paras[i] = new                     # verbatim: keeps the document's own wrapping
        applied += 1

    paras = [p for i, p in enumerate(paras) if i not in drop]
    out = "\n\n".join(paras)
    out.encode("utf-8")

    if num(text) != num(out):
        print("ABORT: numeric tokens changed"); return 1
    if ids(text) != ids(out):
        print("ABORT: change IDs changed"); return 1
    if tbl(text) != tbl(out):
        print("ABORT: table rows changed"); return 1
    if quotes(text) != quotes(out):
        print("ABORT: quoted segments changed"); return 1

    if applied == 0:
        print(f"nothing to do ({skipped} edits already present)")
        return 0
    bak = TARGET + ".pre_deai"
    if not os.path.exists(bak):
        shutil.copy2(TARGET, bak)
    with io.open(TARGET, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print(f"applied {applied} edits, skipped {skipped} -> {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
