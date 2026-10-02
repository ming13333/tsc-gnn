"""build_cache_ct.py — 在 build_cache.py 基础上**保留细胞类型等元数据**。

背景（返修 A0，阻塞 A1/A2/A3/A7）
--------------------------------
原 `rewiring_doro_cache.npz` 只存 X/genes/dam/infl/state/time_label；
`build_cache.py:61` 调用了 `annotate_celltypes` 得到 `cell_type`，却在 L72
落盘时丢弃。审稿人（R1-3 / R3 / 编辑 E3）要求做「细胞类型分层 ΔW」与
「限制到每条边主导细胞类型」的敏感性分析，因此必须重建缓存并带上注释。

新增字段（相对旧缓存）
--------------------
cell_type    marker-argmax 注释（11 类，全部细胞）
ct_scores    (n, n_ct) 各 marker 集平均 log 表达（供 leave-marker-out 稳健性）
ct_names     (n_ct,) marker 类名
ct_margin    top1 - top2 marker 分数（注释置信度；越小越不可信）
ct_parent    GSE225948 **原生**粗注释 `parent`（13 类）；其余数据集为空串
ct_sub       GSE225948 **原生**细注释 `sub.celltype`（50 类）；其余为空串
study/sample/condition  批次与条件标签（供 A3 方差分解）

设计要点
--------
1. **协议严格对齐** `build_cache.py`：同一 `load_integrated_timeseries`、
   同一 DoRothEA(ABC) 基因子集、同一 per-study normalize_total(1e4)+log1p、
   同一 `add_state_scores` 复合 z。仅"多存元数据"，不改数值。
2. **X 单独存 memmap `.npy`**：npz 写入时会 `tobytes()` 把 2.8GB 再物化一次，
   峰值内存翻倍。改为逐 study 写入 memmap，写完 flush。
3. **原生注释校验**：GSE225948 带真实注释，可用来量化 marker-argmax 注释
   的质量（这是回应"注释脆弱"质疑的硬证据）。本脚本只负责落盘，
   一致性矩阵在 A1 里算。

输出
----
  rewiring_doro_cache_ct_X.npy       (n, G) float32   —— memmap，可只读局部
  rewiring_doro_cache_ct_meta.npz    小数组集合

用法
----
  python build_cache_ct.py                 # 全量
  python build_cache_ct.py --max-cells 0   # 不抽样（默认 0=全量）
"""
import os
import sys
import argparse
import numpy as np
import pandas as pd
import scanpy as sc
from scipy import sparse as sp

# ── 路径（项目已从 "C:/D 盘/..." 迁移到 "C:/D/workbuddy/..."；旧路径由
#    目录联接 C:\D 盘 -> C:\D\workbuddy 兼容，故两种写法都可用。新代码用真实路径。）
ROOT = os.environ.get("VKO_ROOT", r"C:\D\workbuddy\科研\虚拟敲除\gate1")
sys.path.insert(0, ROOT)
from gate1 import preprocessing as P  # noqa: E402

DATA_ROOT = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(ROOT, "rewiring_study")
DORO = os.path.join(DATA_ROOT, "dorothea", "mouse_dorothea_regulon.tsv")
X_PATH = os.path.join(OUT_DIR, "rewiring_doro_cache_ct_X.npy")
META_PATH = os.path.join(OUT_DIR, "rewiring_doro_cache_ct_meta.npz")

COHORTS = {"sex": "male", "age": "W"}   # 与旧缓存一致：young male，干净时间轴
CONF_LEVELS = list("ABC")               # 与旧缓存一致


