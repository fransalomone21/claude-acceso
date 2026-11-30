"""Barrera 1 de la compatibilidad: lo que cada jar declara de si mismo, leido antes de arrancar nada (segundos).

  L1-21  dependencias obligatorias con su rango de version (neoforge.mods.toml / mods.toml, fabric.mod.json),
         contando los jars que vienen adentro (jarjar de NeoForge, "jars" de Fabric)
  L1-23  incompatibles declarados: type="incompatible" (NeoForge) y "breaks" (Fabric) bloquean;
         "discouraged" y "conflicts" se avisan
  lado   Fabric "environment" (client / server); NeoForge no lo declara de forma usable (displayTest es otra cosa)

La lectura de cada jar se guarda por SHA-1 en <cache>/indice-jars.json: un jar no cambia, se lee una vez.
"""
import io, json, os, re, threading, zipfile

try:
    import tomllib
except ImportError:   # Python < 3.11
    tomllib = None

# lo que pone el cargador, no un jar
DEL_CARGADOR = {"minecraft", "neoforge", "forge", "java", "javafml", "fml", "fabricloader", "fabric-loader"}
_lock = threading.Lock()


def _version_manifiesto(z):
    try:
        for l in z.read("META-INF/MANIFEST.MF").decode("utf-8", "replace").splitlines():
            if l.startswith("Implementation-Version:"):
                return l.split(":", 1)[1].strip()
    except KeyError:
        pass
    return None


def _leer_zip(z, cargador, prof=0):
    """neoforge: el toml (un jar multi-cargador trae tambien fabric.mod.json, que NeoForge ignora: medido 2026-11-30
    con Continuity, Collective y FallingTree); fabric: solo fabric.mod.json."""
    r = {"da": {}, "deps": [], "choca": [], "entorno": None}
    nombres = set(z.namelist())
    for t in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
        if cargador != "neoforge" or t not in nombres or tomllib is None:
            continue
        texto = z.read(t).decode("utf-8", "replace")
        try:
            d = tomllib.loads(texto)
        except Exception:
            continue
        for m in d.get("mods", []):
            v = str(m.get("version", ""))
            if "${" in v:
                v = _version_manifiesto(z) or ""
            r["da"][m.get("modId")] = v
        for quien, deps in (d.get("dependencies") or {}).items():
            for x in deps if isinstance(deps, list) else []:
                tipo = x.get("type") or ("required" if x.get("mandatory", True) else "optional")
                tipo = str(tipo).lower()
                fila = {"de": quien, "id": x.get("modId"), "rango": str(x.get("versionRange", "") or ""),
                        "lado": str(x.get("side", "BOTH")).upper(), "motivo": x.get("reason", "")}
                if tipo == "required":
                    r["deps"].append(fila)
                elif tipo in ("incompatible", "discouraged"):
                    fila["fuerte"] = tipo == "incompatible"
                    r["choca"].append(fila)
        break
    if "fabric.mod.json" in nombres and cargador == "fabric":
        try:
            d = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"), strict=False)
        except Exception:
            d = {}
        mid = d.get("id")
        r["da"][mid] = str(d.get("version", ""))
        for p in d.get("provides", []) or []:
            r["da"][p] = str(d.get("version", ""))
        r["entorno"] = d.get("environment")
        for k, rango in (d.get("depends") or {}).items():
            r["deps"].append({"de": mid, "id": k, "rango": rango, "lado": "BOTH", "motivo": ""})
        for clave, fuerte in (("breaks", True), ("conflicts", False)):
            for k, rango in (d.get(clave) or {}).items():
                r["choca"].append({"de": mid, "id": k, "rango": rango, "lado": "BOTH", "motivo": clave, "fuerte": fuerte})
    # los jars que vienen adentro dan modIds (y sus dependencias cuentan)
    if prof < 3:
        adentro = [n for n in nombres if n.endswith(".jar") and (n.startswith("META-INF/jarjar/") or n.startswith("META-INF/jars/"))]
        for n in adentro:
            try:
                sub = _leer_zip(zipfile.ZipFile(io.BytesIO(z.read(n))), cargador, prof + 1)
            except Exception:
                continue
            for k, v in sub["da"].items():
                _mayor(r["da"], k, v)
            r["deps"] += sub["deps"]
    return r


