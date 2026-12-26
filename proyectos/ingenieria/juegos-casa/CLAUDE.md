# Proyecto juegos-casa — contrato de contexto

La biblioteca de juegos de la casa: todos los juegos de la notebook y de la PC en un índice clasificado
(igual en las dos), los emuladores (RetroBat como vitrina del retro) y la forma de jugar de a dos con
**cada jugador en su pantalla** cuando el juego lo permite. Nació adoptando la carpeta suelta del
BlueStacks (2026-11-24).

**Naturaleza:** `ingenieria` — ver [`plantillas/naturalezas/ingenieria.md`](../../../plantillas/naturalezas/ingenieria.md).

**El plan y las fases están en [`PDP.md`](PDP.md).** Este archivo no los repite.

## Qué leer según lo que se vaya a hacer

| Si la tarea es… | Leer |
|---|---|
| retomar, saber en qué anda | `ESTADO_ACTUAL.md` y `HANDOFF.md` (enteros, son cortos) |
| qué sigue, qué cierra la fase, las decisiones | `PDP.md` §4 y §6 |
| **qué existe afuera** (emuladores, red de a dos, servidores revividos, mods con red, packs, frontends) | [`docs/investigacion-2026-11-24.md`](docs/investigacion-2026-11-24.md) — y antes de tocar un emulador o un juego, se declara con ella: `.\cascada.ps1 -Sistema juegos-pc -Investigacion proyectos/ingenieria/juegos-casa/docs/investigacion-2026-11-24.md -Prediccion "..." -Respaldo "..."` |
| **contra qué se diseña y se verifica** | [`docs/10-requisitos.md`](docs/10-requisitos.md) (N, R, L0, L1) |
| la forma de jugar de a dos de un juego («la escalera») | investigación §3 |
| **el índice** (`Escritorio\Juegos` de las dos máquinas): sumar un juego, cambiar una clasificación, rearmarlo | `scripts/catalogo.json` (la lista única, sin rutas) y `scripts/indice.py` (`plan`, `generar`, `verificar`, `sabotaje`; `--maquina note|pc|ambas`). Lo que mide cada máquina va a `inventario/` (ignorado). Que las carpetas abran en íconos grandes lo mide `scripts/medir-vista.ps1` |
| qué se movió de los escritorios y cómo deshacerlo | **la PC:** [`docs/orden-pc-2026-12-26.md`](docs/orden-pc-2026-12-26.md); la note: [`docs/orden-2026-12-12.md`](docs/orden-2026-12-12.md) (la forma actual: puertas numeradas) y [`docs/orden-escritorio-2026-11-25.md`](docs/orden-escritorio-2026-11-25.md), con las planillas de `inventario/`; el método para ordenar cualquier cosa es la skill `/ordenar` |
| **ordenar Descargas de un clic** (cuarentena por reglas, reglas de archivo, deshacer) | `scripts/ordenar-descargas.ps1` (lo lanza `Escritorio\_PLANO\Ordenar todo.cmd` en la PC), `scripts/planificar-cuarentena.ps1`, `scripts/mudar-con-planilla.ps1`; su prueba: `scripts/probar-orden.ps1` (24 casos, caja aislada). Las reglas de archivo de Fran: `Escritorio\_PLANO\reglas-orden.csv` (local: nombra sus cosas). Sin tarea programada: Fran no la quiere (2026-12-13) |
| **ordenar lo suelto del Escritorio de la PC** (el propio y el público) | `scripts/ordenar-escritorio.ps1` (doble clic: `Escritorio\_PLANO\Ordenar todo.cmd`, que también corre el de Descargas); reglas locales en `_PLANO\reglas-escritorio.csv`; prueba `scripts/probar-orden-escritorio.ps1 -ConMutantes`. Íconos y posiciones: `scripts/iconos-carpetas.py`, `poner-iconos.ps1` (`-Deshacer`), `refrescar-iconos.ps1`. Fotos sin molestar: `foto-orden.ps1`; probar un acceso: `probar-acceso.ps1` (los dos por `en-pantalla-pc.ps1`) |
| **pasarle carpetas a otra compu por ZeroTier** (Friv a Agus, 2026-12-13): solo lectura, solo las IPs dichas, retoma y verifica por SHA-256 | `scripts/compartir-carpetas.ps1 -Permitir <IP>` (por defecto Friv + Flashpoint + iconos + Ruffle; `-Carpetas 'origen=>destino'` para otra cosa), `scripts/servir_carpetas.py`, y en la otra compu `traer-carpetas.ps1` (una linea de PowerShell, la imprime el script). Lo que lee el que recibe y su Claude: `scripts/LEEME-friv-para-otra-compu.txt`. Prueba: `scripts/probar-compartir.ps1` (11 casos, 3 mutantes en rojo) |
| **pasar Friv en un pendrive** (Agustín, 2026-12-15) | `scripts/friv-a-pendrive.ps1` (arma el paquete y lo prueba; con `-Copiar D:` lo copia y verifica por SHA-256) y `scripts/instalar-friv.ps1`, que viaja adentro y lo lanza `INSTALAR-FRIV.cmd` |
| **blindar la PC antes de instalar algo dudoso** (Defender, exclusiones muertas, punto de restauracion) | `scripts/blindar-pc.ps1` (se lanza con admin: Fran acepta la ventana); informe en `inventario/blindar-informe.txt` |
| lo que lee Fran en `Escritorio\Juegos\LEEME.txt` | [`docs/LEEME-lo-hecho-y-lo-que-se-puede.md`](docs/LEEME-lo-hecho-y-lo-que-se-puede.md) (se copia igual a las dos, MD5) |
| Double Dragon II en red: predicción, medición, el arreglo de la demora | [`docs/spike-double-dragon.md`](docs/spike-double-dragon.md) |
| los clásicos de Sega en RetroArch (accesos, config de red, prueba en caliente) | `scripts/instalar-retroarch.ps1` (`-Carpeta C:\Games\_indice\accesos\Juegos\Juegos de a dos`: los accesos van al almacén del índice), `scripts/caliente-sega.ps1`, `scripts/ra-teclas.ps1` |
| **Friv 2010** (los juegos Flash y de Facebook: Flashpoint, la lista, qué no se pudo) | [`docs/era-flash.md`](docs/era-flash.md) (investigación y cómo se bajan), `scripts/era-flash.json` (la lista), `scripts/era-flash.py` (`medir`, `bajar`, `playlist`, `iconos`, `sabotaje`), `scripts/friv-retirar.py` (sacar juegos sin borrarlos y deshacer), `scripts/friv-pc.ps1` (llevarlo a la PC), y lo que lee Fran: [`docs/friv-2010-LEEME.md`](docs/friv-2010-LEEME.md) |
| **Zombie Trailer Park**: qué versiones existen, cómo está hecho (MochiCrypt + Monkey X), sus perillas con valores y cómo se arma una versión propia | [`docs/zombie-trailer-park.md`](docs/zombie-trailer-park.md) y los lectores de `scripts/ztp/` |
| **Finn and Bones**: la mejor versión, las mazmorras legendarias por fecha (RunAsDate) y el guardado | [`docs/finn-and-bones.md`](docs/finn-and-bones.md) y `scripts/finn-and-bones.ps1` (copia en `C:\Games\_herramientas`) |
| **Los Sims 3** (Ultimate Collection de la notebook, los mods de Male por categoría, instalar y prender/apagar) | [`docs/sims3-male.md`](docs/sims3-male.md) y `scripts/sims3/` (`armar-biblioteca.ps1`, `mods.ps1`, `despues-de-instalar.ps1`, `probar-sims3.ps1`); lo que lee Fran: `C:\Games\Sims 3 - Mods\LEEME.txt` |
| **GTA VI en la PC** (VODKA y los otros runners) | [`docs/gta-vi-comunidad.md`](docs/gta-vi-comunidad.md) **primero**: qué dice la gente, causas y arreglos de estelas y errores, qué valor lleva cada opción y por qué (no reinvestigar lo que ya está ahí). La historia del armado y las mediciones: [`docs/gta-vi-larpcity.md`](docs/gta-vi-larpcity.md); la placa: [`docs/actualizar-vbios-3090.md`](docs/actualizar-vbios-3090.md). Herramientas: `scripts/ajustar-vodka.py` (muestra; `aplicar` escribe), `scripts/vodka-variables.txt` (los interruptores), `vodka-jugar.cmd` y `vodka-preparar.ps1`, instalados en `C:\Games\_herramientas`; `scripts/fijar-paginacion.ps1` (la memoria virtual de la PC, con `-Deshacer`). **Qué eligió Fran en el lanzador o en F10, sin fotos:** `python scripts/leer-vodka.py` (todo; `--cambios` sólo lo que cambió desde la última lectura, incluidas las opciones nuevas de una versión; `--guardar` deja esa lectura como referencia) |
| **el hardware de la PC, qué rinde, qué limita y qué conviene comprar** (disipador, memoria, procesador) | [`docs/pc-ficha.md`](docs/pc-ficha.md) **primero**: el equipo medido, las mediciones con fecha, lo que falta saber (fuente, gabinete) y dónde vive cada registro; se refresca con `scripts/ficha-pc.ps1`, y una partida se mide con `scripts/medir-partida.py` |
| **pasar el GTA VI a la notebook** (guardado por las dudas, sólo si Fran lo pide) | `HANDOFF.md`, «POR LAS DUDAS»; [`docs/gta-vi-larpcity.md`](docs/gta-vi-larpcity.md), «Pasarlo a la notebook»: `scripts/gta-a-la-note.ps1` en la PC (sirve e imprime la línea), `instalar-gta-note.ps1` viaja y corre en la note; prueba `probar-gta-note.ps1` |
| la notebook vieja (entrar, las trabas del SSD, el Isaac) | [`docs/notebook-vieja.md`](docs/notebook-vieja.md) |
| **Isaac de a dos, cada uno en su máquina** (por qué no hay online con el repack, Sunshine + Moonlight, mods en coop) | [`docs/isaac-coop-dos-maquinas.md`](docs/isaac-coop-dos-maquinas.md); el guardado y los mods: [`docs/isaac-guardado.md`](docs/isaac-guardado.md), [`docs/isaac-mods.md`](docs/isaac-mods.md) |
| problemas técnicos registrados | [`PROBLEMAS.md`](PROBLEMAS.md) |
| el BlueStacks de la PC (Android para el hermano) | [`EMULADOR-ANDROID.md`](EMULADOR-ANDROID.md) |
| el Minecraft | **no es de acá**: `proyectos/ingenieria/minecraft-amigos/` |
| manejar la PC desde la notebook (SSH, tareas con ventana, capturas) | `proyectos/ingenieria/pc-casa-control/CLAUDE.md` |
| las ISOs de PS2 para las consolas reales (OPL) | `proyectos/ingenieria/ps2-casa/` |