def build(confidence_levels=CONF_LEVELS, max_cells=0, seed=0):
    os.makedirs(OUT_DIR, exist_ok=True)

    print("[1] 加载整合时间序列（GSE174574 24h + GSE225948 2d/14d）...", flush=True)
    adata = P.load_integrated_timeseries(DATA_ROOT, cohorts=COHORTS)
    print(f"    全基因 adata: {adata.shape}", flush=True)

    # 可选：每 study 抽样（仅用于快速冒烟测试；正式跑用 max_cells=0 全量）
    if max_cells and max_cells > 0:
        rng = np.random.default_rng(seed)
        st_arr = adata.obs["study"].astype(str).values
        sel = []
        for st in np.unique(st_arr):
            idx = np.where(st_arr == st)[0]
            if len(idx) > max_cells:
                idx = rng.choice(idx, size=max_cells, replace=False)
            sel.append(idx)
        sel = np.sort(np.concatenate(sel))
        adata = adata[sel].copy()
        print(f"    [smoke] 抽样后 adata: {adata.shape}", flush=True)

    # ── 子集到 DoRothEA 覆盖基因（与 build_cache.py 完全一致）──
    net = pd.read_csv(DORO, sep="\t")
    net = net[net["confidence"].isin(confidence_levels)]
    doro_genes = set(net["source"].str.upper()) | set(net["target"].str.upper())
    var_up = [str(g).upper() for g in adata.var_names]
    keep = [i for i, g in enumerate(var_up) if g in doro_genes]
    adata = adata[:, keep].copy()
    print(f"    子集到 DoRothEA({''.join(confidence_levels)}) 覆盖基因: "
          f"{adata.n_vars} 个", flush=True)

    # ── 逐研究 normalize_total + log1p（与 io_data 同协议）──
    studies = sorted(adata.obs["study"].astype(str).unique())
    n, g = adata.shape
    print(f"[2] 逐研究归一化（{len(studies)} 个 study），写入 memmap {X_PATH} ...",
          flush=True)
    Xm = np.lib.format.open_memmap(X_PATH, mode="w+", dtype=np.float32,
                                   shape=(n, g))
    for st in studies:
        m = (adata.obs["study"].astype(str) == st).values
        sub = adata[m].copy()
        sc.pp.normalize_total(sub, target_sum=1e4)
        sc.pp.log1p(sub)
        Xs = sub.X.toarray() if sp.issparse(sub.X) else np.asarray(sub.X)
        Xm[m] = Xs.astype(np.float32)
        print(f"    [{st}] 归一化 {int(m.sum())} 细胞", flush=True)
        del sub, Xs
    Xm.flush()
    del Xm
    print(f"    X memmap 落盘完成: {n} x {g}", flush=True)

    # ── 细胞类型注释（marker argmax）+ 置信度 ──
    print("[3] marker-argmax 细胞类型注释 ...", flush=True)
    P.annotate_celltypes(adata, P.CELLTYPE_MARKERS)
    ct_cols = [c for c in adata.obs.columns if str(c).startswith("sc_")]
    ct_names = np.array([str(c)[3:] for c in ct_cols])
    ct_scores = np.asarray(adata.obs[ct_cols].values, dtype=np.float32)
    cell_type = np.asarray(adata.obs["cell_type"].astype(str))
    # 注释置信度：top1 - top2 marker 分数（<0 不可能；接近 0 表示两类难分）
    if ct_scores.shape[1] >= 2:
        part = np.partition(ct_scores, -2, axis=1)
        ct_margin = (part[:, -1] - part[:, -2]).astype(np.float32)
    else:
        ct_margin = np.full(n, np.nan, dtype=np.float32)
    print(f"    注释 {ct_scores.shape[1]} 类: {list(ct_names)}", flush=True)
    print(f"    类别分布: {dict(pd.Series(cell_type).value_counts())}", flush=True)

    # ── GSE225948 原生注释（其余数据集为空串）──
    def _obs_str(col):
        if col in adata.obs.columns:
            return adata.obs[col].astype(str).fillna("").replace(
                {"nan": "", "None": ""}).values
        return np.full(n, "", dtype=object)

    ct_parent = _obs_str("parent").astype(str)
    ct_sub = _obs_str("sub.celltype").astype(str)

    # ── 状态 score（与 io_data 同协议）──
    P.add_state_scores(adata, P.DAM_GENES, P.INFLAM_GENES)
    dam = np.asarray(adata.obs["dam_score"], dtype=float)
    infl = np.asarray(adata.obs["infl_score"], dtype=float)
    dz = (dam - dam.mean()) / (dam.std() + 1e-8)
    iz = (infl - infl.mean()) / (infl.std() + 1e-8)
    state = 0.5 * dz + 0.5 * iz

    tl = np.asarray(adata.obs["time_label"].astype(str))
    study = np.asarray(adata.obs["study"].astype(str))
    sample = _obs_str("sample").astype(str)
    condition = _obs_str("condition").astype(str)
    genes = np.array([str(x) for x in adata.var_names])

    # ── 落盘元数据 ──
    print("[4] 保存元数据 ...", flush=True)
    np.savez(
        META_PATH,
        genes=genes, dam=dam, infl=infl, state=state, time_label=tl,
        cell_type=cell_type, ct_scores=ct_scores, ct_names=ct_names,
        ct_margin=ct_margin, ct_parent=ct_parent, ct_sub=ct_sub,
        study=study, sample=sample, condition=condition,
        confidence_levels=np.array(confidence_levels),
    )
    print(f"    -> {META_PATH}", flush=True)

    # ── 汇总 ──
    print("[done] 缓存重建完成", flush=True)
    print(f"    X   = {X_PATH}  ({n} x {g} float32 = "
          f"{n*g*4/1e9:.2f} GB)", flush=True)
    print(f"    time_label = {dict(pd.Series(tl).value_counts())}", flush=True)
    print(f"    study      = {dict(pd.Series(study).value_counts())}", flush=True)
    print(f"    condition  = {dict(pd.Series(condition).value_counts())}", flush=True)
    print(f"    原生注释覆盖: parent 非空 {int((ct_parent!='').sum())} 细胞 "
          f"({(ct_parent!='').mean()*100:.1f}%)，"
          f"sub.celltype 非空 {int((ct_sub!='').sum())}", flush=True)
    print(f"    state range [{state.min():.2f}, {state.max():.2f}] "
          f"mean={state.mean():.2f}", flush=True)
    return X_PATH, META_PATH


def load_ct_cache(x_path=X_PATH, meta_path=META_PATH, load_X=True):
    """读取带细胞类型元数据的缓存。

    load_X=False 时只读元数据（不触碰 2.8GB 的 X），用于快速检查。
    """
    z = np.load(meta_path, allow_pickle=True)
    meta = {k: z[k] for k in z.files}
    if load_X:
        meta["X"] = np.load(x_path, mmap_mode="r")
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-cells", type=int, default=0,
                    help="每 study 最大细胞数（0=全量，仅用于快速试跑）")
    ap.add_argument("--conf", type=str, default="ABC",
                    help="DoRothEA confidence 级别，如 ABC / AB / C")
    args = ap.parse_args()
    build(confidence_levels=list(args.conf), max_cells=args.max_cells)
