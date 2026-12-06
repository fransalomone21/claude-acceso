"""Prueba de lag de Apretundo: prende el server con la consola propia, espera al jugador, lo pasea por terreno nuevo
en espectador (8 bloques/s) durante N minutos, con spark perfilando los ticks lentos y el registro de GC.
Uso: python prueba_lag.py <etiqueta> <x0> <z0> <dx> <dz> <minutos> [args de java extra separados por |]"""
import os, re, subprocess, sys, time
sys.path.insert(0, r"C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos\tienda")
import armar as A, mundos as M

etq, x0, z0, dx, dz, minutos = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
extra = [a for a in (sys.argv[7].split("|") if len(sys.argv) > 7 else []) if a]
JUG = "APRETIN1"
m = M.uno("apretundo"); d = M.carpeta(m)
log = os.path.join(d, "logs", "latest.log")
def p(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)

if M.escucha(m["puerto"]):
    p("ya prendido: lo apago por la Casa")
    import urllib.request
    urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:8765/api/server/apretundo/apagar", data=b"{}", method="POST"), timeout=200).read()
    time.sleep(5)
args = ["-Xms2G", "-Xmx8G"] + extra + [f"-Xlog:gc*:file=logs/gc-{etq}.log:time,uptime:filecount=1,filesize=50M"]
open(os.path.join(d, "user_jvm_args.txt"), "w").write("\n".join(args) + "\n")
p("jvm:", args)
out = open(os.path.join(d, f"prueba-{etq}.out"), "w", encoding="utf-8")
srv = subprocess.Popen(A.comando_server(), cwd=d, stdin=subprocess.PIPE, stdout=out, stderr=subprocess.STDOUT, text=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
def c(t):
    srv.stdin.write(t + "\n"); srv.stdin.flush()
t0 = time.time()
while not M.escucha(m["puerto"]):
    if srv.poll() is not None: p("el server murio"); sys.exit(1)
    time.sleep(2)
p(f"escuchando en {time.time()-t0:.0f} s; espero a {JUG}")
open(os.path.join(d, f"prueba-{etq}.listo"), "w").write("listo")
while True:
    txt = open(log, encoding="utf-8", errors="replace").read()
    if f"{JUG} joined the game" in txt: break
    time.sleep(3)
p("entro; 40 s de asentarse")
time.sleep(40)
desde = os.path.getsize(log)
c(f"data get entity {JUG} Pos"); time.sleep(2)
c(f"gamemode spectator {JUG}")
c(f"tp {JUG} {x0} 120 {z0}")
time.sleep(5)
c(f"spark profiler start --timeout {int(minutos*60)+20} --only-ticks-over 100 --save-to-file")
p("paseo empieza")
x, z, t1, n = x0, z0, time.time(), 0
while time.time() - t1 < minutos * 60:
    time.sleep(8)
    x += dx; z += dz; n += 1
    c(f"tp {JUG} {x} 120 {z}")
    if n % 4 == 0: c("spark tps")
p(f"paseo terminado: {n} saltos, hasta {x},{z}")
time.sleep(30)
c(f"gamemode survival {JUG}")
txt = open(log, encoding="utf-8", errors="replace").read()
pos = re.search(rf"{JUG} has the following entity data: \[([-\d.]+)d, ([-\d.]+)d, ([-\d.]+)d\]", txt[desde:] if len(txt) > desde else txt)
if pos: c(f"tp {JUG} {pos.group(1)} {pos.group(2)} {pos.group(3)}"); p("devuelto a", pos.groups())
else: p("NO encontre la posicion original")
time.sleep(3)
nuevo = open(log, encoding="utf-8", errors="replace").read()
seg = nuevo[desde:]
ms = [int(v) for v in re.findall(r"Running (\d+)ms or", seg)]
p(f"CAN'T KEEP UP: {len(ms)} veces, max {max(ms) if ms else 0} ms, >1000ms: {sum(1 for v in ms if v > 1000)}, lista {ms}")
for l in re.findall(r".*(?:TPS from last|Tick durations|ms/tick|MSPT).*", seg)[-12:]: p("spark:", l[-160:])
p("listo; el server queda prendido con la consola de este script (apagar con: stop)")
c("say prueba terminada")
# deja el server vivo esperando: escucha un archivo de orden
orden = os.path.join(d, f"prueba-{etq}.orden")
while srv.poll() is None:
    if os.path.exists(orden):
        for l in open(orden).read().splitlines():
            if l.strip(): c(l.strip()); p("orden:", l.strip())
        os.remove(orden)
    time.sleep(2)
p("server cerrado, codigo", srv.returncode)
