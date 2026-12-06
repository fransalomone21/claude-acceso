"""Reparte las muestras del hilo del server de un .jfr por mod (el primer marco que no es de minecraft/java/neoforge)."""
import collections, re, subprocess, sys
jfr, archivo = sys.argv[1], sys.argv[2]
out = subprocess.run([jfr, "print", "--events", "jdk.ExecutionSample", "--stack-depth", "80", archivo],
                     capture_output=True, text=True, errors="replace").stdout
eventos = out.split("jdk.ExecutionSample")
BASE = re.compile(r"^(java\.|jdk\.|sun\.|net\.minecraft\.|com\.mojang\.|net\.neoforged\.|it\.unimi\.|com\.google\.|"
                  r"org\.spongepowered|com\.llamalad7|cpw\.|io\.netty|org\.slf4j|org\.apache|net\.caffeinemc|malte0811|"
                  r"org\.embeddedt\.modernfix|dev\.architectury|com\.sun\.)")
por_mod, por_fase, total = collections.Counter(), collections.Counter(), 0
for e in eventos:
    if "Server thread" not in e:
        continue
    marcos = re.findall(r"^\s+([\w.$/]+)\.[\w$<>]+\(", e, re.M)
    if not marcos:
        continue
    total += 1
    mod = next((m for m in marcos if not BASE.match(m)), None)
    if mod:
        partes = mod.split(".")
        por_mod[".".join(partes[:3])] += 1
    else:
        por_mod["(vanilla/neoforge)"] += 1
    texto = " ".join(marcos)
    fase = ("esperando" if "waitForTasks" in texto or "managedBlock" in texto and "tickChildren" not in texto else
            "funciones de datapack" if "ServerFunctionManager" in texto else
            "entidades" if re.search(r"tickNonPassenger|EntityTickList|aiStep|Brain", texto) else
            "chunks/bloques" if re.search(r"tickChunk|ChunkMap|ServerChunkCache|BlockEntity|tickBlock", texto) else
            "red" if re.search(r"ServerGamePacketListener|Connection|PacketListener", texto) else
            "guardado" if re.search(r"save|Save|NbtIo|RegionFile", texto) else "otro")
    por_fase[fase] += 1
print(f"muestras del hilo del server: {total}")
print("POR FASE:")
for k, v in por_fase.most_common():
    print(f"  {100*v/total:5.1f} %  {k}")
print("POR MOD (top 25):")
for k, v in por_mod.most_common(25):
    print(f"  {100*v/total:5.1f} %  {k}")
