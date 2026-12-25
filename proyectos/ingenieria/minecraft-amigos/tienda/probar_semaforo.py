"""El semaforo del programa (docs/16 §5.4 y §5.5; V2), por su efecto, en la note y en la PC, sin abrir ventanas.

Compila Lanzador.cs a una copia aparte (no publica) y corre 'Minecraft.exe --semaforo', que escribe semaforo.txt y
sale 0 (sin rojos) o 1 (algun rojo):
  C1  note, control: la cuenta de la note y el primer mundo vivo -> sin rojos, la Casa 'es esta maquina', <= 5 s
  S1  note, nombre con espacio ('Malita :3', lo de V1) -> ROJO 'tiene un espacio'
  S2  note, la Casa apagada -> ROJO 'está apagada' (despues se prende por la tarea mc-casa)
  P1  PC por SSH, con el lanzador.ini real de la PC -> la Casa por ZeroTier, y aprende las IP de casa (casa-red.txt)
Uso: python tienda/probar_semaforo.py  (sale 0 si cada caso da lo esperado)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import banco_noche as B  # noqa: E402  (el SSH y la llave de la PC)

CASA = "http://127.0.0.1:8765"
PC_DIR = r"C:\Games\_scripts\banco\semaforo"


def compilar(d):
    exe = os.path.join(d, "Minecraft.exe")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        os.path.join(AQUI, "lanzador", "compilar.ps1"), "-Salida", exe], capture_output=True, text=True)
    if r.returncode or not os.path.exists(exe):
        raise RuntimeError("no compila: " + (r.stdout + r.stderr)[-600:])
    return exe


def correr(exe, ini):
    d = os.path.dirname(exe)
    with open(os.path.join(d, "lanzador.ini"), "w", encoding="utf-8", newline="") as f:   # sin newline='' el \r\n sale \r\r\n
        f.write("\r\n".join(ini) + "\r\n")
    for f in ("semaforo.txt",):
        if os.path.exists(os.path.join(d, f)):
            os.remove(os.path.join(d, f))
    t0 = time.time()
    rc = subprocess.run([exe, "--semaforo"], timeout=60).returncode
    lineas = open(os.path.join(d, "semaforo.txt"), encoding="utf-8").read().splitlines()
    return rc, lineas, time.time() - t0


def casa_viva():
    try:
        urllib.request.urlopen(CASA + "/api/programa", timeout=3).read()
        return True
    except Exception:
        return False


def caso(nombre, rc, lineas, rc_esperado, debe, seg=None):
    rojos = [x for x in lineas if x.startswith("ROJO")]
    bien = rc == rc_esperado and all(any(p in x for x in lineas) for p in debe) and (seg is None or seg <= 5.5)
    print(f"[{'BIEN' if bien else 'MAL'}] {nombre}: exit {rc}" + (f", {seg:.1f} s" if seg is not None else "") +
          f"; {len(rojos)} rojo(s)")
    for x in lineas:
        print("       " + x)
    return bien


def main():
    r = []
    mundos = json.load(urllib.request.urlopen(CASA + "/api/mundos", timeout=5))["mundos"]
    vivo = next(m["id"] for m in mundos if m.get("estado") == "vivo")
    with tempfile.TemporaryDirectory(prefix="mc-semaforo-") as d:
        exe = compilar(d)
        rc, ls, seg = correr(exe, [vivo, "fran", "normal"])
        r.append(caso("C1 note, control", rc, ls, 0, ["VERDE: Los mundos se manejan desde esta compu", "VERDE: El server te deja entrar como «fran»"], seg))
        rc, ls, _ = correr(exe, [vivo, "Malita :3", "normal"])
        r.append(caso("S1 note, nombre con espacio", rc, ls, 1, ["ROJO: El server no deja entrar a «Malita :3»: tiene un espacio"]))
        rc, ls, _ = correr(exe, ["no-existe", "fran", "normal"])
        r.append(caso("S3 note, lanzador.ini con un mundo que no existe", rc, ls, 0, ["AVISO: El mundo de la última vez («no-existe») ya no está"]))
        rc, ls, _ = correr(exe, ["\x00\x01basura\xff", "", "", "mas"])
        r.append(caso("S4 note, lanzador.ini con basura", rc, ls, rc, ["VERDE: Los mundos se manejan desde esta compu", "GB libres en el disco"]))
        pid = B.M._pid_del_puerto(8765)
        try:
            if pid:
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
                for _ in range(15):
                    if not casa_viva():
                        break
                    time.sleep(1)
            rc, ls, _ = correr(exe, [vivo, "fran", "normal"])
            r.append(caso("S2 note, la Casa apagada", rc, ls, 1, ["ROJO: La parte que maneja los mundos está apagada"]))
        finally:
            subprocess.run(["schtasks", "/Run", "/TN", "mc-casa"], capture_output=True)
            for _ in range(40):
                if casa_viva():
                    break
                time.sleep(1)
            print(f"       la Casa de nuevo prendida por la tarea: {'si' if casa_viva() else 'NO'}")
        # la PC: la copia del exe al lado de una copia de su lanzador.ini real
        prep = (f"New-Item -ItemType Directory -Force '{PC_DIR}' | Out-Null; Remove-Item '{PC_DIR}\\*' -Force -ErrorAction SilentlyContinue;"
                f"Copy-Item 'C:\\Games\\_scripts\\lanzador.ini' '{PC_DIR}\\lanzador.ini' -ErrorAction SilentlyContinue")
        B._ssh(prep, 60)
        s = subprocess.run(["scp", "-q", "-o", "BatchMode=yes", "-i", B.LLAVE, exe, f"{B.PC}:{PC_DIR.replace(chr(92), '/')}/Minecraft.exe"],
                           capture_output=True, text=True, timeout=120)
        if s.returncode:
            print("[MAL] P1 PC: no se pudo copiar el exe: " + s.stderr.strip()[-200:])
            r.append(False)
        else:
            cmd = (f"$p = Start-Process '{PC_DIR}\\Minecraft.exe' -ArgumentList '--semaforo' -Wait -PassThru; 'EXIT:' + $p.ExitCode;"
                   f"Get-Content '{PC_DIR}\\semaforo.txt' -Encoding UTF8; 'RED:' + ((Get-Content '{PC_DIR}\\casa-red.txt' -ErrorAction SilentlyContinue)"
                   " -replace '^(\\d+\\.\\d+\\.\\d+)\\.\\d+$','$1.x' -join ',')")
            o = B._ssh(cmd, 120).stdout.splitlines()
            rc = next((int(x[5:]) for x in o if x.startswith("EXIT:")), -1)
            red = next((x[4:] for x in o if x.startswith("RED:")), "")
            ls = [x for x in o if x.split(":")[0] in ("VERDE", "AVISO", "ROJO", "tiempo")]
            bien = caso("P1 PC (lanzador.ini real)", rc, ls, rc, ["VERDE: Llego a la notebook por ZeroTier"]) and red.startswith("192.168.")
            print(f"       casa-red.txt aprendido en la PC: {red or 'NADA'}")
            r.append(bien)
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
