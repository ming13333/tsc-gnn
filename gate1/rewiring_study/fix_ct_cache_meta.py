# -*- coding: utf-8 -*-
"""修复 build_cache_ct 元数据 bug（state / cell_type 用错矩阵）。

根因：build_cache_ct.py 把「逐 study normalize_total+log1p」的结果只写进 memmap，
**从未回写 adata.X**；而 build_cache.py 是 `adata.X = sp.csr_matrix(out)` 之后才
调用 annotate_celltypes / add_state_scores。于是 build_cache_ct 的
cell_type / ct_scores / ct_margin / dam / infl / state 全部基于
load_integrated_timeseries 里的**全局**归一化矩阵算出来，与 X 不同协议。

后果（已实测）：
  - X 逐元素一致（因为 X 直接来自 memmap）✓
  - state 全 101792 个值都不同 ✗ → a_aff 漂移 → 边集漂移 → q_pooled 漂移
    → 「8/28/19/36 条显著边」无法复现（复现得 19/41/24/62）
  - cell_type 也是错的 → A1 分层 ΔW 不可信

修复：直接从 memmap 列均值重算这 6 个字段（与 build_cache.py 语义等价，
因为 build_cache.py 也是对这些基因列取均值），其余字段原样保留。

验收：修好后 state 应与原始 rewiring_doro_cache.npz 的 state 逐元素一致。
"""
import os
import sys
import shutil
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from gate1 import preprocessing as P

META_PATH = os.path.join(HERE, "rewiring_doro_cache_ct_meta.npz")
X_PATH = os.path.join(HERE, "rewiring_doro_cache_ct_X.npy")
ORIG = os.path.join(HERE, "rewiring_doro_cache.npz")


def main():
    # ── 备份 ──
    bak = META_PATH + ".bak_badstate"
    if not os.path.exists(bak):
        shutil.copy2(META_PATH, bak)
        print(f"[bak] {bak}")
    else:
        print(f"[bak] 已存在，跳过: {bak}")

    z = np.load(META_PATH, allow_pickle=True)
    meta = {k: z[k] for k in z.files}
    genes = [str(g) for g in meta["genes"]]
    n = len(meta["time_label"])
    print(f"[in] n={n} genes={len(genes)}")

    X = np.load(X_PATH, mmap_mode="r")
    assert X.shape == (n, len(genes)), (X.shape, n, len(genes))

    gidx = {}
    for i, g in enumerate(genes):
        gidx.setdefault(g, i)          # 首个匹配（var_names 已 make_unique）

    def colmean(gene_list):
        """返回 (n,) 列均值；若无有效基因则返回 None。"""
        idx = [gidx[g] for g in gene_list if g in gidx]
        if not idx:
            return None, 0
        # 分块取列求均值，控制内存
        acc = np.zeros(n, dtype=np.float64)
        for j in idx:
            acc += np.asarray(X[:, j], dtype=np.float64)
        return (acc / len(idx)).astype(np.float64), len(idx)

    # ── 1) 细胞类型 marker 打分（复刻 annotate_celltypes 语义）──
    ct_names, ct_cols = [], []
    for ct, mk in P.CELLTYPE_MARKERS.items():
        m, k = colmean(mk)
        if m is not None:
            ct_names.append(ct)
            ct_cols.append(m)
            print(f"  [ct] {ct:16s} markers={k}")
    ct_scores = np.column_stack(ct_cols).astype(np.float32)   # (n, K)
    amax = ct_scores.argmax(1)
    cell_type = np.array([ct_names[i] for i in amax])
    if ct_scores.shape[1] >= 2:
        part = np.partition(ct_scores, -2, axis=1)
        ct_margin = (part[:, -1] - part[:, -2]).astype(np.float32)
    else:
        ct_margin = np.full(n, np.nan, dtype=np.float32)

    # ── 2) DAM / INFLAM 状态 score（复刻 add_state_scores 语义）──
    dam, kd = colmean(P.DAM_GENES)
    infl, ki = colmean(P.INFLAM_GENES)
    if dam is None:
        dam = np.zeros(n)
    if infl is None:
        infl = np.zeros(n)
    print(f"  [state] DAM genes={kd} / INFLAM genes={ki}")
    dz = (dam - dam.mean()) / (dam.std() + 1e-8)
    iz = (infl - infl.mean()) / (infl.std() + 1e-8)
    state = 0.5 * dz + 0.5 * iz

    # ── 3) 验收：与原始缓存 state 对比 ──
    print("\n[check] 与原始 rewiring_doro_cache.npz 的 state 对比")
    with np.load(ORIG, allow_pickle=True) as zo:
        so = np.asarray(zo["state"], dtype=float)
        damo = np.asarray(zo["dam"], dtype=float)
        inflo = np.asarray(zo["infl"], dtype=float)
    print(f"  orig state range [{so.min():.3f}, {so.max():.3f}] mean={so.mean():.3e}")
    print(f"  new  state range [{state.min():.3f}, {state.max():.3f}] mean={state.mean():.3e}")
    d_state = np.abs(so - state).max()
    d_dam = np.abs(damo - dam).max()
    d_infl = np.abs(inflo - infl).max()
    print(f"  max|Δstate| = {d_state:.3e}   max|Δdam| = {d_dam:.3e}   max|Δinfl| = {d_infl:.3e}")
    ok = (d_state < 1e-6) and (d_dam < 1e-6) and (d_infl < 1e-6)
    print("  ==> " + ("PASS：state/dam/infl 与原始缓存一致" if ok
                      else "FAIL：仍不一致，需进一步排查"))

    # ── 4) 落盘（只在 PASS 时覆盖）──
    if not ok:
        print("\n[abort] 验收未通过，不覆盖 meta。")
        return

    out = dict(meta)
    out["cell_type"] = cell_type
    out["ct_scores"] = ct_scores
    out["ct_names"] = np.array(ct_names)
    out["ct_margin"] = ct_margin
    out["dam"] = dam
    out["infl"] = infl
    out["state"] = state
    np.savez(META_PATH, **out)
    print(f"\n[done] 已写回 {META_PATH}")
    print(f"  cell_type 分布: {dict(pd.Series(cell_type).value_counts())}")


if __name__ == "__main__":
    main()
