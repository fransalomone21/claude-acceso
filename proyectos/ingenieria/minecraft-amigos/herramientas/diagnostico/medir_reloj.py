"""El atraso que siente el jugador, medido con el reloj: dos clientes adentro, uno viaja y el otro queda en la base.

Cada medio segundo le pregunta la hora del juego al server y cronometra la respuesta: lo que tarda en contestar es lo
que tarda en agarrar un item, pegarle a un bicho o mostrarle al otro lo que uno hizo. Si tarda mas de 0,5 s saca la
pila del hilo del server (jstack) y dice QUE estaba haciendo. Corre sobre una COPIA del server (nunca el mundo real).

Uso: python medir_reloj.py <carpeta de la copia> <etiqueta> <viajero> <quieto> "<fase>;<fase>..."
  fase = nombre:segundos            los dos quietos en la base
         nombre:segundos:x0,z0,dx,dz   el viajero arranca en x0,z0 y avanza dx,dz bloques por segundo
         nombre:segundos:x0,z0,dx,dz|x0,z0,dx,dz   viajan los dos a la vez, cada uno por su lado
         ...dz@minecraft:the_nether   ese tramo en otra dimension
Sale: diagnostico/<etiqueta>.reloj.txt (resumen) y <etiqueta>.pilas.txt (una pila por cada traba)."""
import os, re, subprocess, sys, threading, time

copia, etq, viajero, quieto, plan = sys.argv[1:6]
if "copia" not in os.path.basename(os.path.normpath(copia)).lower():
    sys.exit("esta prueba mueve jugadores por terreno nuevo: solo sobre una carpeta que diga 'copia'")
SALIDA = r"C:\Users\frans\MinecraftServer\diagnostico"
JDK = r"C:\Program Files\Java\jdk-21\bin"
nivel = re.search(r"(?m)^level-name=(.+)", open(os.path.join(copia, "server.properties")).read()).group(1).strip()
puerto = re.search(r"(?m)^server-port=(\d+)", open(os.path.join(copia, "server.properties")).read()).group(1)
res = open(os.path.join(SALIDA, etq + ".reloj.txt"), "w", encoding="utf-8")
pilas = open(os.path.join(SALIDA, etq + ".pilas.txt"), "w", encoding="utf-8")


