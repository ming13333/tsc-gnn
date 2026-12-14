"""比对 log1p-CPM 200 集与 1000 集结果，输出最终表与嵌套自检。

用法：python feas_v8_compare.py
输出：_feas_logcpm_final.md（可直接贴入 PREEXP 报告）
"""
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
J200 = os.path.join(ROOT, "_feas_200rand_logcpm.json")
J1000 = os.path.join(ROOT, "_feas_1000rand_logcpm.json")


def load(p):
    if not os.path.exists(p):
        return None
    return {o["stratum"]: o for o in json.load(open(p, encoding="utf-8")) if o.get("status") == "ok"}


a, b = load(J200), load(J1000)
if b is None:
    raise SystemExit("1000 集结果不存在：%s" % J1000)

lines = []
print("=== 嵌套自检：1000 集的前 200 个 fold 应与 200 集逐位相同 ===")
for k in sorted(b):
    if a is None or k not in a:
        print("  %-4s 无对照" % k)
        continue
    f1, f2 = a[k]["folds"], b[k]["folds"][: a[k]["n_rand"]]
    same = len(f1) == len(f2) and all(abs(x - y) < 1e-12 for x, y in zip(f1, f2))
    print("  %-4s n=%d  folds identical: %s" % (k, len(f1), same))
    if not same:
        bad = [(i, x, y) for i, (x, y) in enumerate(zip(f1, f2)) if abs(x - y) >= 1e-12][:3]
        print("    前 3 处不一致:", bad)

print("\n=== 1,000 集最终结果 ===")
hdr = ("| 分层 | E | 下限 | REAL | 随机均值±SD | 2.5–97.5% | 超出 | 经验 p | 比值 | z | 同向 |\n"
       "|---|---|---|---|---|---|---|---|---|---|---|")
rows = [hdr]
for k in ("all", "Mg", "EC"):
    o = b.get(k)
    if not o:
        continue
    line = ("| %s | %d | %d | **%.2f×** | %.2f±%.2f | %.2f–%.2f | %d/%d | **%.4f** | %.3f | %.2f | %.0f%% |"
            % (k, o["E"], o["floor"], o["real_fold"], o["rand_mean"], o["rand_sd"],
               o["rand_q025"], o["rand_q975"], o["exceed"], o["n_rand"], o["emp_p"],
               o["ratio_over_mean"], o["z_of_real"], 100 * o["real_pos"]))
    rows.append(line)
    print(line.replace("|", " ").replace("**", ""))

for k in ("all", "Mg", "EC"):
    o = b.get(k)
    if not o:
        continue
    fa = o["folds"]
    over = sorted([x for x in fa if x >= o["real_fold"] - 1e-9])
    print("\n%s: 超出真实值的随机 fold = %s" % (k, over if len(over) <= 6 else str(over[:6]) + " ..."))
    print("   p 理论下限 = 1/%d = %.6f" % (o["n_rand"] + 1, 1.0 / (o["n_rand"] + 1)))

open(os.path.join(ROOT, "_feas_logcpm_final.md"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("\n已写出 _feas_logcpm_final.md")
