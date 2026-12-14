# -*- coding: utf-8 -*-
"""BMC 稿参考文献重新映射 + 核验（不信任旧 doi_table 的编号）。

流程：
  1. 解析 manuscript_bmc_v1.md 的 1..N 条文献；
  2. 用整行 query.bibliographic 检索 Crossref（rows=8），拿候选；
  3. 打分 = 题名 token 覆盖率 × 0.65 + 第一作者姓 × 0.2 + 年份±1 × 0.15；
  4. 最佳候选的题名若不能覆盖率达 0.85，标记 LOW_CONF，不猜；
  5. 逐字段比对 年 / 卷 / 起始页，写 crossref_check/doi_table_bmc.md 与 report_bmc.md。
不修改稿件。
"""
import json, re, os, time, urllib.parse, urllib.request

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
SRC = os.path.join(BASE, "manuscript_bmc_v1.md")
OUT = os.path.join(BASE, "crossref_check")
os.makedirs(OUT, exist_ok=True)
UA = "tscgnn-refcheck/1.0 (mailto:hwenwu321@gmail.com)"

t = open(SRC, encoding="utf-8").read()
refs_txt = t.split("## References")[1].split("## Figure legends")[0]
refs = {}
for m in re.finditer(r"^(\d+)\. (.+)$", refs_txt, re.M):
    refs[int(m.group(1))] = m.group(2).strip()
print("解析到 %d 条文献" % len(refs), flush=True)


def norm(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[^A-Za-z0-9 ]", " ", s.lower())
    return s.split()


STOP = set("a an the of in on for to and with by from at as is are be this that these those "
           "using via into their its our we can not no than then which who whom what when where "
           "however moreover furthermore thus also such more most less least between among within "
           "during after before both each other some any all".split())


def sig(words):
    return [w for w in words if w not in STOP and len(w) > 1]


def surname(line):
    """'McKenzie AT, Katsyv I, ...' -> mckenzie"""
    head = line.split(",")[0]
    parts = head.split()
    return parts[0].lower() if parts else ""


def year_in(line):
    m = re.findall(r"\b(19|20)\d{2}\b", line)
    ys = re.findall(r"\b((?:19|20)\d{2})\b", line)
    return int(ys[0]) if ys else None


def vol_page(line):
    """'BMC Syst Biol. 2016;10(1):578-90.' -> (10, 578)"""
    m = re.search(r";\s*(\d+)\s*(?:\([^)]*\))?\s*:\s*([A-Za-z]?\d+)", line)
    if m:
        return m.group(1), re.sub(r"^[A-Za-z]", "", m.group(2))
    m = re.search(r";\s*(\d+)\s*\([^)]*\)\s*\.?$", line)   # 无页码
    if m:
        return m.group(1), ""
    return "", ""


def crossref_query(line):
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(
        {"query.bibliographic": line[:400], "rows": 8,
         "select": "DOI,title,author,issued,volume,page,container-title"})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.load(r)["message"]["items"]


rows, report, low = [], [], []
for n in sorted(refs):
    line = refs[n]
    try:
        items = crossref_query(line)
    except Exception as e:
        report.append("[%d] QUERY_FAIL %s" % (n, e))
        rows.append((n, "", "", "", "", "", "QUERY_FAIL"))
        time.sleep(1.0)
        continue

    lw = set(sig(norm(line)))
    lsur = surname(line)
    lyr = year_in(line)
    best, bestsc = None, -1.0
    for it in items:
        title = (it.get("title") or [""])[0]
        tw = set(sig(norm(title)))
        if not tw:
            continue
        cov = len(tw & lw) / len(tw)
        au = it.get("author") or []
        csu = au[0].get("family", "").lower() if au else ""
        syr = (it.get("issued") or {}).get("date-parts", [[None]])[0][0]
        sc = cov * 0.65
        if it.get("type") in ("posted-content", "preprint"):
            sc -= 0.25
        if csu and lsur and (csu == lsur or csu in lsur or lsur in csu):
            sc += 0.20
        if lyr and syr and abs(int(syr) - lyr) <= 1:
            sc += 0.15
        if sc > bestsc:
            best, bestsc, bcov = it, sc, cov

    if best is None:
        report.append("[%d] NO_CANDIDATE" % n)
        rows.append((n, "", "", "", "", "", "NO_CANDIDATE"))
        continue

    doi = best["DOI"]
    ctitle = re.sub(r"<[^>]+>", "", (best.get("title") or [""])[0])
    cyr = (best.get("issued") or {}).get("date-parts", [[None]])[0][0]
    cvol = str(best.get("volume") or "")
    cpage = re.sub(r"^[A-Za-z]", "", str(best.get("page") or "").split("-")[0])
    lvol, lpage = vol_page(line)

    flags = []
    notes = []
    if bcov < 0.85:
        flags.append("LOW_CONF(cov=%.2f)" % bcov)
    if lyr and cyr and int(cyr) != lyr:
        flags.append("year %s!=%s" % (lyr, cyr))
    if lvol and cvol and lvol != cvol:
        flags.append("vol %s!=%s" % (lvol, cvol))
    if lpage and cpage and lpage != cpage:
        flags.append("page %s!=%s" % (lpage, cpage))
    status = ("OK" if not flags else "; ".join(flags))
    if notes:
        status += (" | " if flags else "") + "; ".join(notes)
    if flags:
        low.append(n)
    rows.append((n, doi, str(cyr), cvol, cpage, status, ctitle[:90]))
    report.append("[%d] %s  %s  %s" % (n, doi, status, ctitle[:70]))
    print("[%d] %s %s" % (n, doi, status), flush=True)
    time.sleep(0.35)

with open(os.path.join(OUT, "doi_table_bmc.md"), "w", encoding="utf-8") as f:
    f.write("| # | DOI | Crossref 年/卷/页 | 状态 | 题名(截断) |\n|---|---|---|---|---|\n")
    for n, doi, yr, vol, pg, st, ti in rows:
        f.write("| %d | `%s` | %s / %s / %s | %s | %s |\n" % (n, doi, yr, vol, pg, st, ti.replace("|", "/")))

with open(os.path.join(OUT, "report_bmc.md"), "w", encoding="utf-8") as f:
    f.write("# BMC 稿 Crossref 核验报告\n\n共 %d 条，需人工复核 %d 条。\n\n" % (len(refs), len(low)))
    f.write("\n".join(report))

print("\n共 %d 条；需复核 %d 条" % (len(refs), len(low)))
print("可疑编号:", low)
print("已写出 crossref_check/doi_table_bmc.md 与 report_bmc.md")
