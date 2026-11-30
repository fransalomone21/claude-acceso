# Investigación — cómo lo resuelven otros (2026-11-30)

Para el repienso del sistema (pedido de Fran del 2026-11-30: «pensar Minecraft como un sistema»). Se buscó
**antes** de diseñar. El diseño que sale de acá: [`13-concepto-sistema.md`](13-concepto-sistema.md).

Grado: **confirmado** = medido acá; **fuente** = lo dice la documentación citada, sin medir acá.

## 1. Lo medido en casa (dónde se va el tiempo)

| Qué | Medida | Grado |
|---|---|---|
| Actualizar el catálogo pidiendo a Modrinth **uno por uno** (lo que hacen `catalogar.py --ultimas` y `armar_pack.py`) | **14,2 s por mod** (2 llamadas, 10 mods) → **~89 min** para los 376 | confirmado (2026-11-30) |
| Lo mismo **en lote**: `POST /v2/version_files/update` con los 376 SHA-1, cargador y versión | **2,0 s** los 376; 35 tienen versión más nueva | confirmado (2026-11-30) |
| Server de prueba del combo Todo (240 mods) | 113-198 s hasta «Done» | confirmado (logs de `MinecraftServer\tienda\publicar-*.log`) |
| Server de prueba de Mundo conejito (105 mods) | 44 s | confirmado (`publicar-2026-11-30.log`) |
| Cliente del combo Todo hasta el menú | «Game took 183 s to start» | confirmado (log del cliente, 2026-11-29) |
| Prueba de cliente | a mano, con Fran o la sesión mirando; no detecta sola el cuelgue de `debug.log` | confirmado (las tres fallas del 29-30/11 las vio un jugador) |
| Piezas para jugar | note: 6 accesos en `Escritorio\Juegos\Minecraft` + carpetas; PC: 7 accesos, 2 tareas `mc-abrir-*`, 6 scripts sueltos en `C:\Games\_scripts`; 2 páginas (8765, 8766); 5 servers (25566-25570) | confirmado (listado de las dos máquinas) |
| Memoria | note 23,8 GB, PC 15,3 GB | confirmado |

**Lectura:** el «15-20 minutos esperando» no es una pieza lenta: es la **suma en serie** de pedir mods de a uno,
bajar, probar el server, probar el cliente a mano y poner al día la PC. El mayor ahorro es de estructura (lote,
paralelo, prueba automática), no de máquina.

## 2. Lo que existe afuera

| Herramienta / práctica | Qué hace | Sirve para | Contra | Fuente |
|---|---|---|---|---|
| **AutoModpack** (mod, server + cliente) | El server arma el pack con sus mods; el jugador entra al server y el mod baja lo que falta (de Modrinth/CurseForge o del server) | La notebook ajena: Prism + 1 instancia con 1 jar, entrar al server y listo. **Una instancia guarda los packs de varios servers**, uno activo a la vez; al entrar a otro server ofrece cambiar | Primera vez: 1 reinicio. Mods extra del jugador en `mods/` **siguen cargando** (no es «igual al pack»). Primer ingreso pide aceptar una huella de certificado (se evita con `#amp1=` en la dirección). Sin internet: no documentado. Packs de 200+: no documentado. Corre archivos ejecutables que manda el server: sólo con servers propios | moddedmc.wiki/en/project/automodpack/latest/docs/players, /quick-start, /compatibility/launchers, /configuration/client-config; modrinth.com/mod/automodpack |
| **packwiz + packwiz-installer** | Pack como carpeta de texto servida por HTTP; la instancia se sincroniza como comando previo de Prism | Estándar de packs que se actualizan solos | **No borra lo que no instaló** (medido acá el 2026-11-25, `fase-2-tienda.md` §3b): por eso se hizo `sincronizar.ps1` | packwiz.infra.link; `fase-2-tienda.md` |
| **`.mrpack`** (formato de Modrinth) | Un zip con `modrinth.index.json`: cada archivo con URL, hashes y `env` cliente/server (`required`/`optional`/`unsupported`), más `overrides/` | Exportar cada mundo como un archivo que Prism, Modrinth App y ATLauncher importan con doble clic; respaldo portable | Importar crea instancia nueva: no se actualiza sola | docs.modrinth.com/modpacks/format |
| **Prism por línea de comandos** | `--import <zip o URL>`, `--launch <instancia>`, `--server`, `--profile` | Instalar e iniciar sin clics | `--import` con `.mrpack` sin confirmar por la doc (la GUI sí lo acepta) | prismlauncher.org/wiki (command-line-interface) |
| **API de Modrinth en lote** | `POST /version_files` (SHA-1 → versión), `POST /version_files/update` (SHA-1 → la más nueva para cargador y versión), `GET /projects?ids=[…]` | Catalogar y poner al día en segundos | Límite de 300 pedidos/min por IP | docs.modrinth.com/api; medido arriba |
| **Declaraciones de choque en el propio jar** | NeoForge `mods.toml`: dependencia `type = "required" / "optional" / "incompatible" / "discouraged"` con `reason`; Fabric: `breaks` y `conflicts` | Detectar choques **leyendo los jars**, en segundos, antes de arrancar nada | Sólo lo que el autor declaró | NeoForge 20.4.40-beta changelog; docs.neoforged.net (modfiles) |
| **HeadlessMC / mc-runtime-test** | Lanza el cliente sin pantalla y entra a un mundo; se usa en CI de mods | Idea de prueba de cliente automática | Pensado para Linux + Xvfb; en Windows, lanzar Prism y leer `debug.log` es más simple | github.com/headlesshq/headlessmc; github.com/marketplace/actions/mc-runtime-test |
| **Arranque de packs grandes** | ModernFix (ya está en el Todo), FerriteCore, **Nitro Performance** (NeoForge 1.21.1, para packs muy grandes) | Bajar los 183 s del cliente | Cada mod de rendimiento es un mod más que puede chocar: se mide antes y después | curseforge.com/minecraft/mc-mods/nitro-performance; curseforge.com/minecraft/mc-mods/modernfix |
| **Dificultad en 1.21.1 NeoForge** | Enhanced AI (creepers que rompen, zombies que cavan; configurable), SmartAI (sólo server), Improved Mobs | El combo Difícil | Sin medir juntos | modrinth.com/mod/enhanced-ai; curseforge.com/minecraft/mc-mods/smartai; curseforge.com/minecraft/mc-mods/improved-mobs |
| **Tranqui / granja en 1.21.1 NeoForge** | Farmer's Delight 1.3, Farm & Charm, Cozy Home (muebles) | El combo de Male | Naturalist y Macaw's sin confirmar para esta versión | modrinth.com/mod/farmers-delight; curseforge.com/minecraft/mc-mods/lets-do-farm-charm |
| **Packs de referencia** | Vanilla Modernized (vanilla+, granja y cocina, ~358 mods), NeoFrontier (vanilla+ liviano), Better MC 5 (ya medido) | Copiar el **concepto** y la lista de un pack probado por otros, no armar desde cero | ARR: se usa en casa, no se republica | curseforge.com/minecraft/modpacks/vanilla-modernized-neoforge; moddex.gg/modpack/neofrontier |

