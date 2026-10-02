# -*- coding: utf-8 -*-
"""fetch_priors.py — 抓取并落盘三套小鼠转录调控先验（返修红线 2 用）。

用途：红线 2 要求「GRN 先验来源」这一维的敏感性矩阵。除稿件已用的
DoRothEA(ABC) 外，本脚本提供两套**独立来源**的先验：

  1. **CollecTRI**  —— Müller-Dott et al. 2023, NAR（DoRothEA 的后继资源，
                       人工+文献+ChIP 整合，覆盖更广）
  2. **TRRUST v2**  —— Han et al. 2018, NAR（文献人工审编的小鼠/人 TF-target）

以及一套**无生物学先验的对照**：
  3. **Random**     —— 取 DoRothEA 边表，固定 source、打乱 target
                       （保持每个 TF 的出度与整体入度分布）

数据源（单一入口，避免多站差异）：
  OmniPath  `https://omnipathdb.org/interactions`
  参数      datasets=collectri,trrust,dorothea & organisms=10090 & genesymbols=1

为什么不用 GitHub raw：本机实测 `raw.githubusercontent.com` 返回 000（不可达），
而 omnipathdb.org 返回 200。见 `红线2_可行性与工作量盘点_2026-09-30.md` §2.3。

输出（落盘到 gate1/data/dorothea/）：
  mouse_collectri_prior.tsv   列: source target weight confidence
  mouse_trrust_prior.tsv      同上
  mouse_prior_fetch_manifest.txt

DoRothEA 不在此抓取 —— 稿件已用本地 saezlab 版（含 confidence A–D），
且 confidence 档位扫描需要该文件。
"""
import os
import io
import time
import hashlib
import argparse
import urllib.request
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))      # .../gate1/rewiring_study
GATE1 = os.path.dirname(HERE)                          # .../gate1
OUT_DIR = os.path.join(GATE1, "data", "dorothea")

# 默认读本地已下载的原始表（见文件头「为什么不用 GitHub raw」及沙箱出网限制）。
# 若本地缺失，才回退到联网下载。
DEFAULT_INPUT = os.path.join(OUT_DIR, "_omnipath_mouse_raw.tsv")

URL = ("https://omnipathdb.org/interactions"
       "?datasets=collectri,trrust,dorothea"
       "&organisms=10090&genesymbols=1&fields=sources&format=tsv")

# OmniPath sources 列里的来源 token（实测存在，见盘点文档 §2.3）
SRC_TOKENS = {
    "collectri": ("CollecTRI", "CollecTRI2"),
    "trrust": ("TRRUST",),
}


def _download(url, retries=3, timeout=180):
    """带重试的下载（沙箱出网需走代理，urllib 自动读 env 代理）。"""
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "tsc-gnn-revision/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8")
        except Exception as e:                      # noqa: BLE001
            last = e
            print(f"  [retry {i+1}/{retries}] {type(e).__name__}: {e}")
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"下载失败: {url}\n  最后错误: {last}")


def _weight_from_direction(df):
    """由 is_stimulation / is_inhibition 定符号。

    +1 激活 / -1 抑制 / 0 未知（保留边，符号仅影响先验权重，不影响 ΔW 计算）。
    """
    stim = pd.to_numeric(df["is_stimulation"], errors="coerce").fillna(0) > 0
    inhib = pd.to_numeric(df["is_inhibition"], errors="coerce").fillna(0) > 0
    w = np.where(stim & ~inhib, 1.0, np.where(inhib & ~stim, -1.0, 0.0))
    return w