def _mayor(da, k, v):
    """El cargador usa la version mas alta de un modId repetido (un jar trae adentro una copia vieja de otro:
    TerraBlender 4.1.0.3 adentro de otro mod tapaba al 4.1.0.8 suelto, 2026-11-30)."""
    if k not in da or _cmp(v, da[k]) > 0:
        da[k] = v


def leer(ruta, cargador="neoforge"):
    try:
        with zipfile.ZipFile(ruta) as z:
            return _leer_zip(z, cargador)
    except Exception as ex:
        return {"da": {}, "deps": [], "choca": [], "entorno": None, "error": str(ex)}


class Indice:
    """sha1 -> lectura del jar, guardado en disco al lado del cache."""

    def __init__(self, cache, cargador="neoforge"):
        self.cargador = cargador
        self.ruta = os.path.join(cache, f"indice-jars-v2-{cargador}.json")   # v2: cambia la lectura, se relee todo
        self.cache = cache
        try:
            self.d = json.load(open(self.ruta, encoding="utf-8"))
        except Exception:
            self.d = {}
        self.cambio = False

    def de(self, e):
        with _lock:
            if e["sha1"] in self.d:
                return self.d[e["sha1"]]
        r = leer(os.path.join(self.cache, e["archivo"]), self.cargador)
        with _lock:
            self.d[e["sha1"]] = r
            self.cambio = True
        return r

    def guardar(self):
        if self.cambio:
            tmp = self.ruta + ".tmp"
            json.dump(self.d, open(tmp, "w", encoding="utf-8"))
            os.replace(tmp, self.ruta)
            self.cambio = False


# ---- versiones y rangos (Maven para NeoForge, semver de Fabric) ----

def _partes(v):
    """'1.21.1-3.9.0+mc' -> (1, 21, 1, 3, 9, 0): solo los numeros, en orden; lo demas no ordena."""
    v = re.split(r"[+]", str(v))[0]
    return tuple(int(x) for x in re.findall(r"\d+", v))


def _cmp(a, b):
    a, b = _partes(a), _partes(b)
    n = max(len(a), len(b))
    a, b = a + (0,) * (n - len(a)), b + (0,) * (n - len(b))
    return (a > b) - (a < b)


def en_rango(version, rango):
    """True / False si se puede decidir; None si el rango o la version no se entienden (no se bloquea por eso)."""
    if isinstance(rango, list):   # Fabric: una lista es "cualquiera de estos"
        res = [en_rango(version, r) for r in rango]
        return True if True in res else (None if None in res else False)
    rango = (rango or "").strip()
    if not version or not _partes(version):
        return None
    if rango in ("", "*", "[0,)", "any"):
        return True
    if rango[0] not in "[(<>=~^" and ("," in rango or ("-" in rango and "-" not in str(version))):
        return None   # ni Maven ni Fabric ('1.20.1,1.21.1'), u otro esquema ('1.21.1-1.5.0-neoforge,)' contra '1.5.10')
    if rango[0] in "[(":   # Maven: [a,b) (a,] [a] ; varias separadas por coma: cualquiera
        for m in re.finditer(r"([\[(])\s*([^,\])]*)\s*(?:,\s*([^\])]*))?\s*([\])])", rango):
            abre, lo, hi, cierra = m.groups()
            if hi is None and "," not in m.group(0):   # [a] exacto
                if _partes(lo) and _cmp(version, lo) == 0:
                    return True
                continue
            ok = True
            if lo:
                c = _cmp(version, lo)
                ok &= c > 0 or (c == 0 and abre == "[")
            if hi:
                c = _cmp(version, hi)
                ok &= c < 0 or (c == 0 and cierra == "]")
            if ok:
                return True
        return False
    # Fabric: separadas por espacios = todas; ">=x", "<x", "~x", "^x", "x.x.x" con x comodin
    res = True
    for pedazo in rango.split():
        m = re.match(r"(>=|<=|>|<|=|~|\^)?(.*)", pedazo)
        op, v = m.group(1) or "", m.group(2).replace(".x", "").replace(".*", "")
        if not _partes(v):
            return None
        c = _cmp(version, v)
        if op == ">=":
            res &= c >= 0
        elif op == ">":
            res &= c > 0
        elif op == "<=":
            res &= c <= 0
        elif op == "<":
            res &= c < 0
        elif op in ("~", "^"):
            base = _partes(v)
            fijo = base[:2] if op == "~" else base[:1]
            res &= c >= 0 and _partes(version)[:len(fijo)] == fijo
        else:   # exacto, o prefijo con comodin
            res &= _partes(version)[:len(_partes(v))] == _partes(v)
    return res


