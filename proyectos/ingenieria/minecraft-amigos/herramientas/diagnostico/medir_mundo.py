"""Antes/despues de cualquier mundo (vivo o congelado) con consola propia: espera a los jugadores, los pone en creativo
(los bichos no los atacan y la carga del server es la real: en pacifico no aparecen monstruos), cuenta entidades, graba
JFR y cuenta las trabas N minutos; al final devuelve el modo de juego. Nunca con el personaje de otro (2026-12-06).
Uso: python medir_mundo.py <mundo> <etiqueta> <minutos> <jugador1[,jugador2]>"""
import os, re, subprocess, sys, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tienda"))
import armar as A, mundos as M
mid, etq, minutos, jug = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4].split(",")
SALIDA = r"C:\Users\frans\MinecraftServer\diagnostico"
os.makedirs(SALIDA, exist_ok=True)
m = M.uno(mid); d = M.carpeta(m); log = os.path.join(d, "logs", "latest.log")
def p(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
if M.escucha(m["puerto"]):
    urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:8765/api/server/{mid}/apagar", data=b"{}", method="POST"), timeout=250).read()
    p("apagado el de la Casa")
if m["estado"] == "vivo":
    cmd = A.comando_server()
else:
    bat = next(os.path.join(d, b) for b in ("start.bat", "iniciar-server.bat", "run.bat") if os.path.exists(os.path.join(d, b)))
    cmd = ["cmd", "/c", bat]
srv = subprocess.Popen(cmd, cwd=d, stdin=subprocess.PIPE, stdout=open(os.path.join(SALIDA, f"{etq}.out"), "w", encoding="utf-8"),
                       stderr=subprocess.STDOUT, text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
def c(t):
    if srv.poll() is None:
        srv.stdin.write(t + "\n"); srv.stdin.flush()
while not M.escucha(m["puerto"]):
    if srv.poll() is not None: p("murio"); sys.exit(1)
    time.sleep(2)
p("escuchando"); open(os.path.join(SALIDA, f"{etq}.listo"), "w").write("1")
t0 = time.time()
while time.time() - t0 < 900:
    txt = open(log, encoding="utf-8", errors="replace").read()
    if all(f"{j} joined the game" in txt for j in jug): break
    time.sleep(3)
p("adentro:", jug)
for j in jug: c(f"gamemode creative {j}")
time.sleep(30)
desde = os.path.getsize(log)
c("scoreboard objectives add diag_cnt dummy")
c("execute store result score #entidades diag_cnt if entity @e")
c("scoreboard players get #entidades diag_cnt")
time.sleep(2)
jcmd = os.path.join(os.path.dirname(cmd[0]) if m["estado"] == "vivo" else r"C:\Program Files\Java\jdk-21\bin", "jcmd.exe")
r = subprocess.run([jcmd, str(M._pid_del_puerto(m["puerto"])), "JFR.start", f"name={etq}", "settings=profile",
                    f"duration={int(minutos*60)}s", f"filename={os.path.join(SALIDA, etq + '.jfr')}"], capture_output=True, text=True)
p("JFR:", (r.stdout or r.stderr).strip()[-90:])
inicio = os.path.getsize(log)
time.sleep(minutos * 60)
todo = open(log, encoding="utf-8", errors="replace").read()
for l in re.findall(r".*#entidades has.*", todo[desde:inicio]): p("entidades:", l[-60:])
ms = [int(v) for v in re.findall(r"Running (\d+)ms or", todo[inicio:])]
p(f"TRABAS en {minutos} min: {len(ms)}, max {max(ms) if ms else 0} ms, >1 s: {sum(v > 1000 for v in ms)} | {ms}")
for j in jug: c(f"gamemode survival {j}")
c("scoreboard objectives remove diag_cnt")
p("modo devuelto; queda prendido, orden por archivo <etiqueta>.orden")
orden = os.path.join(SALIDA, f"{etq}.orden")
while srv.poll() is None:
    if os.path.exists(orden):
        for l in open(orden).read().splitlines():
            if l.strip(): c(l.strip()); p("orden:", l.strip())
        os.remove(orden)
    time.sleep(2)
p("cerrado", srv.returncode)
