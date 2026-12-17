"""Un ensayo entero de punta a punta sobre una copia nueva de un mundo vivo: rehace la copia, le suma mods de prueba, si se
pide genera antes el mapa por donde van a pasar, abre los dos juegos reales (note y PC), corre medir_reloj.py y cierra.
Uso: python ensayo_dos.py <mundo> <etiqueta> [--mods slug==ver,...] [--pregenerar] [--prop clave=valor,...] [--plan "..."]
Sale por pantalla el resumen; detalle en diagnostico/<etiqueta>.reloj.txt y .pilas.txt"""
import glob, os, re, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); DIAG = r"C:\Users\frans\MinecraftServer\diagnostico"
PLAN = ("quietos:60;salto:20:6000,6000,0,0|-6000,-6000,0,0;caballo:75:6020,6000,12,0|-6020,-6000,-12,0;"
        "elytra:45:7000,6000,30,0|-7000,-6000,-30,0;volver:30")
C2ME = "c2me-neoforge==0.4.0-alpha.0.124+1.21.1"


def op(n, d=None): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def py(*a): return subprocess.run([sys.executable, *a], cwd=AQUI)


def pregenerar(copia, zonas):
    """Chunky con C2ME puesto sólo para esto (2,9 veces más rápido, medido); después se sacan los dos."""
    srv = subprocess.Popen(["cmd", "/c", os.path.join(copia, "start.bat")], cwd=copia, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=subprocess.CREATE_NO_WINDOW)
    def c(t): srv.stdin.write(t + "\n"); srv.stdin.flush()
    def hasta(pat):
        for l in srv.stdout:
            if re.search(pat, l): return True
        return False
    if not hasta(r"Done \("): sys.exit("pregenerar: no arranco")
    for x, z, rx, rz in zonas:
        t = time.time()
        for o in ("chunky world minecraft:overworld", "chunky shape rectangle", f"chunky center {x} {z}", f"chunky radius {rx} {rz}", "chunky start"):
            c(o); time.sleep(.5)
        if not hasta(r"Task finished for minecraft:overworld"): sys.exit("pregenerar: se corto")
        print(f"pregenerado {x},{z} radio {rx}x{rz} en {time.time()-t:.0f} s", flush=True)
    c("stop"); hasta(r"(?!)"); srv.wait(120)


if __name__ == "__main__":
    mundo, etq = sys.argv[1:3]
    mods = [x for x in (op("--mods") or "").split(",") if x]; pre = "--pregenerar" in sys.argv
    sumar = mods + ([x for x in ("chunky==1.4.23", C2ME) if x not in mods] if pre else [])
    if py("preparar_copia.py", mundo, *sumar, "--rehacer").returncode: sys.exit(1)
    copia = os.path.join(DIAG, f"{mundo}-copia")
    if pre:
        pregenerar(copia, [(7350, 6000, 1650, 300), (-7350, -6000, 1650, 300)])
        for slug, patron in (("chunky", "Chunky*"), ("c2me", "c2me*")):
            if not any(m.startswith(slug) for m in mods):
                for f in glob.glob(os.path.join(copia, "mods", patron)): os.remove(f)
    p = os.path.join(copia, "server.properties"); t = open(p, encoding="utf-8").read()
    for kv in [x for x in (op("--prop") or "").split(",") if x]:
        k, v = kv.split("="); t = re.sub(rf"(?m)^{re.escape(k)}=.*", f"{k}={v}", t); print("ajuste:", kv)
    open(p, "w", encoding="utf-8").write(t)
    puerto = re.search(r"(?m)^server-port=(\d+)", t).group(1); listo = os.path.join(DIAG, etq + ".listo")
    if os.path.exists(listo): os.remove(listo)
    r = subprocess.Popen([sys.executable, "medir_reloj.py", copia, etq, "fran", "APRETIN1", op("--plan", PLAN)], cwd=AQUI)
    while not os.path.exists(listo) and r.poll() is None: time.sleep(1)
    try:
        if r.poll() is None: py("abrir_clientes.py", mundo, puerto, "pc", "note")
        r.wait()
    finally: py("abrir_clientes.py", "--cerrar")
