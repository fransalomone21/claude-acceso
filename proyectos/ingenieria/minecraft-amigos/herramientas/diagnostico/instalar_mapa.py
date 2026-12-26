"""Pone en el mundo real el mapa que genero pregenerar_todo.py en la copia. Frena si el server esta prendido, si alguien jugo
el mundo real despues de sacar la copia (se perderia lo jugado) o si en la copia entraron jugadores de prueba.
Antes respalda (L1-38: se vuelve con 'volver al de ayer'); lo reemplazado queda en el respaldo.
Con --mundo-nuevo pone un mundo de cero (pregenerar_todo.py --nuevo): exige que en la copia no haya entrado nadie; el mundo
que estaba pasa entero al respaldo, sin borrarse.
Uso: python instalar_mapa.py <mundo> [--solo-chequear] [--mundo-nuevo] [--nombre <carpeta de la copia>]"""
import filecmp, json, os, shutil, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "tienda"))
import mundos as M

m = M.uno(sys.argv[1]); real = os.path.join(M.carpeta(m), m["nivel"])
copia = os.path.join(r"C:\Users\frans\MinecraftServer\diagnostico", sys.argv[sys.argv.index("--nombre") + 1] if "--nombre" in sys.argv else f"{m['id']}-copia", m["nivel"])
nuevo_mundo = "--mundo-nuevo" in sys.argv
if M.escucha(m["puerto"]) or M.escucha(m["puerto"] + 12): sys.exit("ROJO: hay un server prendido (el real o la copia)")
jug = lambda d: {f: os.path.join(d, "playerdata", f) for f in (os.listdir(os.path.join(d, "playerdata")) if os.path.isdir(os.path.join(d, "playerdata")) else []) if f.endswith(".dat")}
a, b = jug(real), jug(copia)
if nuevo_mundo:
    if b: sys.exit("ROJO: en la copia entro alguien: no es un mundo nuevo")
elif set(a) != set(b) or any(not filecmp.cmp(a[f], b[f], shallow=False) for f in a):
    sys.exit("ROJO: los personajes del mundo real y de la copia no son iguales: alguien jugo en uno de los dos")


def contar(d):
    return sum(len(f) for r, _, f in os.walk(d) if os.path.basename(r) == "region"), \
           sum(os.path.getsize(os.path.join(r, x)) for r, _, f in os.walk(d) for x in f) // 2**20


print("mundo real: %d regiones, %d MB | copia: %d regiones, %d MB" % (*contar(real), *contar(copia)))
if not nuevo_mundo and contar(copia)[0] <= contar(real)[0]: sys.exit("ROJO: la copia no tiene mas mapa que el mundo real")
if "--solo-chequear" in sys.argv: sys.exit()
if not nuevo_mundo: M.respaldar(m)
nuevo = real + ".nuevo"
shutil.copytree(copia, nuevo, ignore=shutil.ignore_patterns("session.lock"))
if contar(nuevo) != contar(copia): shutil.rmtree(nuevo); sys.exit("ROJO: la copia quedo incompleta; el mundo real no se toco")
if nuevo_mundo:   # mismo formato que mundos.respaldar: 'volver al de ayer' lo encuentra
    dst = os.path.join(M.RESPALDOS, m["id"], time.strftime("%Y%m%d-%H%M%S")); os.makedirs(dst)
    shutil.copy2(M.lista_de(m["id"]), os.path.join(dst, "lista.json")); os.rename(real, os.path.join(dst, "mundo"))
    json.dump({"mundo": m["id"], "fecha": os.path.basename(dst), "en_caliente": False, "tipo": "cambio"}, open(os.path.join(dst, "respaldo.json"), "w"))
    print("el mundo anterior quedo en", dst)
else: shutil.rmtree(real)
os.rename(nuevo, real)
print("instalado: %d regiones, %d MB" % contar(real))