def revisar(es, indice, cargador):
    """Mira la seleccion entera. Devuelve dict:
      faltan       [(archivo, modId que da el jar, modId pedido, rango)]   -- L1-21
      fuera_rango  [(archivo, pedido, rango, version presente)]           -- L1-21
      incompatibles [(archivo, modId, otro, rango, motivo)]                -- L1-23 (bloquean)
      avisos       [texto]                                                 -- discouraged / conflicts / rangos que no se entienden
    cargador: {"minecraft": "1.21.1", "neoforge": "21.1.267"} o {"minecraft": ..., "fabricloader": ...}"""
    lecturas = {e["archivo"]: indice.de(e) for e in es if e.get("tipo", "mod") == "mod"}
    da = dict(cargador)
    for a, r in lecturas.items():
        for k, v in r["da"].items():
            if k not in cargador:
                _mayor(da, k, v)
    out = {"faltan": [], "fuera_rango": [], "incompatibles": [], "avisos": []}
    for a, r in lecturas.items():
        for d in r["deps"]:
            mid = d["id"]
            if mid in ("java",) or not mid:
                continue
            if mid not in da:
                if mid in DEL_CARGADOR:
                    continue
                out["faltan"].append((a, d["de"], mid, d["rango"]))
                continue
            ok = en_rango(da[mid], d["rango"])
            if ok is False:
                out["fuera_rango"].append((a, mid, d["rango"], da[mid]))
            elif ok is None and d["rango"] not in ("", "*"):
                out["avisos"].append(f"{a}: no se entiende el rango {d['rango']!r} de {mid} ({da[mid]!r})")
        for c in r["choca"]:
            if c["id"] in da and c["id"] != c["de"]:
                if en_rango(da[c["id"]], c["rango"]) is False:
                    continue   # el choque es con otra version de ese mod
                fila = (a, c["de"], c["id"], c["rango"], c.get("motivo") or "")
                if c.get("fuerte"):
                    out["incompatibles"].append(fila)
                else:
                    out["avisos"].append(f"{a}: {c['de']} desaconseja {c['id']} {c['rango']} {c.get('motivo') or ''}".strip())
    indice.guardar()
    return out


def quien_da(mid, cat, indice, cache):
    """El slug del catalogo cuyo jar da el modId mid: primero los jars ya leidos, despues por el nombre (irons_lib ->
    irons-lib). Devuelve None si ninguno."""
    por_sha = {v["sha1"]: s for s, v in cat["versiones"].items()}
    for sha, r in indice.d.items():
        if mid in r.get("da", {}) and sha in por_sha:
            return por_sha[sha]
    cand = mid.replace("_", "-").lower()
    for s in cat["versiones"]:
        if s == cand or s.replace("-", "") == cand.replace("-", ""):
            return s
    return None
