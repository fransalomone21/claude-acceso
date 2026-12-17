"""Cuantos pedazos de mapa nuevos por segundo genera un server, sin jugadores (Chunky). Compara arreglos: siempre la misma
zona virgen, que se borra al terminar para que la corrida siguiente empiece igual. SOLO sobre una carpeta 'copia'.
Uso: python medir_generacion.py <carpeta de la copia> <etiqueta> [radio en bloques=320] [centro=24000]"""
import os, re, subprocess, sys, threading, time
copia, etq = sys.argv[1:3]
radio = int(sys.argv[3]) if len(sys.argv) > 3 else 320
centro = int(sys.argv[4]) if len(sys.argv) > 4 else 24000
if "copia" not in os.path.basename(os.path.normpath(copia)).lower(): sys.exit("solo sobre una carpeta que diga 'copia'")

nivel = re.search(r"(?m)^level-name=(.+)", open(os.path.join(copia, "server.properties")).read()).group(1).strip()


def limpiar():
    n = 0
    for s in ("region", "entities", "poi"):
        d = os.path.join(copia, nivel, s)
        if not os.path.isdir(d): continue
        for f in os.listdir(d):
            x, z = map(int, f.split(".")[1:3])
            if abs(x * 512 - centro) < 4096 and abs(z * 512 - centro) < 4096: os.remove(os.path.join(d, f)); n += 1
    return n


limpiar()
srv = subprocess.Popen(["cmd", "/c", os.path.join(copia, "start.bat")], cwd=copia, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=subprocess.CREATE_NO_WINDOW)
L = []; out = open(os.path.join(r"C:\Users\frans\MinecraftServer\diagnostico", etq + ".gen.out"), "w", encoding="utf-8")


def leer():
    for l in srv.stdout: L.append((time.time(), l)); out.write(l); out.flush()


threading.Thread(target=leer, daemon=True).start()


def espera(pat, tope):
    t = time.time()
    while time.time() - t < tope and srv.poll() is None:
        for h, l in list(L):
            if re.search(pat, l): return h
        time.sleep(.3)


def c(t): srv.stdin.write(t + "\n"); srv.stdin.flush()


t0 = time.time(); ok = espera(r"Done \(", 300)
if not ok: print(etq, "ROJO: no arranco"); print("".join(l for _, l in L[-15:])); sys.exit(1)
time.sleep(3)
for x in ("chunky cancel", "chunky confirm", "chunky world minecraft:overworld", f"chunky center {centro} {centro}", "chunky shape square", f"chunky radius {radio}"): c(x); time.sleep(.3)
t1 = time.time(); c("chunky start")
fin = espera(r"Task finished for minecraft:overworld", 420)
txt = "".join(l for h, l in L if h >= t1)
av = re.findall(r"Processed: (\d+) chunks", txt)
seg = (fin or time.time()) - t1
n = int(av[-1]) if av else 0
print(f"{etq}: {n} pedazos en {seg:.0f} s = {n/seg:.1f} por segundo{'' if fin else '  (NO TERMINO)'} | errores de generacion: "
      f"{len(re.findall(r'(?i)exception|crash', txt))}")
c("stop")
try: srv.wait(120)
except subprocess.TimeoutExpired: print("no cerro"); subprocess.run(["taskkill", "/T", "/F", "/PID", str(srv.pid)])
limpiar()
