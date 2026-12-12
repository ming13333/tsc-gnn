"""第二遍：按已定位 DOI 直取 Crossref 权威元数据，逐字段核对 年/卷/起始页。

年用 published-print（纸版期次年）优先，缺失时退回 issued（在线年），
避免把 online-first 年误判成本稿年份错误。
"""
import json, re, os, csv, time, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "crossref_check")
UA = "tscgnn-refcheck/1.0 (mailto:hwenwu321@gmail.com)"
rows = list(csv.DictReader(open(os.path.join(OUT, "crossref_results.csv"), encoding="utf-8-sig")))

src = open(os.path.join(BASE, "manuscript_r2_v1.md"), encoding="utf-8").read()
refs = {}
for line in src.split("**Figure Legends**")[0].split("\n"):
    m = re.match(r"^\s*(\d{1,2})\.\s+(.+)$", line)
    if m:
        refs[int(m.group(1))] = m.group(2).strip()


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def meta_of(doi):
    m = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))["message"]
    yr = ""
    for k in ("published-print", "journal-issue", "published", "issued"):
        if k in m and m[k].get("date-parts"):
            yr = m[k]["date-parts"][0][0]
            break
    # journal-issue 只有月时可能没有年
    if isinstance(yr, int):
        yr = str(yr)
    else:
        try:
            yr = str(m["issued"]["date-parts"][0][0])
        except Exception:
            yr = ""
    return dict(year=yr, volume=m.get("volume", ""), page=m.get("page", ""),
                journal=((m.get("container-title") or [""])[0]),
                title=((m.get("title") or [""])[0]))


import urllib.parse  # noqa: E402
out = []
for r in rows:
    no = int(r["no"])
    s = refs[no]
    md_year = re.search(r",\s*(\d{4})\.", s)
    md_year = md_year.group(1) if md_year else ""
    after = s[s.rfind(md_year):] if md_year else ""
    mv = re.search(r"^\d{4}\.\s*(?:[A-Za-z]*\s*)?([0-9A-Za-z]+)", after)
    md_vol = mv.group(1) if mv else ""
    mp = re.search(r"p\.\s*([\w\-–]+)", s)
    md_page = mp.group(1) if mp else ""
    if not md_vol:
        mv2 = re.search(r"\.\s*([\d]+)\s*(?:\([^)]*\))?\s*:", s)
        md_vol = mv2.group(1) if mv2 else ""
    try:
        c = meta_of(r["doi"])
        err = ""
    except Exception as e:
        c = dict(year="", volume="", page="", journal="", title="")
        err = str(e)
    diffs = []
    if c["year"] and md_year and c["year"] != md_year:
        diffs.append(f"年 {md_year}->{c['year']}")
    if c["volume"] and md_vol and c["volume"].strip() != md_vol.strip():
        diffs.append(f"卷 {md_vol}->{c['volume']}")
    if c["page"] and md_page and md_page not in md_vol:
        a = re.sub(r"\D", "", md_page)
        b = re.sub(r"\D", "", c["page"].split("-")[0])
        if a and b and a[:3] != b[:3]:
            diffs.append(f"起始页 {md_page}->{c['page'].split('-')[0]}")
    out.append(dict(no=no, doi=r["doi"], md_year=md_year, cr_year=c["year"],
                    md_vol=md_vol, cr_vol=c["volume"], md_page=md_page, cr_page=c["page"],
                    diff="; ".join(diffs), err=err))
    print(f"  {no:>2} {('DIFF: '+'; '.join(diffs)) if diffs else 'agree':<28} {r['doi']}", flush=True)
    time.sleep(0.1)

with open(os.path.join(OUT, "crossref_metadata_check.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
bad = [o for o in out if o["diff"]]
print(f"\n总 {len(out)} 条；字段不一致 {len(bad)} 条")
for o in bad:
    print("  #%s %s" % (o["no"], o["diff"]))
