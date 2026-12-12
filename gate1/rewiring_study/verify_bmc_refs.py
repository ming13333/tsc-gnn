"""BMC 版参考文献终检：按编号取 DOI → Crossref，比对题名前 6 词、年、卷、起始页。
只报告，不改文件。"""
import json
import re
import time
import urllib.request

BASE = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study"
t = open(BASE + "/manuscript_bmc_v1.md", encoding="utf-8").read()
refs = t.split("## References")[1].split("## Figure legends")[0]
lines = {int(m.group(1)): m.group(0) for m in re.finditer(r"^(\d+)\. .*$", refs, re.M)}

doi = {}
for l in open(BASE + "/crossref_check/doi_table.md", encoding="utf-8"):
    m = re.match(r"\|\s*(\d+)\s*\|\s*`([^`]+)`", l)
    if m:
        doi[int(m.group(1))] = m.group(2).strip()


def fetch(d):
    url = f"https://api.crossref.org/works/{d}?mailto=hwenwu321@gmail.com"
    req = urllib.request.Request(url, headers={
        "User-Agent": "ref-verify/1.0 (mailto:hwenwu321@gmail.com)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)["message"]


def norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()


problems = []
for n in sorted(lines):
    line = lines[n]
    try:
        m = fetch(doi[n])
    except Exception as e:
        problems.append(f"[{n}] FETCH FAIL: {e}")
        continue
    ct = re.sub(r"<[^>]+>", "", (m.get("title") or [""])[0])
    ct_w = norm(ct)[:6]
    # 新条目里题名 = 第 2 个句点后到期刊前；直接用整行做包容度检查
    ln_w = norm(line)
    missing = [w for w in ct_w if w not in ln_w]
    yr = (m.get("published-print") or m.get("published-online") or
          m.get("issued") or {}).get("date-parts", [[None]])[0][0]
    vol = m.get("volume", "")
    page = (m.get("page") or "").split("-")[0]
    flags = []
    if missing:
        flags.append("title-mismatch:" + ",".join(missing))
    if str(yr) not in line:
        flags.append(f"year:{yr}")
    if vol and f";{vol}" not in line:
        flags.append(f"vol:{vol}")
    if page and page not in line:
        flags.append(f"page:{page}")
    if flags:
        problems.append(f"[{n}] " + "; ".join(flags))
    time.sleep(0.25)

print(f"checked {len(lines)} entries")
print(f"problems {len(problems)}")
for p in problems:
    print(" ", p)
