import json, subprocess, sys, collections, datetime as dt
JFR, F, T0, T1 = sys.argv[1:5]          # T0/T1 = HH:MM:SS de la ventana de la traba
ev = "jdk.ExecutionSample,jdk.NativeMethodSample,jdk.GCPhasePause,jdk.ThreadPark,jdk.JavaMonitorEnter,jdk.JavaMonitorWait,jdk.CPULoad,jdk.FileRead,jdk.FileWrite,jdk.GCHeapSummary"
r = subprocess.run([JFR, "print", "--json", "--stack-depth", "64", "--events", ev, F], capture_output=True)
E = json.loads(r.stdout.decode("utf-8", "replace"))["recording"]["events"]
def hora(s): return s[11:19]
def hilo(v):
    t = v.get("sampledThread") or v.get("eventThread") or {}
    return t.get("javaName") or t.get("osName") or ""
def marcos(v):
    st = v.get("stackTrace") or {}
    return [f["method"]["type"]["name"].replace("/", ".") + "." + f["method"]["name"] for f in st.get("frames", [])]
def seg(v):
    d = v.get("duration") or "PT0S"
    return float(d[2:-1].split("M")[-1] or 0) if d.startswith("PT") else 0
seg_srv = collections.Counter(); dentro = []; fuera = []; gc = []; park = []; cpu = []; otros = collections.Counter(); io = []
for e in E:
    v, t = e["values"], e["type"]
    h = hora(v["startTime"]); en = T0 <= h <= T1
    if t in ("jdk.ExecutionSample", "jdk.NativeMethodSample"):
        n = hilo(v)
        if n == "Server thread":
            if t == "jdk.ExecutionSample": seg_srv[h] += 1
            (dentro if en else fuera).append((t, marcos(v)))
        elif en: otros[n.rstrip("0123456789") ] += 1
    elif t == "jdk.GCPhasePause": gc.append((seg(v), h))
    elif t == "jdk.CPULoad": cpu.append((h, v["jvmUser"] + v["jvmSystem"], v["machineTotal"]))
    elif hilo(v) == "Server thread": park.append((seg(v), h, t, marcos(v)))
print("hora de los eventos (primera):", E[0]["values"]["startTime"])
print("pausas de memoria:", len(gc), "peor", sorted(gc, reverse=True)[:4])
print("cpu java/maquina media: %.0f%% / %.0f%%" % (100*sum(c[1] for c in cpu)/len(cpu), 100*sum(c[2] for c in cpu)/len(cpu)))
print("esperas largas del hilo:")
for s, h, t, m in sorted(park, key=lambda x: -x[0])[:8]:
    print("  %.2f s %s %s" % (s, h, t)); print("      " + " < ".join(x.split(".")[-2] + "." + x.split(".")[-1] for x in m[:16]))
print("muestras por 10 s:")
b = collections.Counter()
for h, n in seg_srv.items(): b[h[:7]] += n
print("  " + "  ".join(f"{k}x={b[k]}" for k in sorted(b)))
def modo(x): return not x.startswith(("net.minecraft.", "java.", "jdk.", "sun.", "com.mojang.", "it.unimi", "net.fabricmc"))
for nom, L in (("DENTRO DE LA TRABA", dentro), ("FUERA", fuera)):
    print(f"== {nom}: {len(L)} muestras")
    hoja, mod, cad = collections.Counter(), collections.Counter(), collections.Counter()
    for t, m in L:
        if not m: continue
        hoja[m[0]] += 1
        for x in {".".join(y.split(".")[:4]) for y in m if modo(y)}: mod[x] += 1
        for x in {y for y in m if "$" in y or modo(y)}: cad[x] += 1
    for tit, c, k in (("mod en la pila", mod, 14), ("hoja", hoja, 10), ("inyecciones", cad, 22)):
        print(" ", tit)
        for x, n in c.most_common(k): print("    %5.1f %%  %s" % (100*n/max(1, len(L)), x))
print("otros hilos en la traba:", otros.most_common(8))
