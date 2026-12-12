"""
用 Crossref 元数据把 51 条参考文献重排为 BMC (Vancouver) 样式。
期刊缩写沿用原稿（已核验），作者/题名/年卷页来自 Crossref；
与原稿逐条比对 年/卷/页，任何冲突都打印出来而不静默覆盖。
用法：python refs_vancouver.py 3     # 只处理前 3 条（dry-run）
      python refs_vancouver.py       # 全部处理并写文件
"""
import json
import re
import sys
import time
import urllib.request

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
SRC = BASE + "/manuscript_bmc_v1.md"
DOITAB = BASE + "/crossref_check/doi_table.md"
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 0

txt = open(SRC, encoding="utf-8").read()
head, rest = txt.split("\n## References\n", 1)
refs_block, tail = rest.split("\n## Figure legends", 1)
ref_lines = [l for l in refs_block.split("\n") if re.match(r"^\d+\. ", l)]
assert len(ref_lines) == 51, len(ref_lines)

# DOI 表
doi = {}
for l in open(DOITAB, encoding="utf-8"):
    m = re.match(r"\|\s*(\d+)\s*\|\s*`([^`]+)`", l)
    if m:
        doi[int(m.group(1))] = m.group(2).strip()
assert len(doi) >= 51, len(doi)


def fetch(d):
    url = f"https://api.crossref.org/works/{d}?mailto=hwenwu321@gmail.com"
    req = urllib.request.Request(url, headers={
        "User-Agent": "ref-format/1.0 (mailto:hwenwu321@gmail.com)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)["message"]


def initials(given):
    return "".join(w[0] for w in re.split(r"[\s\-\.]+", given) if w)


def fmt_authors(auths):
    names = []
    for a in auths:
        fam = (a.get("family") or "").strip()
        giv = (a.get("given") or "").strip()
        if not fam:
            if a.get("name"):
                names.append(a["name"])
            continue
        names.append(f"{fam} {initials(giv)}".strip())
    if len(names) > 6:
        return ", ".join(names[:6]) + ", et al."
    return ", ".join(names)


def abbr_page(p):
    m = re.match(r"^(\d+)-(\d+)$", p or "")
    if not m:
        return p
    a, b = m.group(1), m.group(2)
    if len(a) != len(b):
        return p
    i = 0
    while i < len(a) - 1 and a[i] == b[i]:
        i += 1
    return a + "-" + b[i:]


def journal_from(orig):
    """从原条目 'Journal, YEAR.' 提取期刊名（保留原缩写）"""
    m = re.search(r"\.\s+([A-Z][^,]*?),\s+(19|20)\d{2}\.", orig)
    return m.group(1).strip() if m else None


out_lines = []
report = []
for line in ref_lines if not LIMIT else ref_lines[:LIMIT]:
    n = int(re.match(r"^(\d+)\.", line).group(1))
    d = doi[n]
    try:
        msg = fetch(d)
    except Exception as e:
        report.append(f"[{n}] FETCH FAIL {d}: {e}")
        out_lines.append(line)
        continue
    auth = fmt_authors(msg.get("author", []))
    title = re.sub(r"<[^>]+>", "", (msg.get("title") or ["(no title)"])[0]).strip()
    title = title.rstrip(".")
    jr = journal_from(line) or (msg.get("container-title") or ["(no journal)"])[0]
    yr = (msg.get("published-print") or msg.get("published-online") or
          msg.get("issued") or {}).get("date-parts", [[None]])[0][0]
    vol = msg.get("volume", "")
    iss = msg.get("issue", "")
    page = abbr_page(msg.get("page", ""))

    loc = str(yr)
    if vol:
        loc += f";{vol}"
        if iss:
            loc += f"({iss})"
        if page:
            loc += f":{page}"
    a_sep = " " if auth.endswith(".") else ". "
    t_end = "" if title.endswith(("?", "!")) else "."
    new = f"{n}. {auth}{a_sep}{title}{t_end} {jr}. {loc}."

    # 与原稿比对年/卷/页
    m = re.search(r",\s*(19|20)\d{2}\.\s*(\d+)(?:\((\d+)\))?:\s*p\.\s*([0-9\-–]+)\.", line)
    if m:
        oy = re.search(r",\s*((19|20)\d{2})\.", line).group(1)
        ov, oi, op = m.group(2), m.group(3) or "", m.group(4)
        flag = []
        if str(yr) != oy:
            flag.append(f"year {oy}->{yr}")
        if ov != (vol or ov):
            flag.append(f"vol {ov}->{vol}")
        if op.split("-")[0] != (page.split("-")[0] if page else op):
            flag.append(f"startpage {op}->{page}")
        report.append(f"[{n}] {'; '.join(flag) if flag else 'ok'}")
    else:
        report.append(f"[{n}] no-parse; new={new[:80]}")
    out_lines.append(new)
    time.sleep(0.3)

print("\n".join(report))
print("\n--- sample output ---")
for l in out_lines[:3]:
    print(l)

if not LIMIT:
    new_txt = (head + "\n## References\n\n" + "\n".join(out_lines)
               + "\n## Figure legends" + tail)
    open(BASE + "/manuscript_bmc_v1.md", "w", encoding="utf-8").write(new_txt)
    print("\n[ok] 已写回 manuscript_bmc_v1.md")
