"""El Doctor v1 contra fallas reales (docs/16 §5.5: 'server que no arranca / cliente que revienta: el Doctor nombra el mod').

  D1  server que no arranco: tienda\\prueba\\ultimo-fallo.log (Cataclysm sin LionfishAPI, 2026-11-30) -> 'cataclysm', motivo con lionfishapi
  D2  cliente que revento: la linea real del choque Cosmicore + Galosphere (probar-barreras-2026-11-30-b.log, S8)
      contra los jars del cache -> el jar de Cosmicore, y ningun otro
  D3  control: un log sano (server-conejito\\logs\\latest.log, con 'Done') -> nada que nombrar
Uso: python tienda/probar_doctor.py  (sale 0 si los tres dan lo esperado)
"""
import os
import re
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import doctor  # noqa: E402

T = r"C:\Users\frans\MinecraftServer\tienda"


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
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
