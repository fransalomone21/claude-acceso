"""El server de un mundo en un solo .zip que se prende solo en otra compu, sin la Casa (Fran, 2026-12-26: que Male lo abra desde su
notebook con la PC apagada). Es una COPIA: no lleva el testigo (docs/25), asi que lo jugado ahi no vuelve solo.

  python armar.py <carpeta del server> <salida.zip> [direccion ...]     las direcciones: donde mirar si ya esta prendido
Exige el server apagado. Relee el zip entero al final.
"""
import os, sys, time, zipfile

ACA = os.path.dirname(os.path.abspath(__file__))
FUERA_DIR = {"logs", "crash-reports", ".mixin.out", "debug"}
FUERA = {"session.lock", "user_jvm_args.txt", "server-prendido-por-la-casa.log", "usercache.json", "banned-ips.json"}
YA_COMPRIMIDO = (".mca", ".jar", ".zip", ".png", ".ogg", ".dat")


def main(origen, salida, otras):
    n = 0
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
        for d, dirs, files in os.walk(origen, followlinks=True):   # libraries es un enlace a la carpeta compartida
            dirs[:] = [x for x in dirs if x not in FUERA_DIR]
            for f in files:
                if f in FUERA:
                    continue
                ruta = os.path.join(d, f)
                z.write(ruta, os.path.relpath(ruta, origen), zipfile.ZIP_STORED if f.endswith(YA_COMPRIMIDO) else None)
                n += 1
        z.write(os.path.join(ACA, "prender.ps1"), "prender.ps1")
        z.write(os.path.join(ACA, "LEEME.txt"), "LEEME.txt")
        z.writestr("Prender conejito.bat", '@echo off\r\ntitle Conejito\r\npowershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0prender.ps1" %*\r\n'
                                           'if errorlevel 1 pause\r\n')
        z.writestr("user_jvm_args.txt", "-Xms1G\n-Xmx4G\n")
        z.writestr("otras-compus.txt", "".join(o + "\r\n" for o in otras))
        z.writestr("FECHA.txt", time.strftime("Copia del %Y-%m-%d %H:%M\r\n"))
    with zipfile.ZipFile(salida) as z:
        mal = z.testzip()
        nombres = set(z.namelist())
    neo = [x for x in nombres if x.startswith("libraries/net/neoforged/neoforge/") and x.endswith("win_args.txt")]
    falta = [x for x in ("server.properties", "eula.txt", "mundo-granja-bichos/level.dat") if x not in nombres]
    if mal or falta or not neo or not any(x.startswith("mods/") for x in nombres):
        sys.exit(f"ROJO: roto {mal}, falta {falta}, neoforge {neo}")
    print(f"VERDE: {n} archivos, {os.path.getsize(salida) / 1e6:.0f} MB, {neo[0]}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
