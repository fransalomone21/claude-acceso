# Kit para armar y reparar packs con mods (2026-12-06)

Pedido de Fran (2026-12-06): «investigues mucho mas en internet para tener un kit de arma y repara todo sobre mods y
minecraft, herramientas no oficiales o desconocidas tambien investiga foros de gente que haga lo mismo y registra todo».

Investigado en la web el 2026-12-06, en paralelo con la sesión del lag (`mc-lag`). Las herramientas que esa sesión
bajó o armó las documenta ella aparte. **Grado:** lo «medido» se miró en nuestros servers; el resto es lo que dice la
fuente, y la versión exacta para Vegeta (Fabric 1.21.4) o Apretundo (NeoForge 1.21.1) se confirma en la pestaña
Versions de Modrinth/CurseForge **antes** de bajarla, por `pack/agregar.txt` (Vegeta) o la tienda (Apretundo).

## 1. Lo que ya tenemos (medido el 2026-12-06 en las carpetas `mods` de los servers)

| | Apretundo (204 jars) | Vegeta (127 jars) |
|---|---|---|
| Perfilador | spark 1.10.124 | spark 1.10.121 |
| Optimización | Lithium 0.15.4, ModernFix 5.27.27, FerriteCore 7.0.3, Noisium 2.3.0, Clumps | Lithium 0.15.3, ModernFix 5.20.3, FerriteCore 7.1.3, Noisium 2.5.0 |
| Pregenerador | **ninguno** | Chunky-Fabric 1.4.27 |
| view / simulation distance | 10 / 6 | **16** / 8 |
| sync-chunk-writes | true | true |

## 2. Diagnosticar el lag del server (el «estoy 10 s atrasado»)

