"""Dos programas abiertos (docs/16 §5.5; V2): el segundo Minecraft.exe no se abre al lado del primero, le cede el lugar.

Corre una COPIA del Minecraft.exe publicado (mismo SHA-1 que /api/programa, asi no se pone al dia solo en el medio)
en una carpeta temporal, con las ventanas minimizadas:
  U1  el primero abierto, se abre un segundo -> el segundo sale en <= 8 s y el primero sigue vivo
  U2  control positivo: uno solo queda abierto (si el programa reventara al arrancar, U1 pasaria por el motivo equivocado)
  U3  el motivo: otro proceso toma el Mutex 'MinecraftCasa-Lanzador' -> el programa sale (es el Mutex, no otra cosa)
No corre si hay un Minecraft.exe abierto (el de Fran o Male). Uso: python tienda/probar_unico.py (sale 0 si los tres dan bien)
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
PUBLICADO = os.path.join(AQUI, "lanzador", "Minecraft.exe")
MINIMIZADO = 7  # SW_SHOWMINNOACTIVE: minimizada y sin robar el foco


def abiertos():
    o = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Minecraft.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    return [ln for ln in o.splitlines() if ln.startswith('"Minecraft.exe"')]


def abrir(exe):
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = MINIMIZADO
    return subprocess.Popen([exe], cwd=os.path.dirname(exe), startupinfo=si)


def sale_en(p, seg):
    try:
        p.wait(timeout=seg)
        return True
    except subprocess.TimeoutExpired:
        return False


def matar(*ps):
    for p in ps:
        if p and p.poll() is None:
            p.kill()
            p.wait()


def main():
    if abiertos():
        print("[NO CORRE] hay un Minecraft.exe abierto: no se toca el de nadie")
        return 2
    quiero = json.load(urllib.request.urlopen("http://127.0.0.1:8765/api/programa", timeout=5))["sha1"].upper()
    with open(PUBLICADO, "rb") as f:
        tengo = hashlib.sha1(f.read()).hexdigest().upper()
    if tengo != quiero:
        print(f"[NO CORRE] lanzador\\Minecraft.exe ({tengo[:10]}) no es el publicado ({quiero[:10]}): correr compilar.ps1 antes")
        return 2
    r = []
    with tempfile.TemporaryDirectory(prefix="mc-unico-") as d:
        exe = os.path.join(d, "Minecraft.exe")
        shutil.copy2(PUBLICADO, exe)
        p1 = p2 = None
        try:
            p1 = abrir(exe)
            time.sleep(6)
            p2 = abrir(exe)
            salio2 = sale_en(p2, 8)
            vivo1 = p1.poll() is None
            bien = salio2 and vivo1
            print(f"[{'BIEN' if bien else 'MAL'}] U1 dos abiertos: el segundo salio={salio2} (<= 8 s), el primero vivo={vivo1}")
            r.append(bien)
        finally:
            matar(p1, p2)
        time.sleep(2)
        p3 = None
        try:
            p3 = abrir(exe)
            quedo = not sale_en(p3, 8)
            print(f"[{'BIEN' if quedo else 'MAL'}] U2 control, uno solo: queda abierto={quedo}")
            r.append(quedo)
        finally:
            matar(p3)
        time.sleep(2)
        # U3: el Mutex lo toma otro proceso (PowerShell) y lo suelta al terminar
        dueno = subprocess.Popen(["powershell", "-NoProfile", "-Command",
                                  "$m = New-Object System.Threading.Mutex($true, 'MinecraftCasa-Lanzador'); 'TOMADO'; "
                                  "Start-Sleep 20; $m.ReleaseMutex()"], stdout=subprocess.PIPE, text=True)
        p4 = None
        try:
            tomado = dueno.stdout.readline().strip() == "TOMADO"
            p4 = abrir(exe)
            salio4 = sale_en(p4, 8)
            bien = tomado and salio4
            print(f"[{'BIEN' if bien else 'MAL'}] U3 el Mutex tomado por otro proceso (tomado={tomado}): el programa salio={salio4}")
            r.append(bien)
        finally:
            matar(p4, dueno)
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
