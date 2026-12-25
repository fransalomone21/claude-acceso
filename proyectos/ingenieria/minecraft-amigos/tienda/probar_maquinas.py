"""La pestana Maquinas desde la ventana de verdad (docs/28 §7, docs/30 §4; L1-75, L1-76, L1-77, L1-61), contra una Casa de juguete, y la ventana
nueva contra la Casa de antes: el caso de la PC sin actualizar, con la notebook apagada (L1-58).

  python tienda/turno.py python tienda/probar_maquinas.py [carpeta para las fotos]
Abre tres ventanas de prueba, una atras de otra (unos 2 minutos). No toca la Casa viva ni a conejito.
"""
import io, json, os, shutil, subprocess, sys, tempfile, time, urllib.request, zipfile

import capturar as V
import probar_app as P

AQUI = os.path.dirname(os.path.abspath(__file__))
FOTOS = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="mc-maquinas-")
VIEJA = "a5b26ca3"   # el codigo que corre la Casa de la PC hasta que se reinicie con la notebook prendida
malos = []


def caso(n, bien, que=""):
    print(f"[{'BIEN' if bien else 'MAL'}] {n}" + (f": {que}" if que else ""), flush=True)
    if not bien:
        malos.append(n.split()[0])


def codigo_viejo(d):
    z = subprocess.run(["git", "archive", "--format=zip", VIEJA, "tienda"], cwd=os.path.dirname(AQUI), capture_output=True, check=True).stdout
    zipfile.ZipFile(io.BytesIO(z)).extractall(d)
    return os.path.join(d, "tienda")


def con_casa(codigo, hacer):
    d = tempfile.mkdtemp(prefix="mc-app-")
    P.juguete(d)
    c = P.prender_casa(d, codigo)
    try:
        hacer(d)
    finally:
        c.kill(); c.wait(); shutil.rmtree(d, ignore_errors=True)


TEXTO = "document.querySelector('#aca').innerText"


def duenio(d):
    with V.Ventana(quien="fran") as v:
        v.ir("maquinas"); v.esperar("!!document.querySelector('.renglon')")
        t = v.js(TEXTO)
        caso("Q1 cada chequeo con su frase, sin «Casa» ni «Prism» salvo en Cuentas", v.js("document.querySelectorAll('.renglon .punto').length") >= 8 and "Casa" not in t and t.count("Prism") == 1, t[:400].replace("\n", " | "))
        v.foto(os.path.join(FOTOS, "maquinas-esta.png"))
        v.js("document.querySelector('#avisos').click()"); time.sleep(1.5)
        ini = open(os.path.join(v.d, "lanzador.ini"), encoding="utf-8").read().splitlines()
        caso("Q2 apagar los avisos queda guardado en esta compu", ini[4] == "no", str(ini))
        v.seccion("compus"); caso("Q3 las compus: ésta aparece, abierta, con lo que le falta", v.esperar("!!document.querySelector('.renglon')", 12) and os.environ["COMPUTERNAME"].lower() in v.js(TEXTO).lower(), v.js(TEXTO)[-200:].replace("\n", " | "))
        v.foto(os.path.join(FOTOS, "maquinas-compus.png"))
        v.seccion("otra"); v.js("document.querySelector('#armar').click()")
        listo = v.esperar("!!document.querySelector('.direccion')", 120)
        url = v.js("document.querySelector('.direccion')?.textContent") or ""
        camino = "/bajar/" + url.rsplit("/", 1)[-1]
        b = urllib.request.urlopen(f"http://127.0.0.1:{P.PUERTO}{camino}", timeout=120).read() if listo else b""
        n = zipfile.ZipFile(io.BytesIO(b)).namelist() if b else []
        caso("Q4 armar el paquete: se baja de esa dirección, con la app, Prism, Java y el instalador, sin mundos", {"Minecraft-casa/" + x for x in ("Minecraft.exe", "PrismLauncher-9.4.zip", "INSTALAR.bat", "instalar-casa.ps1", "casa-red.txt", "red-zerotier.txt", "java/java-runtime-delta/bin/javaw.exe")} <= set(n) and not any("instancias" in x for x in n), f"{len(b) // 1000000} MB, {len(n)} archivos")
        v.foto(os.path.join(FOTOS, "maquinas-otra.png"))
        caso("Q5 una dirección inventada no baja nada", P.pedir("/bajar/zzzzz")[0] == 404)
        v.seccion("donde"); caso("Q6 dónde se abre: dice dónde está", "Ahora" in v.js(TEXTO), v.js(TEXTO)[:200].replace("\n", " | "))
    with V.Ventana(quien="male") as v:
        v.ir("maquinas"); v.esperar("!!document.querySelector('.renglon')")
        ss = v.js("[...document.querySelectorAll('#indice button')].map(b => b.dataset.s).join()")
        caso("Q7 el que no es dueño ve sólo esta compu y dónde está el mundo", ss == "esta,donde", ss)
        r = P.pedir("/api/app/conejito/paquete", {"quien": "male"}); g = P.pedir("/api/app/conejito/maquinas?quien=male")[1]
        caso("Q8 y la Casa le niega el paquete y las otras compus", r[0] == 403 and P.pedir("/api/app/conejito/paquete?quien=male")[0] == 403 and g["compus"] is None, r[1].get("motivo"))


def vieja(d):
    import probar_jugar as J
    real = V.Ventana._listo
    V.Ventana._listo = lambda s, cual, tope=60: None   # esa Casa no tiene las paginas: no hay nada que esperar adentro
    try:
        with V.Ventana(quien="male") as v:
            t0 = time.time()
            while time.time() - t0 < 40 and not any("Apagado" in x or "Prendido" in x for x in (v.textos() if v.h() else [])):
                time.sleep(0.5)
            time.sleep(3)
            b = next((x for x in J.hijos(v.h()) if J.texto(x) == "JUGAR"), None)
            caso("Q9 con la Casa de antes, la mitad de Jugar anda: el mundo, su estado y JUGAR habilitado", any("conejito" in x for x in v.textos()) and b and J.u.IsWindowEnabled(b), " | ".join(v.textos())[-300:])
            t = v.js("document.body.innerText")
            caso("Q10 y donde va la página dice por qué no está, en vez de un error", "Podés jugar igual" in t and "404" not in t, t.replace("\n", " | "))
            v.foto(os.path.join(FOTOS, "casa-vieja-jugar.png"))
            v.boton("Mundo"); time.sleep(3)
            caso("Q11 las otras pestañas también", "Mundo se ve con la notebook prendida" in v.js("document.body.innerText"), v.js("document.body.innerText").replace("\n", " | "))
    finally:
        V.Ventana._listo = real


def main():
    os.makedirs(FOTOS, exist_ok=True)
    if not P.libre(P.PUERTO):
        sys.exit(f":{P.PUERTO} ocupado: esperá que termine la otra prueba")
    con_casa(AQUI, duenio)
    t = tempfile.mkdtemp(prefix="mc-vieja-")
    con_casa(codigo_viejo(t), vieja)
    shutil.rmtree(t, ignore_errors=True)
    print(f"fotos en {FOTOS}")
    print("TODO BIEN" if not malos else f"{len(malos)} MAL: {', '.join(malos)}")
    sys.exit(1 if malos else 0)


if __name__ == "__main__":
    main()
