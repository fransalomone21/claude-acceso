"""Un mundo que queda prendido por tiempo indefinido en esta Casa (Fran, 2026-12-26: «me voy de vacas y debe quedar andando durante
tiempo indefinido ahi»; L0-21, L1-16, L1-58). Lo prende casa.json: "siempre": ["conejito"].

Cada minuto: si el server se cayo, o la maquina reinicio, lo vuelve a prender. Lo que NO hace: pelearse con una persona. Si alguien
lo apaga desde el programa queda apagado, y si se lo lleva la otra maquina tambien; vuelve a cuidarlo cuando alguien lo prende aca.
Que alguien lo quiere prendido vive en relevo\\<mundo>.siempre (sobrevive a un corte de luz).

Una vez por dia, vacio, lo apaga, espera que quede en Drive y lo prende. Drive se actualiza solo con el server apagado (relevo.dejar):
prendido semanas seguidas, la unica copia de lo jugado estaria en el disco de esta maquina.
"""
import contextlib, json, os, threading, time

import mundos as M, relevo as R

CADA = float(os.environ.get("SIEMPRE_CADA", "60"))
DIARIO_H = float(os.environ.get("SIEMPRE_DIARIO_H", "12"))     # a la madrugada (5 a 9), si la copia tiene mas de esto
SI_O_SI_H = float(os.environ.get("SIEMPRE_SI_O_SI_H", "36"))   # a cualquier hora, si tiene mas de esto
VACIO_S = float(os.environ.get("SIEMPRE_VACIO_S", "600"))      # sin nadie todo este rato, para no cortar a quien se reconecta
TOPE_DRIVE_S = float(os.environ.get("SIEMPRE_TOPE_DRIVE_S", "1200"))
# El aviso de memoria (L1-52) pide la del server mas 2 GB. Aca no hay una persona que cierre programas: con menos que eso igual se prende.
# Medido el 2026-12-26 en la PC: conejito con dos adentro ocupa 2,5 GB.
MINIMO_GB = 4

_vacio, _fallos, _no_antes = {}, {}, {}
_apagando, _turno = set(), threading.Lock()   # _turno: mirar si esta prendido y anotarlo es un solo paso


def _ruta(mid):
    return os.path.join(R.DIR, f"{mid}.siempre")


def leer(mid):
    try:
        return json.load(open(_ruta(mid), encoding="utf-8"))
    except (OSError, ValueError):
        return {"prendido": False, "guardado": 0}


def anotar(mid, **cambios):
    e = leer(mid)
    if any(e.get(k) != v for k, v in cambios.items()):
        os.makedirs(R.DIR, exist_ok=True)
        with open(_ruta(mid) + ".tmp", "w", encoding="utf-8") as f:
            json.dump(dict(e, **cambios), f)
        os.replace(_ruta(mid) + ".tmp", _ruta(mid))


def mundos():
    return (R.casa() or {}).get("siempre", [])


@contextlib.contextmanager
def a_mano(mid):
    """Una persona lo apaga desde el programa: queda apagado. Mientras cierra, la vuelta del minuto no lo mira: lo veria prendido
    todavia, lo anotaria de nuevo como querido y lo levantaria (E4 de probar_siempre.py, 2026-12-26)."""
    if mid not in mundos():
        yield
        return
    with _turno:
        _apagando.add(mid)
        anotar(mid, prendido=False)
    try:
        yield
    finally:
        _apagando.discard(mid)


def _toca_guardar(mid, e):
    if M.jugadores(M.uno(mid)):
        _vacio.pop(mid, None)
        return False
    if time.time() - _vacio.setdefault(mid, time.time()) < VACIO_S:
        return False
    horas = (time.time() - e.get("guardado", 0)) / 3600
    return horas > SI_O_SI_H or (horas > DIARIO_H and 5 <= time.localtime().tm_hour < 9)


def _guardar(mid, log):
    log(f"siempre: {mid} vacío: lo apago un momento para que quede en Drive")
    r = M.apagar(mid, log)
    if not r["ok"]:
        return log(f"siempre: {mid} no se apagó: {r['motivo']}")
    R._espera.pop(mid, None)
    R.despertar.set()
    t0, fase = time.time(), None
    while time.time() - t0 < TOPE_DRIVE_S and fase != "guardado":
        time.sleep(min(CADA, 5))
        fase = (R.como_va(mid) or {}).get("fase")
    if fase == "guardado":
        anotar(mid, guardado=time.time())
    else:   # sin internet: se prueba de nuevo en unas horas, no cada diez minutos
        anotar(mid, guardado=time.time() - (SI_O_SI_H - 6) * 3600)
        log(f"siempre: {mid} no llegó a Drive en {TOPE_DRIVE_S / 60:.0f} min ({fase}): lo prendo igual")
    _vacio.pop(mid, None)


def _levantar(mid, log):
    m = M.uno(mid)
    try:
        R.conocer(mid, log)
        r = M.prender(mid, log, forzar=M.libre_gb() >= MINIMO_GB)
    except M.Error as e:   # nunca a ciegas: si no se sabe quien tiene el mundo, se espera
        r = {"ok": False, "motivo": str(e)}
    if r["ok"]:
        _fallos.pop(mid, None)
        return log(f"siempre: {m['nombre']} prendido de nuevo")
    n = _fallos[mid] = _fallos.get(mid, 0) + 1
    _no_antes[mid] = time.time() + min(CADA * 2 ** (n - 1), 900)
    log(f"siempre: no pude prender {m['nombre']} (van {n}): {r['motivo']}")


def vuelta(mid, log):
    if mid not in [m["id"] for m in (M.leer() if os.path.exists(M.REGISTRO) else [])]:
        return
    m, e = M.uno(mid), leer(mid)
    if mid in _apagando:
        return
    if M.escucha(m["puerto"]):
        if not e["prendido"]:   # lo prendio alguien: desde ahora se cuida
            with _turno:
                if mid not in _apagando and M.escucha(m["puerto"]):
                    anotar(mid, prendido=True, guardado=e.get("guardado") or time.time())
        elif _toca_guardar(mid, e):
            _guardar(mid, log)
            _levantar(mid, log)
        return
    _vacio.pop(mid, None)
    if not leer(mid)["prendido"] or mid in _apagando or R.en_uso(m) or time.time() < _no_antes.get(mid, 0):
        return
    if R._vecina_prendida(mid)[0] or R.leer(mid)["para"] not in (R.yo(), R.NUBE):   # se lo llevo la otra maquina
        return anotar(mid, prendido=False)
    log(f"siempre: {m['nombre']} estaba apagado y nadie lo apagó: lo prendo")
    _levantar(mid, log)


def cuidar(log):
    """El hilo de la Casa (tienda.py)."""
    if mundos():
        log(f"siempre: cuido que quede prendido {', '.join(mundos())}")
    while True:
        time.sleep(CADA)
        for mid in mundos():
            try:
                if not R.ocupado():
                    vuelta(mid, log)
            except Exception as x:
                log(f"siempre: {mid}: {x}")