## 3. Indicadores por aspecto (pedido de Fran del 2026-11-30, más tarde)

| Qué existe | Qué hace | Qué le falta | Fuente |
|---|---|---|---|
| **ModDex — buscador de packs** | ordena packs ya armados por género, tema, dificultad y largo; la dificultad sale de horas promedio de reseñas | es de packs hechos, no se recalcula mientras uno arma; muchos packs sin reseñas | moddex.gg/pack-finder; moddex.gg/pack-comparison |
| ModDex / Modpack Index — comparar packs | compara listas de mods entre packs | sin puntajes por aspecto | moddex.gg/pack-comparison; modpackindex.com/modpacks/compare |
| Pack Master, Modpack Conflict Radar, Pack Doctor | analizan un pack desde adentro del juego (contenido por mod, choques de recetas y tags) | informes de texto, sin perfil del pack | curseforge.com/minecraft/mc-mods/pack-master; …/modpack-conflict-radar |
| **Categorías de Modrinth** (`/v2/tag/category`) | cada proyecto trae etiquetas: mods (adventure, worldgen, mobs, food, decoration, magic, technology, equipment, game-mechanics, optimization…), shaders (potato, low, medium, high, vanilla-like, realistic…) y resource packs (16x a 512x+, vanilla-like, realistic, simplistic…) | son etiquetas, no puntajes; no dicen dificultad | medido el 2026-11-30: en el catálogo, utility 153, adventure 129, worldgen 115, decoration 100, mobs 67, game-mechanics 67, food 34, magic 18, technology 17 de 376 proyectos |

**Conclusión:** ningún launcher ni tienda muestra un perfil por aspecto que se recalcule mientras se arma: hay que hacerlo.
La base sale gratis de las categorías de Modrinth (todo el catálogo las tiene, shaders y texturas incluidos); lo que
Modrinth no dice —la dificultad, sobre todo— va curado a mano por carta, con su motivo, como ya se hace con
`deps_faltan`.

## Conclusión

1. **La lentitud es de estructura**: pedir de a uno a Modrinth cuesta ~89 min donde el lote cuesta 2 s; las pruebas
   corren en serie y la de cliente es a mano. Se arregla con lote, paralelo y prueba automática, no con más máquina.
2. **La compatibilidad se puede leer antes de arrancar**: los jars declaran lo que piden, lo que rompe y de qué lado
   corren. Leerlos es segundos; arrancar es minutos. El arranque queda como última barrera, no como la única.
3. **Para la notebook ajena hay una herramienta hecha (AutoModpack)** que hace en un jar lo que hoy hacen
   `sincronizar.ps1`, el comando previo y una instancia por mundo. Tiene dos dudas que sólo un spike contesta:
   cómo anda con 240 mods en NeoForge 1.21.1 y si funciona sin internet. Hasta medirlo es **hipótesis**.
4. **`.mrpack` es el formato de intercambio estándar**: exportar cada mundo así cuesta poco y da un instalador de
   doble clic para cualquier launcher, y un respaldo.
5. Para los combos hay **packs de otros con el mismo concepto** (Vanilla Modernized para «minecrafty» y granja): se
   copia el criterio y se mide la lista, como se hizo con Better MC 5.