## Las reglas propias de este proyecto

1. **Las ROMs e ISOs las pone Fran.** La sesión instala emuladores, configura y ordena; no baja juegos
   comerciales (R-01). Lo que Fran ya bajó a mano (Descargas, la cuarentena) es para usarse: se mide y se
   incorpora.
2. **Un catálogo, dos índices.** El catálogo del repo dice qué juego es, su clasificación y su forma de a
   dos; **no** lleva rutas ni de dónde salió el archivo (el repo es público). Las rutas de cada máquina las
   mide el inventario y viven en un archivo ignorado por git.
3. **Nada mientras juegan, un juego abierto a la vez en la PC, y respaldo con MD5 antes de tocar un juego
   que tiene partidas de la familia** (las reglas de `pc-casa-control`).
4. **Lo pesado vive en la PC.** La notebook tiene poco disco: ahí va lo liviano (retro) y lo pesado se
   juega por streaming desde la PC.
5. **El PCSX2 2.6.3 de `C:\Program Files\PCSX2` de la PC no se toca** (BLACK). El de las dos máquinas para
   jugar es el 2.8.2 portátil de `C:\Games\PCSX2-2.8.2`.

## Dónde está cada cosa

```
PDP.md            el plan: fases, criterios de salida, riesgos, decisiones
CLAUDE.md         este archivo
ESTADO_ACTUAL.md  donde estamos hoy
HANDOFF.md        el mensaje para la proxima sesion (con el plan por sesiones)
docs/             investigacion, requisitos, spikes, bitacora
scripts/          el indice (catalogo.json, indice.py, inventario.ps1) y RetroArch (instalar, probar, manejar)
inventario/       lo que mide cada maquina y las planillas de lo movido (ignorado por git: lleva rutas)
EMULADOR-ANDROID.md  el BlueStacks de la PC (2026-11-15)
```

## Dónde corre esto

En las dos máquinas: la notebook (`frans`, `C:\Games`, `Escritorio\Juegos`) y la PC (`Fran`, por SSH con
la llave `~\.ssh\pc-cable` a `10.147.20.3`). Sin esa llave y la ZeroTier no hay PC: una sesión que no las
tenga lo dice, no simula.

## Al cerrar cualquier sesión

1. Actualizar `ESTADO_ACTUAL.md` y `HANDOFF.md`.
2. Registrar las lecciones: `python ..\..\..\perfil-global\herramientas\aprender.py agregar ...`
3. Commit y push a `main`.
