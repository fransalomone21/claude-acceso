"""Arma en la note la carpeta que va a la notebook de Male: solo conejito (1.21.1), con el Minecraft ya bajado."""
import json, os, shutil, subprocess, sys

pd = os.path.join(os.environ["APPDATA"], "PrismLauncher")
kit = r"C:\Users\frans\MinecraftServer\kit-casa\Minecraft-casa"
paq = r"C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos\paquete"
sale = r"C:\Users\frans\MinecraftServer\kit-casa\male\Minecraft-casa"
if os.path.isdir(sale):
    sys.exit("ya existe: " + sale)
os.makedirs(os.path.join(sale, "instancias"))

for f in ("Minecraft.exe", "casa-red.txt", "PrismLauncher-9.4.zip"):
    shutil.copy2(os.path.join(kit, f), sale)
for f in ("instalar-casa.ps1", "INSTALAR.bat", "invitado-red.ps1", "red-zerotier.txt"):
    shutil.copy2(os.path.join(paq, f), sale)
shutil.copytree(os.path.join(pd, "java", "java-runtime-delta"), os.path.join(sale, "java", "java-runtime-delta"))

base = os.path.join(sale, "prism-base")
for d in ("libraries", "meta", "icons"):
    shutil.copytree(os.path.join(pd, d), os.path.join(base, d))
shutil.copy2(os.path.join(pd, "metacache"), base)
os.makedirs(os.path.join(base, "assets", "indexes"))
idx = os.path.join(pd, "assets", "indexes", "17.json")
shutil.copy2(idx, os.path.join(base, "assets", "indexes"))
hashes = {o["hash"] for o in json.load(open(idx, encoding="utf-8"))["objects"].values()}
faltan = 0
for h in hashes:
    src = os.path.join(pd, "assets", "objects", h[:2], h)
    dst = os.path.join(base, "assets", "objects", h[:2])
    if not os.path.exists(src):
        faltan += 1
        continue
    os.makedirs(dst, exist_ok=True)
    shutil.copy2(src, dst)
total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(sale) for f in fs)
print(f"sonidos y texturas de Minecraft: {len(hashes)}, faltan {faltan}; total {total/1048576:.0f} MB")
