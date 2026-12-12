# -*- coding: utf-8 -*-
"""
W11 §八-1 收尾：用库级（W2，4v4 精确置换）代码交叉核对 _flagship_audit_full.csv 的
池化细胞级显著边计数（2d→14d = 19，sham→14d = 36）。

只读三个既有文件，不重跑管线：
  rewiring_study/_flagship_audit_full.csv   原管线（拼接轴, n_perm=200, 池化细胞级）
  w2_sample_level/W2_edges_stroke2d_vs_14d.csv   库级（4v4, 71 分配, 精确 p）
  w2_sample_level/W2_edges_sham2d_vs_stroke2d.csv 对照用

输出：xcheck_flagship_audit.csv / .md
"""
import os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
AUD = os.path.join(ROOT, "rewiring_study", "_flagship_audit_full.csv")
W2_TIME = os.path.join(ROOT, "w2_sample_level", "W2_edges_stroke2d_vs_14d.csv")
W2_TRT = os.path.join(ROOT, "w2_sample_level", "W2_edges_sham2d_vs_stroke2d.csv")
W2C = os.path.join(ROOT, "w2_sample_level", "W2c_edges_sham2d_vs_14dstroke.csv")

FLOOR = 2 / 70


def key(df, a="source", b="target"):
    return df[a].str.lower() + "|" + df[b].str.lower()


def main():
    aud = pd.read_csv(AUD)
    print(f"audit rows = {len(aud)}  (tested edges, 4 transitions)")

    w2t = pd.read_csv(W2_TIME)
    w2c = pd.read_csv(W2_TRT)
    w2s14 = pd.read_csv(W2C)
    w2t["k"] = key(w2t)
    w2c["k"] = key(w2c)
    w2s14["k"] = key(w2s14)
    w2t_map = w2t.set_index("k")
    w2c_map = w2c.set_index("k")
    w2s14_map = w2s14.set_index("k")
    print(f"W2 2d_vs_14d estimable = {len(w2t)} ; 2d_treatment estimable = {len(w2c)} ; "
          f"sham2d_vs_14dstroke estimable = {len(w2s14)}")

    def bh(pv):
        pv = np.asarray(pv, float); m = len(pv); o = np.argsort(pv)
        q = np.empty(m); prev = 1.0
        for i in range(m - 1, -1, -1):
            prev = min(prev, pv[o[i]] * m / (i + 1)); q[o[i]] = prev
        return q

    if "q_BH" not in w2s14.columns:
        w2s14["q_BH"] = bh(w2s14["p_exact_70"].values)
        w2s14_map = w2s14.set_index("k")

    rows = []
    for trans, qcol, dwcol in [("2d_14d", "q_pooled_2d_14d", "dW_2d_14d"),
                               ("sham_14d", "q_pooled_sham_14d", "dW_sham_14d"),
                               ("sham_24h", "q_pooled_sham_24h", "dW_sham_24h"),
                               ("24h_2d", "q_pooled_24h_2d", "dW_24h_2d")]:
        sig = aud[aud[qcol] < 0.05].copy()
        sig["k"] = key(sig, "tf", "target")
        n = len(sig)
        if trans == "2d_14d":
            ref, refname = w2t_map, "W2 2d stroke vs 14d stroke (4v4)"
        elif trans == "sham_14d":
            ref, refname = w2s14_map, "W2c 2d sham vs 14d stroke (4v4, 同队列)"
        else:
            ref, refname = None, "无同队列 4v4 对照（拼接轴，不可复现）"
        if ref is None:
            rows.append(dict(transition=trans, n_pooled_q05=n,
                             estimable_at_library=np.nan, at_floor_at_library=np.nan,
                             sign_agree=np.nan, median_abs_dW_library=np.nan,
                             reference=refname))
            print(f"\n[{trans}] pooled q<0.05 = {n}; 无同队列 4v4 → 不可核对")
            continue
        inref = sig["k"].isin(ref.index)
        sub = sig[inref].copy()
        if len(sub):
            sub["p_w2"] = ref.loc[sub["k"], "p_exact_70"].values
            sub["q_w2"] = ref.loc[sub["k"], "q_BH"].values
            sub["dW_w2"] = ref.loc[sub["k"], "delta_W_r"].values
            at_floor = int((sub["p_w2"] <= FLOOR + 1e-9).sum())
            sign_agree = int((np.sign(sub["dW_w2"]) == np.sign(sub[dwcol])).sum())
            med_abs = float(np.median(np.abs(sub["dW_w2"])))
        else:
            at_floor = sign_agree = 0
            med_abs = float("nan")
        rows.append(dict(transition=trans, n_pooled_q05=n,
                         estimable_at_library=int(inref.sum()),
                         at_floor_at_library=at_floor,
                         sign_agree=sign_agree,
                         median_abs_dW_library=round(med_abs, 4),
                         reference=refname))
        print(f"\n[{trans}] pooled q<0.05 = {n}; 库级可估 = {inref.sum()}; "
              f"库级达下限 = {at_floor}; 方向一致 = {sign_agree}")
        if len(sub):
            show = sub.sort_values("p_w2")[["tf", "target", dwcol, "q_w2", "p_w2", "dW_w2"]]
            print(show.head(12).to_string(index=False))

    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(BASE, "xcheck_flagship_audit.csv"), index=False, encoding="utf-8-sig")
    print("\n" + out.to_string(index=False))

    # ── 旗舰边逐条：原管线 claims vs 库级 ──
    FLAG = [("2d_14d", "Sox10", "Plp1"), ("2d_14d", "Hey2", "Acta2"),
            ("24h_2d", "Sox2", "Lsamp"), ("24h_2d", "Sox10", "Ank3"),
            ("sham_24h", "Tbx21", "Cxcr3"), ("sham_14d", "Sox9", "Hapln1")]
    print("\n=== 旗舰边库级状态（2d→14d 用 W2 时间对比；其余无 4v4 对照，仅查可估性）===")
    for trans, tf, tgt in FLAG:
        k = f"{tf.lower()}|{tgt.lower()}"
        if trans == "2d_14d":
            if k in w2t_map.index:
                r = w2t_map.loc[k]
                print(f"  {tf}->{tgt:8s} [{trans}] 库级可估 YES  dW_r={r['delta_W_r']:+.3f} "
                      f"p={r['p_exact_70']:.4f} q={r['q_BH']:.3f}")
            else:
                print(f"  {tf}->{tgt:8s} [{trans}] 库级可估 NO（某库检出 <1%）")
        else:
            hit = "YES" if k in w2t_map.index else "NO"
            print(f"  {tf}->{tgt:8s} [{trans}] 无同队列 4v4 对照；在 2d/14d 库级边集内 = {hit}")


if __name__ == "__main__":
    main()
