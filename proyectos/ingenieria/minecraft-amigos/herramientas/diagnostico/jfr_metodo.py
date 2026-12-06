import collections, re, subprocess, sys
jfr, archivo, prefijos = sys.argv[1], sys.argv[2], sys.argv[3:]
out = subprocess.run([jfr, "print", "--events", "jdk.ExecutionSample", "--stack-depth", "80", archivo],
                     capture_output=True, text=True, errors="replace").stdout
c = {p: collections.Counter() for p in prefijos}
for e in out.split("jdk.ExecutionSample"):
    if "Server thread" not in e:
        continue
    marcos = re.findall(r"^\s+([\w.$/]+\.[\w$<>]+)\(", e, re.M)
    for p in prefijos:
        m = [x for x in marcos if x.startswith(p)]
        if m:
            c[p][m[-1]] += 1   # el mas externo del mod: quien lo llama
for p in prefijos:
    print(p)
    for k, v in c[p].most_common(6):
        print(f"   {v:5d}  {k}")
