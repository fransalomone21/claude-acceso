"""Solo lectura: cuenta las entidades guardadas del mundo por tipo, en total y cerca de cada jugador."""
import sys, os, struct, zlib, gzip, collections, glob, json, time
W = sys.argv[1]
def nbt(b):
    p = 0
    def s():
        nonlocal p
        n = struct.unpack_from(">H", b, p)[0]; p += 2
        v = b[p:p+n].decode("utf-8", "replace"); p += n; return v
    F = {1: (">b", 1), 2: (">h", 2), 3: (">i", 4), 4: (">q", 8), 5: (">f", 4), 6: (">d", 8)}
    def val(t):
        nonlocal p
        if t in F:
            f, n = F[t]; v = struct.unpack_from(f, b, p)[0]; p += n; return v
        if t == 8: return s()
        if t in (7, 11, 12):
            n = struct.unpack_from(">i", b, p)[0]; p += 4
            k = {7: 1, 11: 4, 12: 8}[t]; v = struct.unpack_from(">%d%s" % (n, {7: "b", 11: "i", 12: "q"}[t]), b, p); p += n*k; return v
        if t == 9:
            t2 = b[p]; p += 1; n = struct.unpack_from(">i", b, p)[0]; p += 4
            return [val(t2) for _ in range(n)]
        d = {}
        while True:
            t2 = b[p]; p += 1
            if t2 == 0: return d
            k = s(); d[k] = val(t2)
    t = b[p]; p += 1; s(); return val(t)
nombres = {u["uuid"]: u["name"] for u in json.load(open(os.path.join(W, "..", "usercache.json"), encoding="utf-8"))}
jug = {}
for f in glob.glob(os.path.join(W, "playerdata", "*.dat")):
    u = os.path.basename(f)[:-4]; d = nbt(gzip.open(f).read())
    jug[nombres.get(u, u[:8])] = (d["Pos"], d["Dimension"], d.get("playerGameType"), time.strftime("%d/%m %H:%M", time.localtime(os.path.getmtime(f))))
for n, j in jug.items(): print("jugador", n, [round(x) for x in j[0]], j[1], "modo", j[2], "guardado", j[3])
DIM = {"entities": "minecraft:overworld", "DIM-1/entities": "minecraft:the_nether", "DIM1/entities": "minecraft:the_end"}
tot = collections.Counter(); cerca = {n: collections.Counter() for n in jug}; chunks = collections.Counter(); persist = collections.Counter()
carpetas = [(os.path.join(W, k), v) for k, v in DIM.items()]
for c in glob.glob(os.path.join(W, "dimensions", "*", "*", "entities")):
    q = c.replace("\\", "/").split("/"); carpetas.append((c, q[-3] + ":" + q[-2]))
for c, dim in carpetas:
    for f in glob.glob(os.path.join(c, "*.mca")):
        b = open(f, "rb").read()
        if len(b) < 8192: continue
        for i in range(1024):
            o = struct.unpack_from(">I", b, i*4)[0]; off = (o >> 8)*4096
            if not o or off + 5 > len(b): continue
            n, cm = struct.unpack_from(">IB", b, off)
            try:
                r = b[off+5:off+4+n]; d = nbt(zlib.decompress(r) if cm == 2 else gzip.decompress(r) if cm == 1 else r)
            except Exception: continue
            cx, cz = d["Position"]
            for e in d["Entities"]:
                tot[e["id"]] += 1; chunks[(dim, cx, cz)] += 1
                if e.get("PersistenceRequired"): persist[e["id"]] += 1
                for nj, j in jug.items():
                    if j[1] == dim and max(abs(cx - int(j[0][0]//16)), abs(cz - int(j[0][2]//16))) <= 6: cerca[nj][e["id"]] += 1
print("TOTAL guardadas", sum(tot.values())); print("  " + ", ".join(f"{k} {v}" for k, v in tot.most_common(35)))
for n, c in cerca.items():
    if c: print(f"cerca de {n}: {sum(c.values())}"); print("  " + ", ".join(f"{k} {v}" for k, v in c.most_common(25)))
print("pedazos mas cargados:", chunks.most_common(6)); print("persistentes:", persist.most_common(10))
