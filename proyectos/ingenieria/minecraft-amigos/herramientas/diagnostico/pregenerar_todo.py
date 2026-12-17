"""Genera de antemano el mapa de un mundo vivo en todas sus dimensiones, sobre una COPIA y con C2ME puesto solo para esto
(2,9 veces mas rapido, medido 2026-12-17). No toca el mundo real: despues se instala con instalar_mapa.py.
Uso: python pregenerar_todo.py <mundo> <x> <z> dimension=radio [dimension=radio ...]
     (x, z = el centro, el punto de aparicion; en el Nether se divide por 8)"""
import os, re, subprocess, sys, time
import ensayo_dos as E

mundo, cx, cz = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
dims = [a.split("=") for a in sys.argv[4:]]
if E.py("preparar_copia.py", mundo, "chunky==1.4.23", E.C2ME, "--rehacer").returncode: sys.exit(1)
copia = os.path.join(E.DIAG, f"{mundo}-copia")
out = open(os.path.join(E.DIAG, f"{mundo}-pregen.out"), "w", encoding="utf-8")
srv = subprocess.Popen(["cmd", "/c", os.path.join(copia, "start.bat")], cwd=copia, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=subprocess.CREATE_NO_WINDOW)


def c(t): srv.stdin.write(t + "\n"); srv.stdin.flush()


def hasta(pat, mostrar=False):
    ult = time.time()
    for l in srv.stdout:
        out.write(l); out.flush()
        if re.search(pat, l): return l
        m = re.search(r"Processed: (\d+) chunks \(([\d.]+)%\).*", l)
        if mostrar and m and time.time() - ult > 120: print("   ", m.group(0)[:110], flush=True); ult = time.time()
    return None


if not hasta(r"Done \("): sys.exit("no arranco")
mal = []
for d, r in dims:
    x, z = (cx // 8, cz // 8) if d.endswith("the_nether") else (cx, cz)
    t = time.time()
    for o in (f"chunky world {d}", "chunky shape square", f"chunky center {x} {z}", f"chunky radius {r}", "chunky start"): c(o); time.sleep(.5)
    l = hasta(rf"Task finished for {d}|Unrecognized world|crash report", True)
    ok = bool(l and "finished" in l)
    print(f"{d}: radio {r} {'listo' if ok else 'ROJO: ' + str(l)} en {(time.time()-t)/60:.1f} min", flush=True)
    if not ok: mal.append(d)
    if srv.poll() is not None or l is None: break
time.sleep(5); c("save-all flush"); time.sleep(10); c("stop"); hasta(r"(?!)"); srv.wait(300)
print("cerrado", srv.returncode, "| dimensiones con problema:", mal or "ninguna")
sys.exit(bool(mal))
