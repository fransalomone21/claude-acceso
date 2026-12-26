"""El mundo que queda prendido por tiempo indefinido (siempre.py; L0-21, L1-16, L1-58), con las dos Casas de juguete de probar_relevo.py.

  E1  el server se cae solo: vuelve
  E2  un corte de luz en la PC (mueren la Casa y el server): al volver, lo prende sin que nadie toque nada
  E3  lo mismo sin internet
  E4  una persona lo apaga desde la otra maquina: queda apagado
  E5  se lo lleva la note: la PC no se lo pelea, ni mientras juegan ni cuando lo apagan
  E6  la copia del dia, vacio: queda en Drive lo jugado y vuelve a prenderse
  R   sin "siempre" en casa.json, E1 y E2 tienen que dar que NO vuelve
Uso: python turno.py python probar_siempre.py
"""
import json, os, subprocess, sys, time

import probar_relevo as P

RAPIDO = {"SIEMPRE_CADA": "1", "SIEMPRE_VACIO_S": "1", "SIEMPRE_TOPE_DRIVE_S": "40"}


def banco(siempre=True, **env):
    for k in ("SIEMPRE_DIARIO_H", "SIEMPRE_SI_O_SI_H"):
        os.environ.pop(k, None)
    os.environ.update(RAPIDO, **env)
    b = P.Banco(nube=True)
    b.matar("pc")
    f = os.path.join(b.raiz("pc"), "casa.json")
    c = json.load(open(f))
    if siempre:
        c["siempre"] = ["juguete"]
    json.dump(c, open(f, "w"))
    b.subir("pc")
    return b


def prendido(b, c="pc", tope=25):
    return P.espera(lambda: b.prendidos() == [c], tope)


def sigue_apagado(b, rato=6):
    return not P.espera(lambda: b.escucha(P.MC["pc"]), rato)


def tirar_server(b):
    """El server muere solo; su Casa sigue."""
    r = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, errors="replace").stdout
    pid = next(l.split()[-1] for l in r.splitlines() if f":{P.MC['pc']} " in l and "LISTEN" in l.upper())
    subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True)
    return P.espera(lambda: not b.escucha(P.MC["pc"]), 5)


def arrancar(b):
    r = b.prender("note", "pc")
    time.sleep(2.5)   # que la vuelta lo vea prendido
    return r


def main():
    b = banco()
    try:
        r = arrancar(b)
        P.caso("E0 la note le pide a la PC que lo prenda", r.get("ok") and b.prendidos() == ["pc"], r.get("motivo", ""), b)
        cayo = tirar_server(b)
        P.caso("E1 el server se cae: vuelve solo", cayo and prendido(b), "", b)
        time.sleep(2.5)
        b.matar("pc")
        abajo = P.espera(lambda: not b.prendidos(), 5)
        b.subir("pc")
        P.caso("E2 corte de luz: al volver lo prende", abajo and prendido(b), "", b)
        time.sleep(2.5)
        b.internet("pc", False)
        b.matar("pc")
        b.subir("pc")
        P.caso("E3 corte de luz y sin internet: igual", prendido(b), "", b)
        b.internet("pc", True)
        time.sleep(2.5)
        r = b.apagar("note")
        quieto = sigue_apagado(b)
        P.caso("E4 lo apaga una persona: queda apagado", r.get("ok") and quieto, r.get("motivo", ""), b)
        if not quieto:
            print(open(os.path.join(b.d, "pc.log"), encoding="utf-8", errors="replace").read()[-1800:])
        r = b.prender("note", "note")
        P.caso("E5a la note se lo lleva: la PC no se lo pelea", r.get("ok") and sigue_apagado(b), r.get("motivo", ""), b)
        r = b.apagar("note")
        P.caso("E5b la note lo apaga: la PC no lo levanta", r.get("ok") and sigue_apagado(b), r.get("motivo", ""), b)
        r = arrancar(b)
        cayo = tirar_server(b)
        P.caso("E5c prendido de nuevo en la PC: lo vuelve a cuidar", r.get("ok") and cayo and prendido(b), r.get("motivo", ""), b)
    finally:
        b.cerrar()
    b = banco(SIEMPRE_SI_O_SI_H="0.0015")   # 5,4 s
    try:
        r = b.prender("note", "pc")
        antes = len(b.historia("pc"))
        guardo = P.espera(lambda: (b.en_nube()[1] or []) and b.en_nube()[0] == "nube", 40)
        P.caso("E6 la copia del dia: queda en Drive y vuelve", r.get("ok") and guardo and P.espera(lambda: len(b.historia("pc")) > antes and b.prendidos() == ["pc"], 40), f"arranques {antes} -> {len(b.historia('pc'))}")
    finally:
        b.cerrar()
    b = banco(siempre=False)
    try:
        arrancar(b)
        tirar_server(b)
        no1 = sigue_apagado(b)
        b.prender("note", "pc")
        time.sleep(1)
        b.matar("pc")
        b.subir("pc")
        P.caso("R sin 'siempre', ni la caida ni el corte lo levantan (rojo esperado)", no1 and sigue_apagado(b))
    finally:
        b.cerrar()
    print("VERDE" if not P.malos else f"ROJO: {', '.join(P.malos)}")
    return 1 if P.malos else 0


if __name__ == "__main__":
    sys.exit(main())
