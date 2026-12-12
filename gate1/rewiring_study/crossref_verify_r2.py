"""对 manuscript_r2_v1.md 的参考文献逐条做 Crossref 核验。

策略：
  1) 解析 md 中的 1..N 号文献行，拆出 作者/题名/刊名/年/卷(期)/页。
  2) 以 query.bibliographic = "题名 + 第一作者姓" 查 Crossref，取前 5 条候选。
  3) 用题名 token Jaccard + 第一作者姓 + 年份±1 打分，选最佳匹配。
  4) 输出：matched DOI；并逐字段比对 年/卷/起始页 是否与本稿一致。
不猜 DOI：只采信 Crossref 返回的记录。
"""
import json, re, sys, time, urllib.parse, urllib.request, csv, os

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "manuscript_r2_v1.md")
OUT = os.path.join(BASE, "crossref_check")
os.makedirs(OUT, exist_ok=True)
UA = "tscgnn-refcheck/1.0 (mailto:hwenwu321@gmail.com)"

# ---------- 1. 解析文献 ----------
txt = open(SRC, encoding="utf-8").read()
m = re.search(r"^## References\s*$", txt, re.M)
tail = txt[m.end():]
tail = tail.split("**Figure Legends**")[0]
refs = {}
for line in tail.split("\n"):
    mm = re.match(r"^\s*(\d{1,2})\.\s+(.+)$", line)
    if mm:
        refs[int(mm.group(1))] = mm.group(2).strip()
print(f"解析到 {len(refs)} 条文献", flush=True)


def parse_ref(s):
    """粗解析：作者段以第一个 '. ' 结束（作者串里含 'et al.' 需特判）。"""
    body = s
    # 作者 + 题名：'Authors, Title.' -> 取最后一个 '. ' 前的题名
    # 结构固定为 '..., Title. Journal, Year. Vol(Iss): p. Pages.'
    tails = re.search(r"^(.*?)\.\s+(.*)\.\s+([^.]*?),\s*(\d{4})\.\s*(.*)$", body)
    if not tails:
        return dict(authors="", first="", title=body, journal="", year="", vol="", pages="")
    authors, title, journal, year, rest = tails.groups()
    vol = ""
    pages = ""
    mv = re.search(r"([\dA-Za-z]+)\s*(?:\(([^)]*)\))?\s*:\s*p?\.?\s*([\w\-–]+)", rest)
    if mv:
        vol = mv.group(1)
        pages = mv.group(3)
    else:
        mv2 = re.search(r"^\s*([\dA-Za-z]+)\s*(?:\(([^)]*)\))?", rest)
        if mv2:
            vol = mv2.group(1)
    first = authors.split(",")[0].strip()
    return dict(authors=authors, first=first, title=title.strip(), journal=journal.strip(),
                year=year, vol=vol, pages=pages)


def norm(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return [w for w in s.split() if len(w) > 2]


STOP = set("the and for with from that this into their using its not are was were has have had".split())


def jac(a, b):
    A = {w for w in norm(a) if w not in STOP}
    B = {w for w in norm(b) if w not in STOP}
    if not A or not B:
        return 0.0
    return len(A & B) / len(A | B)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


rows = []
for i in sorted(refs):
    p = parse_ref(refs[i])
    q = p["title"] + (" " + p["first"] if p["first"] else "")
    q = re.sub(r"\s+", " ", q)[:280]
    url = ("https://api.crossref.org/works?rows=5&select=DOI,title,author,container-title,issued,volume,page,type"
           "&query.bibliographic=" + urllib.parse.quote(q))
    best = None
    err = ""
    try:
        d = get(url)["message"]["items"]
        for it in d:
            t = (it.get("title") or [""])[0]
            sc = jac(p["title"], t)
            # 第一作者姓匹配加分
            if p["first"] and it.get("author"):
                fam = (it["author"][0].get("family") or "").lower()
                if fam and fam in p["first"].lower():
                    sc += 0.25
            yr = ""
            try:
                yr = str(it["issued"]["date-parts"][0][0])
            except Exception:
                pass
            if yr and p["year"] and abs(int(yr) - int(p["year"])) <= 1:
                sc += 0.15
            if best is None or sc > best[0]:
                best = (sc, it, t, yr)
    except Exception as e:
        err = str(e)
    if best:
        sc, it, t, yr = best
        rows.append(dict(
            num=i, ref=p, cand_title=t, score=round(sc, 3),
            doi=it.get("DOI", ""), cr_year=yr,
            cr_journal=((it.get("container-title") or [""])[0])[:60],
            cr_vol=it.get("volume", ""), cr_page=(it.get("page") or "").split("-")[0],
            status=("OK" if sc >= 0.62 else "WEAK" if sc >= 0.45 else "NO_MATCH"),
            err=err))
    else:
        rows.append(dict(num=i, ref=p, cand_title="", score=0, doi="", cr_year="",
                         cr_journal="", cr_vol="", cr_page="",
                         status="ERROR", err=err))
    print(f"  {i:>2} {rows[-1]['status']:<8} {rows[-1]['score']:<5} {rows[-1]['doi'][:36]:<36} {p['title'][:52]}", flush=True)
    time.sleep(0.12)

# ---------- 字段比对 ----------
for r in rows:
    p = r["ref"]
    diffs = []
    if r["cr_year"] and p["year"] and r["cr_year"] != p["year"]:
        diffs.append(f"年 {p['year']}->{r['cr_year']}")
    if r["cr_vol"] and p["vol"] and r["cr_vol"].strip() != p["vol"].strip():
        diffs.append(f"卷 {p['vol']}->{r['cr_vol']}")
    if r["cr_page"] and p["pages"]:
        a = re.sub(r"\D", "", p["pages"]); b = re.sub(r"\D", "", r["cr_page"])
        if a and b and a[:3] != b[:3]:
            diffs.append(f"页 {p['pages']}->{r['cr_page']}")
    r["field_diff"] = "; ".join(diffs)

with open(os.path.join(OUT, "crossref_results.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["no", "status", "score", "doi", "title_md", "title_crossref", "journal_md",
                "journal_crossref", "year_md", "year_crossref", "vol_md", "vol_crossref",
                "page_md", "page_crossref", "field_diff", "error"])
    for r in rows:
        p = r["ref"]
        w.writerow([r["num"], r["status"], r["score"], r["doi"], p["title"], r["cand_title"],
                    p["journal"], r["cr_journal"], p["year"], r["cr_year"], p["vol"], r["cr_vol"],
                    p["pages"], r["cr_page"], r["field_diff"], r["err"]])

from collections import Counter
c = Counter(r["status"] for r in rows)
nd = sum(1 for r in rows if r["field_diff"])
print("\n=== 汇总 ===")
for k, v in c.items():
    print(f"  {k}: {v}")
print(f"  字段不一致（年/卷/页）: {nd}")