| Herramienta | Qué hace | Cómo se usa | Para nosotros | Fuente |
|---|---|---|---|---|
| **spark** (ya está) | perfilador de server y cliente; TPS, MSPT, memoria, GC | `/spark tps`, `/spark health`; perfil de 3 min: `/spark profiler start --timeout 180`; **picos**: `/spark tickmonitor --threshold-tick 70` y `/spark profiler start --only-ticks-over 100 --timeout 60` | lo primero en los dos. El informe se lee en «Server thread»: el mod en rojo con % alto es **pista**, no culpable | [spark: Finding lag spikes](https://spark.lucko.me/docs/guides/Finding-lag-spikes), [Command usage](https://spark.lucko.me/docs/Command-Usage), [ATM: Lag and Profiling](https://allthemods.gitbook.io/guides/servers/lag-and-profiling) |
| Spark Analyzer | página que lee un informe de spark y marca lo raro | pegarle el link del informe | ayuda a leer el informe | [imsirr.github.io/spark-analyzer](https://imsirr.github.io/spark-analyzer/) |
| Tick Hunter | muestrea el hilo del server y escribe un informe con mods, clases y entidades sospechosas | `/tickhunter start` durante el lag, `stop` a los 5-10 min; informes en `tickhunter-reports/` | **sólo Forge 1.20.1**: no sirve hoy; la idea vale | [CurseForge](https://www.curseforge.com/minecraft/mc-mods/tick-hunter) |
| Observable | muestra en el mundo qué bloque o entidad cuesta más | in-game | los packs grandes lo traen junto a spark; versión 1.21 **a verificar** | [feed-the-mods: spark](https://www.feed-the-mods.com/spark-mod/) |

**El orden que usan los packs grandes (ATM):** `/spark tps` → perfil de 3 min → si son picos, `--only-ticks-over` →
el sospechoso se saca **en una copia** y se vuelve a medir. Un mod nombrado no es culpable hasta que sacarlo baja el
número.

## 3. Arreglar el lag del server

| Herramienta / ajuste | Qué hace | Para nosotros | Fuente |
|---|---|---|---|
| **Pregenerar** (Chunky; su sucesor **Chunksmith**) | genera el mapa antes de jugar: el server no genera terreno mientras alguien camina | **Vegeta ya tiene Chunky** (`chunky radius 2000`, `chunky start`, con el server vacío). Apretundo no tiene: Chunksmith dice Fabric/Forge/NeoForge y **se frena solo si el server está ocupado**; build NeoForge 1.21.1 **a verificar** | [Chunksmith](https://modrinth.com/mod/chunksmith) |
| Distant Horizons **del lado del server** | — | si un server lo tiene, compite por CPU con la generación: va sólo en el cliente | Chunksmith (misma página) |
| **C2ME** | genera y carga chunks en varios hilos | Fabric: el principal, candidato para Vegeta con prueba. NeoForge 1.21.1: **sólo un port alfa** (`c2me-neoforge-mc1.21.1-0.3.0+alpha.0.21`): riesgoso para Apretundo | [CurseForge, port NeoForge](https://www.curseforge.com/minecraft/mc-mods/c2me/files/5879395) |
| view-distance / simulation-distance | cuántos chunks manda y cuántos simula; el costo crece con el cuadrado | Vegeta en 16 genera ≈2,5× lo de 10. Bajarlo es el arreglo más barato si el pico es generación | guías de server ([gameserverkings](https://www.gameserverkings.com/knowledge-base/minecraft/diagnosing-lag-and-low-tps/)) |
| sync-chunk-writes=false | guarda chunks sin esperar al disco | hipótesis a medir con spark; las guías de server lo apagan | guías de server |
| ServerCore (Fabric/NeoForge) | baja sola view/simulation distance y límites de mobs según el tiempo de tick | build 1.21.1 sí; **1.21.4 no se vio** | [Modrinth](https://modrinth.com/mod/servercore), [GitHub](https://github.com/Wesley1808/ServerCore) |
| Let Me Despawn, AI Improvements, Saturn | mobs con ítems que no desaparecen; caminos de mobs más baratos; memoria | NeoForge 1.21.x según agregadores: **a verificar** en cada página | [minestrator: mods de rendimiento NeoForge](https://minestrator.com/en/blog/article/performances-mods-neoforge-minecraft-server) |
| Flags de Java | recolector de basura | hasta ~12 GB, G1 con los flags de Aikar (los que ya usa Vegeta). ZGC generacional (`-XX:+UseZGC -XX:+ZGenerational` en Java 21) se prueba recién con 16 GB o más | [ATM: Java](https://allthemods.github.io/alltheguides/help/java/), [zerve](https://zerve.gg/blog/best-jvm-flags-minecraft/), [mineguard](https://mineguard.pro/en/blog/zgc-vs-g1gc-minecraft-java-21-benchmark) |

## 4. Cuando algo se rompe (crash, no abre, mod que choca)

| Herramienta | Qué hace | Para nosotros | Fuente |
|---|---|---|---|
| **Mod Bisect Tool** (Qendolin) | busca el mod culpable prendiendo y apagando mitades; respeta dependencias y encuentra **varios** choques | Fabric y NeoForge: el «buscar el mod roto» automático. Se corre sobre una **copia** de la instancia | [GitHub](https://github.com/Qendolin/mod-bisect-tool) |
| ModBisector | lo mismo, un .bat en la carpeta mods | más simple, sólo arranques y crashes | [GitHub](https://github.com/PlesendYT/ModBisector) |
| **Crash Assistant** | ventana después de un crash con los logs juntos, el diagnóstico de causas conocidas y la subida en un clic | cliente (Fabric/NeoForge); útil para Joaqui, Male y Agus: «mandame el link» | [Modrinth](https://modrinth.com/mod/crash-assistant) |
| **mclo.gs** (API) | analiza un log: `POST https://api.mclo.gs/1/analyse` con el log, devuelve problemas y soluciones (Codex). Hasta 10 MiB / 25 000 líneas | lo puede llamar el Doctor (`tienda/doctor.py`) como segunda opinión, sin subir el log | [api.mclo.gs](https://api.mclo.gs), [código](https://github.com/aternosorg/mclogs) |
| MixinTrace Reforged | agrega al crash qué mixin estaba en la pila | NeoForge 1.21.1: Apretundo | [Modrinth](https://modrinth.com/mod/mixintrace-reforged/version/neoforge-1.21.1-1.0.0) |
| Mixin Conflict Helper | detecta dos mods que pisan el mismo código | **sólo Fabric/Quilt** (1.19.2-1.21.5): Vegeta | [Modrinth](https://modrinth.com/mod/mixin-conflict-helper) |
| mcla | analizador de logs y crashes en Go, de código abierto | alternativa local a mclo.gs | [GitHub](https://github.com/GlobeMC/mcla) |

**Lo que ya nos pasó y qué lo hubiera agarrado:** el crash de Vegeta del 2026-12-06 (`sihywtcamd` para 1.21.3:
`NoSuchMethodError` al tickear un saqueador) lo nombraba el crash report mismo. Crash Assistant lo hubiera mostrado
en pantalla. Que el jar no fuera para 1.21.4 lo agarra comparar la versión del jar contra la del server antes de sumarlo
(L1-21/L1-23 de la tienda hacen eso para Apretundo; Vegeta entra a mano).

## 5. Dónde pregunta la gente que hace lo mismo

| Lugar | Para qué | Fuente |
|---|---|---|
| Discord de **Feed The Beast** | ayuda con packs, gente que sabe | [discord.com/servers/feed-the-beast](https://discord.com/servers/feed-the-beast-372448486723158016) |
| Discord de **NeoForged** | dudas de NeoForge, incluso de mods | [discord.com/servers/the-neoforged-project](https://discord.com/servers/the-neoforged-project-313125603924639766) |
| Discord oficial de **Fabric** | sólo por el link de fabricmc.net/discuss (hay copias falsas que estafan) | [fabricmc.net/discuss](https://fabricmc.net/discuss/) |
| Guías de **All The Mods** | lag, Java y servers de packs de 400 mods: el manual más práctico | [allthemods.github.io/alltheguides](https://allthemods.github.io/alltheguides/help/lag) |
| r/feedthebeast | pedidos de ayuda con informes de spark; respuestas desparejas | [hilo de ejemplo](https://redlib.hbubli.cc/r/feedthebeast/comments/1kquprf/trying_to_optimize_my_minecraft_server_using) |
| Foro de FTB | hilos viejos de «qué mod me laguea» | [forum.feed-the-beast.com](https://forum.feed-the-beast.com/threads/mod-plugin-to-track-down-lag-from-other-mods.31465/post-431367) |

## 6. Qué entraría primero (propuesta, se decide con lo que mida `mc-lag`)

1. Pregenerar Vegeta con su Chunky y medir con spark antes y después.
2. Un pregenerador en Apretundo (Chunksmith o Chunky NeoForge, el que tenga build 1.21.1) y lo mismo.
3. Vegeta a view-distance 10-12 si el pico sigue siendo generación.
4. Crash Assistant en los clientes de los dos mundos: el aviso de crash le llega a quien juega.
5. Mod Bisect Tool guardado en `C:\Games\Minecraft-mods\herramientas\` para el próximo «no abre».
