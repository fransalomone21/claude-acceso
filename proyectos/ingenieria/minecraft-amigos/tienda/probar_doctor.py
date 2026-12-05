"""El Doctor v1 contra fallas reales (docs/16 §5.5: 'server que no arranca / cliente que revienta: el Doctor nombra el mod').

  D1  server que no arranco: tienda\\prueba\\ultimo-fallo.log (Cataclysm sin LionfishAPI, 2026-11-30) -> 'cataclysm', motivo con lionfishapi
  D2  cliente que revento: la linea real del choque Cosmicore + Galosphere (probar-barreras-2026-11-30-b.log, S8)
      contra los jars del cache -> el jar de Cosmicore, y ningun otro
  D3  control: un log sano (server-conejito\\logs\\latest.log, con 'Done') -> nada que nombrar
  D4  el cliente por HTTP (POST /api/doctor/apretundo, la Casa viva): la misma forma de D2 con una clase real del jar de
      Galosphere, que ese mundo trae -> el jar de Galosphere
  D5  D2 tal cual contra apretundo, que no trae Cosmicore -> nada (busca en los jars del mundo, no en todo el cache)
  D6  un mundo que no existe -> 404 con 'no pudo leer'
Uso: python tienda/probar_doctor.py  (sale 0 si los seis dan lo esperado; D4-D6 piden la Casa con este codigo)
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import doctor  # noqa: E402

T = r"C:\Users\frans\MinecraftServer\tienda"


def post(mid, texto):
    q = urllib.request.Request(f"http://127.0.0.1:8765/api/doctor/{mid}", data=texto.encode("utf-8"), method="POST",
                               headers={"Content-Type": "text/plain; charset=utf-8"})
    try:
        with urllib.request.urlopen(q, timeout=30) as s:
            return s.status, json.load(s)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def caso(nombre, dx, bien, seg):
    print(f"[{'BIEN' if bien else 'MAL'}] {nombre} ({seg:.1f} s): " + ("; ".join(f"{m}: {x[:110]}" for m, x in dx) or "nada"))
    return bien


def main():
    r = []
    t0 = time.time()
    dx = doctor.diagnosticar(doctor.leer(os.path.join(T, "prueba", "ultimo-fallo.log")))
    r.append(caso("D1 server sin arrancar (Cataclysm)", dx, bool(dx) and dx[0][0] == "cataclysm" and "lionfishapi" in dx[0][1], time.time() - t0))
    linea = next(l for l in doctor.leer(os.path.join(T, "probar-barreras-2026-11-30-b.log")).splitlines() if "java.lang.ClassCastException" in l)
    exc = re.search(r"java\.lang\.ClassCastException[^\"']*", linea).group(0)   # lo que el banco guardo del debug.log real
    texto = ("[05:01:22] [Render thread/ERROR] [ne.ne.bu.EventBus/EVENTBUS]: Caught exception during event "
             "net.neoforged.neoforge.client.event.EntityRenderersEvent$AddLayers\n" + exc + "\n")
    t0 = time.time()
    dx = doctor.diagnosticar(texto, os.path.join(T, "cache"))
    jars = [m for m, _ in dx]
    r.append(caso("D2 cliente que revento (Cosmicore + Galosphere)", dx, jars == ["cosmicore-1.0.0.jar"], time.time() - t0))
    t0 = time.time()
    dx = doctor.diagnosticar(doctor.leer(os.path.join(T, "server-conejito", "logs", "latest.log")),
                             os.path.join(T, "server-conejito", "mods"))
    r.append(caso("D3 control: log sano", dx, dx == [], time.time() - t0))
    # el cliente que revienta, cruzando HTTP como lo manda Minecraft.exe (POST /api/doctor/<mundo>, la Casa viva)
    pack = json.load(open(os.path.join(T, "publicado", "mundo-apretundo.json"), encoding="utf-8"))
    galo = next(e["archivo"] for e in pack["mods"] if e["archivo"].lower().startswith("galosphere"))
    with zipfile.ZipFile(os.path.join(T, "cache", galo)) as z:
        cls = next(n[:-6].replace("/", ".") for n in z.namelist()
                   if n.endswith(".class") and n.count("/") >= 4 and "$" not in n and not n.startswith(("net/minecraft", "META-INF")))
    t0 = time.time()
    code, j = post("apretundo", texto.replace(exc, f"java.lang.ClassCastException: class {cls} cannot be cast to class "
                                                  "net.minecraft.client.model.EntityModel"))
    dx = [(d["mod"], d["motivo"]) for d in j.get("diagnostico", [])]
    r.append(caso(f"D4 POST apretundo, una clase de Galosphere ({cls.rsplit('.', 1)[-1]})", dx,
                  code == 200 and [m for m, _ in dx] == [galo] and j["resumen"].startswith("el mod " + galo), time.time() - t0))
    t0 = time.time()
    code, j = post("apretundo", texto)
    dx = [(d["mod"], d["motivo"]) for d in j.get("diagnostico", [])]
    r.append(caso("D5 POST apretundo, el choque de Cosmicore (que ese mundo no trae): no culpa a nadie", dx,
                  code == 200 and dx == [], time.time() - t0))
    code, j = post("no-existe", texto)
    r.append(caso(f"D6 POST a un mundo que no existe: {code}", [], code == 404 and "no pudo leer" in j.get("resumen", ""), 0))
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
