import re
P = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study/manuscript_r2_v1.md"
lines = open(P, encoding="utf-8").read().split("\n")

print("== Table N references ==")
for i, l in enumerate(lines, 1):
    for m in re.finditer(r"Table\s+[123]\b", l):
        a = max(0, m.start() - 70); b = min(len(l), m.end() + 70)
        print(f"{i:>4}  ...{l[a:b]}...")

print("\n== Abstract word count ==")
ab = lines[11]
w = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.]*", ab)
print("words:", len(w))

print("\n== Conclusion block ==")
print(lines[197][:160])

print("\n== Highlights ==")
for i in range(5, 10):
    print(i + 1, lines[i][:100])
