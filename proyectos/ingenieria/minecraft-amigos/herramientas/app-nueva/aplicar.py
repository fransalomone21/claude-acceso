"""Pone la app nueva (docs/28) en tienda/: los .py nuevos, los cambios en los que ya estan, la ventana y el compilador. Se corre UNA vez, desde
cualquier lado, con la Casa desocupada. Cada cambio exige encontrar su texto una sola vez: si algo cambio en
el medio, corta sin escribir nada. No compila en tienda/lanzador (eso publica) ni reinicia la Casa.

  python herramientas/app-nueva/aplicar.py [carpeta de una copia de tienda/, para ensayar]
"""
import json, os, shutil, subprocess, sys, time, urllib.request
N = os.path.dirname(os.path.abspath(__file__)) + "/"
ENSAYO = len(sys.argv) > 1
T = (sys.argv[1].rstrip("/\\") if ENSAYO else os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(N))), "tienda")) + "/"
if not ENSAYO and json.load(urllib.request.urlopen("http://127.0.0.1:8765/api/estado", timeout=10))["ocupado"]:
    sys.exit("la Casa esta ocupada")


def cambiar(f, pares):
    t = open(T + f, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    for a, b in pares:
        assert t.count(a) == 1, (f, t.count(a), a[:90])
        t = t.replace(a, b)
    compile(t, f, "exec")
    return f, t.replace("\n", nl)


listo = [
    cambiar("reglas.py", [
        ('import json, os, re, uuid\n', 'import json, os, re, time, uuid\n'),
        ('for n in dict.fromkeys(conocidos + ops)]}', 'for n in dict.fromkeys(conocidos + ops + (M.jugadores(m) if prendido else []))]}'),   # el que entra por primera vez
        ('          "view-distance": (range(4, 17), None)}', '          "view-distance": (range(4, 17), None),\n          "simulation-distance": (range(4, 13), None)}'),
        ('"max-players": "8", "view-distance": "10"}', '"max-players": "8", "view-distance": "10", "simulation-distance": "6"}'),
        ('    if "reglas" in p:\n        return poner(mid, p["reglas"], log)\n', '    if "opciones" in p or "monstruos" in p:\n        return guardar(mid, p.get("opciones"), p.get("monstruos"), log)\n    if "reglas" in p:\n        return poner(mid, p["reglas"], log)\n'),
    ]),
    cambiar("mundos.py", [
        ('def respaldar(m, log=print, tipo="cambio"):', 'def respaldar(m, log=print, tipo="cambio", nombre=None):'),
        ('"forzado": "forzado-", "partido": "partido-"}.get(tipo, "")', '"forzado": "forzado-", "partido": "partido-", "mano": "mano-"}.get(tipo, "")'),
        ('    json.dump({"mundo": m["id"], "fecha": stamp, "en_caliente": caliente, "tipo": tipo},\n              open(os.path.join(dst, "respaldo.json"), "w"))\n',
         '    with open(os.path.join(dst, "respaldo.json"), "w", encoding="utf-8") as f:   # combo y cartas: volver tambien vuelve lo elegido en Mods\n'
         '        json.dump({"mundo": m["id"], "fecha": stamp, "en_caliente": caliente, "tipo": tipo, "nombre": nombre, "combo": m.get("combo"), "cartas": m.get("cartas", [])}, f, ensure_ascii=False)\n'),
        ('if not x.startswith(("diario-", "forzado-", "partido-"))) if', 'if not x.startswith(("diario-", "forzado-", "partido-", "mano-"))) if'),
        ('def respaldo_diario(m, log=print):\n    """E2: con el server prendido, guarda en el momento (save-off, save-all flush), copia y vuelve a save-on; deja los\n    ultimos DIARIOS_QUE_QUEDAN. Si no puede escribir en la consola, copia igual (en caliente)."""\n',
         'def respaldar_quieto(m, tipo, log=print, nombre=None):\n    """Con el server prendido, guarda en el momento (save-off, save-all flush), copia y vuelve a save-on. Si no puede escribir en\n    la consola, o el server esta apagado, copia igual."""\n'),
        ('        dst = respaldar(m, log, tipo="diario")\n    finally:\n        if pudo:   # si se apago el autoguardado, vuelve SIEMPRE\n            consola(m["id"], "save-on")\n',
         '        return respaldar(m, log, tipo=tipo, nombre=nombre)\n    finally:\n        if pudo:   # si se apago el autoguardado, vuelve SIEMPRE\n            consola(m["id"], "save-on")\n\n\n'
         'def respaldo_diario(m, log=print):\n    """E2: el del dia; deja los ultimos DIARIOS_QUE_QUEDAN."""\n    dst = respaldar_quieto(m, "diario", log)\n'),
        ('def volver(mid, log=print):\n    """Deja la lista y el mundo como estaban antes del ultimo cambio de mods. Lo de ahora se aparta, no se borra.\n',
         'def volver(mid, log=print, cual=None):\n    """Deja la lista y el mundo como estaban antes del ultimo cambio de mods, o como en la copia \'cual\' (el nombre de su carpeta; la\n    copia elegida queda donde estaba). Lo de ahora se aparta, no se borra.\n'),
        ('        return _volver(mid, log)\n', '        return _volver(mid, log, cual)\n'),
        ('def _volver(mid, log):\n', 'def _volver(mid, log, cual=None):\n'),
        ('    rs = [r for r in respaldos(mid) if os.path.exists(os.path.join(r, "lista.json"))]\n', '    rs = [r for r in ([os.path.join(RESPALDOS, mid, cual)] if cual else respaldos(mid)) if os.path.exists(os.path.join(r, "lista.json"))]\n'),
        ('    os.replace(r, os.path.join(aparte, "respaldo-usado"))   # el respaldo usado sale de la pila: el siguiente es el anterior\n',
         '    try:\n        era = json.load(open(os.path.join(r, "respaldo.json"), encoding="utf-8"))\n    except (OSError, ValueError):\n        era = {}\n'
         '    m = {k: v for k, v in uno(mid).items() if k != "pendientes"}   # lo que esperaba al server era para el mundo de antes\n'
         '    actualizar(dict(m, combo=era.get("combo"), cartas=era["cartas"]) if "cartas" in era else m)\n'
         '    if not cual:\n        os.replace(r, os.path.join(aparte, "respaldo-usado"))   # el respaldo usado sale de la pila: el siguiente es el anterior\n'),
        ('            log(f"{m[\'nombre\']} escuchando en :{m[\'puerto\']} ({time.time() - t0:.0f} s)")\n',
         '            log(f"{m[\'nombre\']} escuchando en :{m[\'puerto\']} ({time.time() - t0:.0f} s)")\n            import reglas, threading\n            threading.Thread(target=reglas.al_prender, args=(mid, log), daemon=True).start()\n'),
    ]),
    cambiar("tienda.py", [
        ('  -- S3 (Minecraft.exe) --\n', '  /api/app/<id>/<que>                                          lo que piden las cinco pestanas (app.py, docs/28)\n  -- S3 (Minecraft.exe) --\n'),
        ('    def _relevo_get(self):\n', '''    def end_headers(self):
        if not self.path.startswith(("/api/", "/pack/", "/programa/", "/casa/")):   # las paginas: la ventana nunca muestra una vieja
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _app(self, metodo):
        """/api/app/<mundo>/<que> (app.py). 403: lo pide alguien que no es dueno."""
        import app
        ruta, q = app.consulta(self.path)
        m = re.match(r"^/api/app/([a-z0-9-]+)/([a-z-]+)$", ruta)
        log = []
        try:
            if not m:
                raise M.Error("no existe")
            if metodo == "GET" and m.group(2) == "foto":
                with open(app.foto(M.uno(m.group(1)), q.get("id")), "rb") as f:
                    b = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(b)))
                self.send_header("Cache-Control", "max-age=31536000")
                self.end_headers()
                return self.wfile.write(b)
            if metodo == "GET":
                return self._json(app.get(m.group(1), m.group(2)))
            if "nombre" in q:   # un archivo en el cuerpo
                n = int(self.headers.get("Content-Length") or 0)
                if n > 300_000_000:
                    raise M.Error("ese archivo es demasiado grande")
                r = app.subir(m.group(1), m.group(2), q, self.rfile.read(n))
            else:
                r = app.post(m.group(1), m.group(2), self._cuerpo(), log.append)
            return self._json({"ok": True, "motivo": r, "log": log})
        except Exception as e:   # un error nuestro se dice; no deja la pagina esperando
            code = 403 if type(e).__name__ == "Negado" else 409 if isinstance(e, M.Error) else 500
            if code == 500:
                print(time.strftime("%Y-%m-%d %H:%M:%S ") + f"app {self.path}: {type(e).__name__}: {e}", flush=True)
            return self._json({"ok": False, "motivo": str(e)[:1].upper() + str(e)[1:] if code != 500 else f"Algo falló adentro: {e}", "log": log}, code)

    def _relevo_get(self):
'''),
        ('        if self.path.startswith("/api/mundos"):\n            try:\n                return self._json(dict(M.estado(), casa=R.yo(), casas=R.casas(ips_casa()), programa=programa()["version"]))\n',
         '        if self.path.startswith("/api/app/"):\n            return self._app("GET")\n        if self.path.startswith("/api/mundos"):\n            import app\n            try:\n                avisos = app.latido(app.consulta(self.path)[1])\n                return self._json(dict(M.estado(), casa=R.yo(), casas=R.casas(ips_casa()), programa=programa()["version"], duenios=app.duenios(), avisos=avisos))\n'),
        ('    def do_POST(self):\n', '    def do_POST(self):\n        if self.path.startswith("/api/app/"):\n            return self._app("POST")\n'),
        ('    quiero += [os.path.join("tienda", "web", "index.html"), os.path.join("tienda", "web", "ajustes.html"), os.path.join("tienda", "casa_pc.pyw")]\n',
         '    quiero += [os.path.join("tienda", "web", f) for f in os.listdir(WEB) if f.endswith((".html", ".js", ".css", ".json"))] + [os.path.join("tienda", "casa_pc.pyw")]\n    quiero += [os.path.join("tienda", "datos", "aspectos.json")]\n'),
    ]),
    cambiar("probar_jugar.py", [('    shutil.copytree(os.path.join(AQUI, "iconos"), os.path.join(d, "fuente", "iconos"))\n', '    for x in ("iconos", "web"):\n        shutil.copytree(os.path.join(AQUI, x), os.path.join(d, "fuente", x))\n')]),
    cambiar("probar_actualizar.py", [('    shutil.copytree(os.path.join(AQUI, "iconos"), os.path.join(c, "iconos"))\n', '    for x in ("iconos", "web"):\n        shutil.copytree(os.path.join(AQUI, x), os.path.join(c, x))\n')]),
    cambiar("probar_previo.py", [('    shutil.copytree(os.path.join(AQUI, "iconos"), os.path.join(base, "iconos"))\n', '    for x in ("iconos", "web"):\n        shutil.copytree(os.path.join(AQUI, x), os.path.join(base, x))\n')]),
]
cs = T + "lanzador/Lanzador.cs"
shutil.copy2(cs, cs + ".nuevo")
if subprocess.run([sys.executable, "-X", "utf8", N + "ventana.py", cs + ".nuevo"]).returncode:
    os.remove(cs + ".nuevo"); sys.exit("Lanzador.cs cambio: no escribi nada")
os.replace(cs + ".nuevo", cs)
shutil.copy2(N + "compilar.ps1", T + "lanzador/compilar.ps1")
for f, t in listo:
    if f == "reglas.py":
        t = t.rstrip() + open(N + "reglas_mas.py", encoding="utf-8").read().replace("\n", "\r\n" if "\r\n" in t else "\n")
        compile(t, f, "exec")
    open(T + f, "w", encoding="utf-8", newline="").write(t)
for f in ("app.py", "opciones.py", "probar_app.py"):
    shutil.copy2(N + f, T + f)
print("puesto")
