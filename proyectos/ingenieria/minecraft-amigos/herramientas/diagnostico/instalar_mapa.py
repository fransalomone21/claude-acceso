"""Pone en el mundo real el mapa que genero pregenerar_todo.py en la copia. Frena si el server esta prendido, si alguien jugo
el mundo real despues de sacar la copia (se perderia lo jugado) o si en la copia entraron jugadores de prueba.
Antes respalda (L1-38: se vuelve con 'volver al de ayer'); lo reemplazado queda en el respaldo.
Uso: python instalar_mapa.py <mundo> [--solo-chequear]"""
import filecmp, os, shutil, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "tienda"))
import mundos as M

m = M.uno(sys.argv[1]); real = os.path.join(M.carpeta(m), m["nivel"])
copia = os.path.join(r"C:\Users\frans\MinecraftServer\diagnostico", f"{m['id']}-copia", m["nivel"])
if M.escucha(m["puerto"]) or M.escucha(m["puerto"] + 12): sys.exit("ROJO: hay un server prendido (el real o la copia)")
jug = lambda d: {f: os.path.join(d, "playerdata", f) for f in os.listdir(os.path.join(d, "playerdata")) if f.endswith(".dat")}
a, b = jug(real), jug(copia)
if set(a) != set(b) or any(not filecmp.cmp(a[f], b[f], shallow=False) for f in a):
    sys.exit("ROJO: los personajes del mundo real y de la copia no son iguales: alguien jugo en uno de los dos")


def contar(d):
    return sum(len(f) for r, _, f in os.walk(d) if os.path.basename(r) == "region"), \
           sum(os.path.getsize(os.path.join(r, x)) for r, _, f in os.walk(d) for x in f) // 2**20


print("mundo real: %d regiones, %d MB | copia: %d regiones, %d MB" % (*contar(real), *contar(copia)))
if contar(copia)[0] <= contar(real)[0]: sys.exit("ROJO: la copia no tiene mas mapa que el mundo real")
if "--solo-chequear" in sys.argv: sys.exit()
M.respaldar(m)
nuevo = real + ".nuevo"
shutil.copytree(copia, nuevo, ignore=shutil.ignore_patterns("session.lock"))
if contar(nuevo) != contar(copia): shutil.rmtree(nuevo); sys.exit("ROJO: la copia quedo incompleta; el mundo real no se toco")
shutil.rmtree(real); os.rename(nuevo, real)
print("instalado: %d regiones, %d MB" % contar(real))