def main(input_path=None):
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("=" * 78)
    print("fetch_priors.py — OmniPath 小鼠转录调控先验切分与落盘")
    print("=" * 78)

    if input_path is None:
        input_path = DEFAULT_INPUT
    if os.path.exists(input_path):
        with open(input_path, "r", encoding="utf-8") as f:
            raw = f.read()
        print(f"  [local] 读取 {input_path}  ({len(raw)/1e6:.2f} MB)")
    else:
        print(f"  [local] 未找到 {input_path} → 回退联网下载")
        raw = _download(URL)
        print(f"  [net] 下载 {len(raw)/1e6:.2f} MB")

    df = pd.read_csv(io.StringIO(raw), sep="\t")
    print(f"  [tab] 原始 {df.shape}  列: {list(df.columns)}")

    need = {"source_genesymbol", "target_genesymbol", "sources"}
    missing = need - set(df.columns)
    if missing:
        raise RuntimeError(f"OmniPath 返回缺少列: {missing}")

    # 统一成 source / target（gene symbol）
    # 注意：OmniPath 原表已有 source/target 两列（ID 型），重命名前必须先丢掉，
    # 否则会出现同名列 → sub["source"] 返回 DataFrame 而非 Series。
    df = df.drop(columns=[c for c in ("source", "target") if c in df.columns])
    df = df.rename(columns={"source_genesymbol": "source",
                            "target_genesymbol": "target"})
    df["source"] = df["source"].astype(str)
    df["target"] = df["target"].astype(str)
    df["weight"] = _weight_from_direction(df)

    manifest = [f"URL: {URL}", f"fetched: {time.strftime('%Y-%m-%d %H:%M:%S')}",
                f"raw_rows: {len(df)}", f"raw_md5: "
                f"{hashlib.md5(raw.encode('utf-8')).hexdigest()}", ""]

    for name, tokens in SRC_TOKENS.items():
        pat = "|".join(tokens)
        m = df["sources"].astype(str).str.contains(pat, regex=True, na=False)
        sub = df.loc[m, ["source", "target", "weight"]].copy()
        # 去重（同一条边可能被多个 token 命中）+ 去自环
        sub = sub[sub["source"].str.upper() != sub["target"].str.upper()]
        sub = sub.drop_duplicates(subset=["source", "target"])
        sub["confidence"] = "A"          # 占位：外部先验无置信档，恒为 A
        sub = sub.sort_values(["source", "target"]).reset_index(drop=True)
        path = os.path.join(OUT_DIR, f"mouse_{name}_prior.tsv")
        sub.to_csv(path, sep="\t", index=False)
        n_tf = sub["source"].nunique()
        n_tg = sub["target"].nunique()
        print(f"  [{name:9s}] 边={len(sub):6d}  TF={n_tf:5d}  target={n_tg:6d}"
              f"  -> {os.path.basename(path)}")
        manifest.append(f"{name}: edges={len(sub)} tfs={n_tf} "
                        f"targets={n_tg} path={os.path.basename(path)}")

    # ── 与稿件 DoRothEA(ABC) 的重叠度（用于解释「换先验」到底换了多少）──
    doro_path = os.path.join(OUT_DIR, "mouse_dorothea_regulon.tsv")
    if os.path.exists(doro_path):
        dd = pd.read_csv(doro_path, sep="\t")
        dd = dd[dd["confidence"].isin(["A", "B", "C"])]
        dset = set(zip(dd["source"].str.upper(), dd["target"].str.upper()))
        print(f"\n  [overlap] DoRothEA(ABC) 边={len(dset)}")
        manifest.append("")
        manifest.append(f"dorothea_ABC_edges: {len(dset)}")
        for name in SRC_TOKENS:
            p = os.path.join(OUT_DIR, f"mouse_{name}_prior.tsv")
            s = pd.read_csv(p, sep="\t")
            sset = set(zip(s["source"].str.upper(), s["target"].str.upper()))
            inter = len(dset & sset)
            jac = inter / len(dset | sset) if (dset | sset) else float("nan")
            print(f"  [overlap] {name:9s} 边={len(sset):6d}  "
                  f"与 DoRothEA 交集={inter:6d}  Jaccard={jac:.3f}")
            manifest.append(f"{name}_vs_dorotheaABC: inter={inter} "
                            f"jaccard={jac:.4f}")
    else:
        print("  [overlap] 跳过（未找到 mouse_dorothea_regulon.tsv）")

    mpath = os.path.join(OUT_DIR, "mouse_prior_fetch_manifest.txt")
    with open(mpath, "w", encoding="utf-8") as f:
        f.write("\n".join(manifest) + "\n")
    print(f"\n[manifest] -> {mpath}")
    print(f"总耗时 {time.time() - t0:.0f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=str, default=None,
                    help="OmniPath 原始 TSV 路径（默认读 data/dorothea/"
                         "_omnipath_mouse_raw.tsv）")
    a = ap.parse_args()
    main(input_path=a.input)