def p(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(map(str, a))
    print(t, flush=True); res.write(t + "\n"); res.flush()


srv = subprocess.Popen(["cmd", "/c", os.path.join(copia, "start.bat")], cwd=copia, stdin=subprocess.PIPE,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                       creationflags=subprocess.CREATE_NO_WINDOW)
lineas, horas, pend = [], [], {"t": None}
candado = threading.Lock()


def c(t):
    with candado:
        srv.stdin.write(t + "\n"); srv.stdin.flush()


def leer():
    crudo = open(os.path.join(SALIDA, etq + ".out"), "w", encoding="utf-8")
    for l in srv.stdout:
        ahora = time.time()
        m = re.search(r"The time is (\d+)", l)
        if m:
            if pend["t"]:
                horas.append((pend["t"], ahora - pend["t"], int(m.group(1)))); pend["t"] = None
            continue
        crudo.write(l); crudo.flush(); lineas.append((ahora, l.rstrip()))


threading.Thread(target=leer, daemon=True).start()


def chunks():
    """Pedazos de mapa guardados en la copia (cabecera de cada region): con esto se sabe si genero terreno de verdad."""
    d = os.path.join(copia, nivel, "region"); n = 0
    for f in os.listdir(d):
        with open(os.path.join(d, f), "rb") as h: b = h.read(4096)
        n += sum(1 for i in range(0, len(b), 4) if any(b[i:i + 4]))
    return n


antes = chunks()


def espera(patron, tope):
    t0 = time.time()
    while time.time() - t0 < tope:
        if any(re.search(patron, l) for _, l in list(lineas)): return True
        if srv.poll() is not None: p("el server murio"); sys.exit(1)
        time.sleep(1)
    return False


t0 = time.time()
if not espera(r"Done \(", 400): sys.exit("no arranco")
p(f"server de la copia escuchando en :{puerto} a los {time.time()-t0:.0f} s")
open(os.path.join(SALIDA, etq + ".listo"), "w").write("1")
for j in (viajero, quieto):
    if not espera(rf"{j} joined the game", 900): p(f"{j} no entro"); c("stop"); sys.exit(1)
    c(f"gamemode creative {j}"); c(f"data get entity {j} Health"); p(j, "adentro")
pid = subprocess.run(["powershell", "-NoProfile", "-Command",
                      f"(Get-NetTCPConnection -LocalPort {puerto} -State Listen)[0].OwningProcess"],
                     capture_output=True, text=True).stdout.strip()
time.sleep(15)
for j in (viajero, quieto):
    if any(re.search(rf"{j} has the following entity data: 0\.0f", l) for _, l in list(lineas)):
        p(f"ROJO: {j} esta muerto en la copia: no viaja ni carga terreno"); c("stop"); sys.exit(1)
c(f"ride {viajero} dismount"); time.sleep(1)
c(f"execute at {viajero} run tp {quieto} ~ ~ ~"); time.sleep(2)
c(f"execute as {viajero} at @s run summon marker ~ ~ ~ {{Tags:[\"reloj_base\"]}}")
c(f"effect give {viajero} slow_falling infinite 0 true")


def sonda():
    while srv.poll() is None:
        if pend["t"] is None:
            pend["t"] = time.time(); c("time query gametime"); ult = 0
        else:
            d = time.time() - pend["t"]
            if d > 0.5 and time.time() - ult > 2:
                ult = time.time()
                try:
                    j = subprocess.run([os.path.join(JDK, "jstack.exe"), pid], capture_output=True, text=True, timeout=30).stdout
                    # el hilo del server y los que generan mapa trabajando (los ociosos estan en awaitWork)
                    b = [x for x in j.split("\n\n") if x.startswith('"Server thread"') or (x.startswith('"Worker-Main') and "awaitWork" not in x)]
                    pilas.write(f"=== {time.strftime('%H:%M:%S')} trabado hace {d:.1f} s\n" + "\n\n".join(b) + "\n\n"); pilas.flush()
                except Exception as e:
                    pilas.write(f"jstack: {e}\n")
        time.sleep(0.25)


threading.Thread(target=sonda, daemon=True).start()
for fase in plan.split(";"):
    pasos = 0; f = fase.split(":", 2); seg = float(f[1]); ini = time.time()
    if len(f) > 2:
        viajes = [[j] + list(map(float, t.split("@")[0].split(","))) + [(t.split("@") + ["minecraft:overworld"])[1]]
                  for j, t in zip((viajero, quieto), f[2].split("|"))]
        while time.time() - ini < seg:
            for j, x, z, dx, dz, dim in viajes: c(f"execute in {dim} run tp {j} {x:.0f} 170 {z:.0f}")
            time.sleep(1); pasos += len(viajes)
            for v in viajes:
                j, x, z, dx, dz, dim = v
                c(f"execute in {dim} positioned {x:.0f} 170 {z:.0f} if entity @a[name={j},distance=..40] if loaded {x:.0f} 170 {z:.0f} run say RELOJ-LLEGO")
                v[1] += dx; v[2] += dz
    else:
        c(f"execute at @e[tag=reloj_base,limit=1] run tp {viajero} ~ ~ ~"); c(f"execute at @e[tag=reloj_base,limit=1] run tp {quieto} ~ ~ ~"); time.sleep(seg)
    fin = time.time()
    while pend["t"] and pend["t"] < fin and srv.poll() is None and time.time() - fin < 120: time.sleep(0.2)
    h = [x for x in horas if ini <= x[0] <= fin]
    lat = sorted(x[1] for x in h) or [0]
    tps = (h[-1][2] - h[0][2]) / max(0.1, (h[-1][0] + h[-1][1]) - (h[0][0] + h[0][1])) if len(h) > 1 else 0
    ku = [int(m.group(1)) for t, l in list(lineas) if ini <= t <= time.time() for m in [re.search(r"Running (\d+)ms or", l)] if m]
    p(f"FASE {f[0]} ({seg:.0f} s): {tps:.1f} TPS | respuesta mediana {lat[len(lat)//2]*1000:.0f} ms, 95% {lat[int(len(lat)*.95)]*1000:.0f} ms, "
      f"peor {lat[-1]*1000:.0f} ms | trabas >0,5 s: {sum(v>.5 for v in lat)}, >2 s: {sum(v>2 for v in lat)} | avisos del server {ku}")
    if pasos:
        lleg = sum(1 for t, l in list(lineas) if ini <= t and "RELOJ-LLEGO" in l)
        p(f"   viajo: {lleg} de {pasos} pasos con el jugador ahi y el terreno cargado" + ("" if lleg > pasos * .5 else "  <- ROJO: esta fase no midio el viaje"))
    c("spark ping")
time.sleep(3)
for t, l in lineas[-25:]:
    if "ping" in l.lower() or re.search(r"\[⚡\]|ms", l): p("  ", l[-150:])
c("stop")
try: srv.wait(180)
except subprocess.TimeoutExpired: p("no cerro en 180 s"); subprocess.run(["taskkill", "/PID", pid, "/F"])
p(f"mapa generado en la prueba: {chunks() - antes} pedazos")
p("copia cerrada")
