"""Apretundo con consola propia: espera jugadores, mata Glares, JFR y cuenta trabas N minutos con todos quietos.
Uso: python medir_quieto.py <etiqueta> <minutos> <jugador1,jugador2>"""
import os, re, subprocess, sys, time, urllib.request
sys.path.insert(0, r"C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos\tienda")
import armar as A, mundos as M
etq, minutos, jug = sys.argv[1], float(sys.argv[2]), sys.argv[3].split(",")
SP = r"C:\Users\frans\MinecraftServer\diagnostico"
JDK = r"C:\Users\frans\AppData\Roaming\PrismLauncher\java\java-runtime-delta\bin"
m = M.uno("apretundo"); d = M.carpeta(m); log = os.path.join(d, "logs", "latest.log")
def p(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
if M.escucha(m["puerto"]):
    urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8765/api/server/apretundo/apagar", data=b"{}", method="POST"), timeout=250).read()
    p("apagado el de la Casa")
srv = subprocess.Popen(A.comando_server(), cwd=d, stdin=subprocess.PIPE, stdout=open(os.path.join(d, f"medir-{etq}.out"), "w", encoding="utf-8"),
                       stderr=subprocess.STDOUT, text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
def c(t):
    if srv.poll() is None:
        srv.stdin.write(t + "\n"); srv.stdin.flush()
while not M.escucha(m["puerto"]):
    if srv.poll() is not None: p("murio"); sys.exit(1)
    time.sleep(2)
p("escuchando"); open(os.path.join(SP, f"{etq}.listo"), "w").write("1")
t0 = time.time()
while time.time() - t0 < 600:
    txt = open(log, encoding="utf-8", errors="replace").read()
    if all(f"{j} joined the game" in txt for j in jug): break
    time.sleep(3)
p("adentro:", jug)
# pacifico mientras dura (2026-12-06: se murio el caballo de Agus en una prueba); se devuelve al final
dif = next((l.split("=", 1)[1].strip() for l in open(os.path.join(d, "server.properties"), encoding="utf-8") if l.startswith("difficulty=")), "normal")
c("difficulty peaceful")
time.sleep(30)
desde = os.path.getsize(log)
c("kill @e[type=friendsandfoes:glare]"); time.sleep(2)
c("spark tps"); time.sleep(2)
pid = srv.pid
r = subprocess.run([os.path.join(JDK, "jcmd.exe"), str(M._pid_del_puerto(m["puerto"])), "JFR.start", f"name={etq}", "settings=profile",
                    f"duration={int(minutos*60)}s", f"filename={os.path.join(SP, etq + '.jfr')}"], capture_output=True, text=True)
p("JFR:", r.stdout.strip()[-120:])
inicio = os.path.getsize(log)
t1 = time.time()
while time.time() - t1 < minutos * 60:
    time.sleep(30)
    c("spark tps")
time.sleep(5)
seg = open(log, encoding="utf-8", errors="replace").read()
pre = seg[desde:inicio]; seg = seg[inicio:]
for l in re.findall(r".*Killed.*", pre): p("limpieza:", l[-120:])
ms = [int(v) for v in re.findall(r"Running (\d+)ms or", seg)]
p(f"TRABAS en {minutos} min: {len(ms)}, max {max(ms) if ms else 0} ms, >1 s: {sum(v > 1000 for v in ms)} | {ms}")
for l in re.findall(r".*(?:TPS from last|Tick durations|ms/tick).*", seg)[-6:]: p("spark:", l[-150:])
c(f"difficulty {dif}"); p("dificultad devuelta:", dif)
p("queda prendido; orden por archivo")
orden = os.path.join(SP, f"{etq}.orden")
while srv.poll() is None:
    if os.path.exists(orden):
        for l in open(orden).read().splitlines():
            if l.strip(): c(l.strip()); p("orden:", l.strip())
        os.remove(orden)
    time.sleep(2)
p("cerrado", srv.returncode)
