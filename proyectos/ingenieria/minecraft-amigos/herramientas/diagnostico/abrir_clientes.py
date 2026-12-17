"""Abre y cierra los juegos REALES de la note (fran) y de la PC (por SSH) contra un puerto dado: para medir con jugadores de
verdad sobre una copia. Antes pone al dia la instancia de cada maquina. En la PC no abre nada si ya hay un Minecraft.
Uso: python abrir_clientes.py <mundo> <puerto> [note] [pc] [--cuenta-pc APRETIN1]
     python abrir_clientes.py --cerrar [note] [pc]      (cierra solo lo que abrio este script)"""
import json, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "tienda"))
import cliente as C, mundos as M, operar as O
MARCA = r"C:\Users\frans\MinecraftServer\diagnostico\clientes-abiertos.json"
cuenta_pc = sys.argv[sys.argv.index("--cuenta-pc") + 1] if "--cuenta-pc" in sys.argv else "APRETIN1"
donde = [a for a in sys.argv[1:] if a in ("note", "pc")] or ["note", "pc"]


def ssh(cmd, tope=60):
    r = O._ssh(cmd, tope)
    return [l[4:] for l in r.stdout.splitlines() if l.startswith("RES:")] or [f"sin respuesta ({r.returncode})"]


if "--cerrar" in sys.argv:
    d = json.load(open(MARCA)) if os.path.exists(MARCA) else {}
    if "note" in donde:
        for pid, cmd in C._javas_todos().items():
            if pid not in d.get("note_antes", [pid]) and "nogui" not in cmd:
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True); print("note: cerrado", pid)
        if d.get("prism_nuevo"): subprocess.run(["taskkill", "/IM", "prismlauncher.exe", "/F"], capture_output=True)
    if "pc" in donde and d.get("pc"):
        print("pc:", ssh("Get-Process javaw,prismlauncher -ErrorAction SilentlyContinue | Stop-Process -Force; 'RES:cerrado'"))
    sys.exit()

m = M.uno(sys.argv[1]); puerto = int(sys.argv[2]); inst = m.get("instancia") or m["nombre"]
d = {"note_antes": list(C._javas_todos()), "pc": False,
     "prism_nuevo": "prismlauncher" not in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout}
if "pc" in donde:
    print("pc:", O.pc_al_dia(m), flush=True)
    args = f'--launch "{inst}" --server {O.NOTE_ZT}:{puerto} --profile "{cuenta_pc}"'
    r = ssh(f"""
if (Get-Process javaw -ErrorAction SilentlyContinue) {{ 'RES:ya hay un Minecraft abierto: no abro otro'; return }}
$prism = Join-Path $env:LOCALAPPDATA 'Programs\\PrismLauncher\\prismlauncher.exe'
$s = 'C:\\Games\\_scripts\\diag-abrir.ps1'
[IO.File]::WriteAllText($s, "Start-Process -FilePath '$prism' -ArgumentList '" + {O._ps(args)} + "' -WindowStyle Minimized")
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$s`""
$p = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName 'diag-abrir' -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskName 'diag-abrir'; Start-Sleep 4
Unregister-ScheduledTask -TaskName 'diag-abrir' -Confirm:$false
Remove-Item $s
'RES:abierto'
""")
    d["pc"] = r[-1] == "abierto"; print("pc:", r[-1], flush=True)
if "note" in donde:
    mc = os.path.join(os.environ["APPDATA"], "PrismLauncher", "instances", inst, ".minecraft")
    if os.path.exists(O.NOTE_EXE) and os.path.isdir(mc): subprocess.run([O.NOTE_EXE, "--al-dia", m["id"], mc])
    subprocess.Popen([C.PRISM_EXE, "--launch", inst, "--server", f"127.0.0.1:{puerto}", "--profile", "fran"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("note: abierto", inst, time.strftime("%H:%M:%S"))
json.dump(d, open(MARCA, "w"))
