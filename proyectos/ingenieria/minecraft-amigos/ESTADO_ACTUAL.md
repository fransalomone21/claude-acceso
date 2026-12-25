# Estado actual — minecraft-amigos

**Última actualización:** 2026-12-25 00:30 (la app nueva, entera y en uso)

**2026-12-25 00:30 — La app nueva está entera y en uso: las cinco pestañas (L0-23, L1-36, L1-58, L1-60, L1-61, L1-75 a L1-77, L1-39, L1-40, L1-42, L1-49, L1-51).** Programa `EE2596447B`, versión 202612250256 (antes `FFE7B0E932`).
- **Qué hay:** Jugar (nieve, qué hacemos hoy, notitas, la semana, una foto de otro día y el mapa), Mundo, Mods, Estilo, Máquinas, y `celu.html` para el celular.
- **Mods, confirmado:** `probar_mods.py` 11 de 11 desde la ventana: lo que tiene el mundo, la ficha con su veredicto, el carrito con las barras de antes y de ahora (dan lo mismo que `aspectos.py`), combinaciones, mundo nuevo, y «Traer» de Modrinth de verdad.
- **El camino que cierra la fase, corrido por la sesión con los mismos pedidos de la app, en la Casa de verdad:** crear un mundo 102 s, sumarle un mod 130 s (probado en server y en juego), prenderlo, y volver atrás los mods. Falta que lo hagan Fran y Male a mano.
- **Confirmado antes de publicar:** `probar_relevo.py` 85 de 85; JUGAR 3 de 3; semáforo 6 de 6, con la PC; previo 8 de 8; contrato 4 de 4; la vuelta atrás, en juguete, 2 s. La app instalada en la note se cambió sola en 2 s.
- **Mapa en 3D, prendido:** mirado en la ventana de prueba con el dibujo hecho sobre el respaldo (109 s, 38 MB, sólo lo pisado, sin diamante ni redstone a la vista). Todavía no se dibujó en la Casa de verdad: espera que conejito esté apagado. Se apaga renombrando `MinecraftServer\tienda\mapa\bluemap.jar`.
- **PC, confirmado:** sirve la app nueva; conejito se apagó sin nadie a las 23:59, quedó en Drive a las 00:00 y se prendió ahí de nuevo a las 00:11. Su Casa llevaba sin cuidador desde las 17:10; `casa_pc.pyw` ya no se va si encuentra una andando (`probar_cuidador.py` 3 de 3, con el de antes en rojo).
- **Falla vieja, arreglada (L1-58, L1-55):** si la note terminaba de guardar el mundo en Drive justo cuando la PC se lo pedía, contestaba «lo tiene Drive» y había que tocar de nuevo. Caso C, con su rotura en rojo.
- **Sólo el dueño** cambia mods, reglas y respaldos, también por las rutas de antes; `duenios` está escrito en los dos `casa.json`.
- **Celular:** `celu.html` mirada a tamaño de teléfono contra la Casa de verdad: quién está, prender y apagar. **Requisitos v0.7:** borrador, falta el sí de Fran. L1-43 (la perilla de dificultad) está sin fabricar.
- **Sin medir:** la notebook de Male (apagada a las 00:30); la app instalada en la PC; `celu.html` desde un celular de verdad; el paquete en una compu nueva; el primer dibujo automático del mapa.

**2026-12-24 22:15 — La app nueva: cuatro pestañas de cinco hechas y probadas en juguete, sin publicar a esa hora (L0-23, L1-75, L1-76, L1-77, L1-61, L1-58).** Lo que usan todos sigue siendo `FFE7B0E932`.
- **Máquinas, confirmado en la ventana de prueba** (`probar_maquinas.py`, 11 de 11): cada chequeo con su botón, dónde se abre el mundo, qué le falta a cada compu, y el paquete para una compu nueva (117 MB, se baja de una dirección que vence al día; antes 593 MB).
- **La ventana nueva contra la Casa vieja de la PC, confirmado:** el mundo, su estado y JUGAR andan; donde iría la página dice por qué no está. Es el caso de Male con la note apagada.
- **«Difícil» se partió en «Peligroso» y «Te ayuda»:** conejito ya no dice «casi nada» con tres mods de jefes. **Navidad** (nieve, gorritos): hecha.
- **Sin medir:** los botones «Que esta PC también abra los mundos» y «Conectar Drive» en la PC (ya los tiene puestos), y el paquete instalado en una compu de verdad.
- **Sin correr entera desde que cambió `mundos.py`:** `probar_relevo.py`. Sin eso no se publica.

**2026-12-24 18:05 — Que la PC no se apague sola mientras hostea conejito (pedido de Fran; L1-16, L1-58): a medias.**
- **Medido en la PC:** el plan activo (Alto rendimiento) ya tiene suspender e hibernar en «nunca». Los otros dos planes suspenden a los 15 min.
- **Sin aplicar:** `herramientas/pc-siempre-prendida.ps1 -Aplicar` (los tres planes en «nunca», y Windows Update sin reiniciar con la sesión abierta).
  La ventana de administrador se canceló o venció. Hay 10 actualizaciones pendientes, entre ellas Windows 26H2, y el horario activo es de 11 a 5: hoy
  puede reiniciarse entre las 5 y las 11. El script sin argumentos da ROJO (6 cosas): visto. El VERDE, sin ver.
- **Lo que ningún ajuste tapa:** 18 cortes en seco en 30 días (evento 41; 17 sin código de pantalla azul), el último hoy 14:23. Causa por corte sin separar
  (luz, zapatilla, fuente de 600 W: `juegos-casa/docs/pc-ficha.md` §3). La Casa vuelve sola con la máquina; el server no: lo prende JUGAR.
- **El cuidador** apaga el server guardando a los 20 min sin nadie (`operar.py`, `CASA_APAGAR_VACIO_MIN`). No se tocó: cambiarlo pide reiniciar `mc-casa-pc`.

**2026-12-24 17:55 — Entrar desde la note a conejito prendido en la PC, con el juego de verdad: anda (L1-59, L1-55, L1-57).**
- **Confirmado:** JUGAR en el programa de Fran (el viejo, `3BA9DDD315`, abierto desde las 15:50) lo metió en 106 s; la PC ve `fran` adentro y el juego está conectado a 10.147.20.3:25570.
- **Confirmado:** con él adentro, a la Casa de la note se le pidió prenderlo ahí: contestó «ya estaba prendido en la PC» y no abrió nada. Turno 8 en la PC, 7 en la note.
- **Sin medir:** la notebook de Male, y entrar con la note apagada.

**2026-12-24 17:15 — El programa nuevo está PUBLICADO, y conejito y Apretundo quedaron sin lo que ayudaba gratis (L1-36, L1-03, L1-49, L0-03).**
- **Programa** `FFE7B0E932` (versión 202612241954; antes `3BA9DDD315`, guardado en `MinecraftServer\lanzador\publicados`). La PC ya lo tiene para servirlo con la note
  apagada. **Confirmado en juguete:** el programa viejo de Male se cambia solo y queda con los mods de hoy (`probar_actualizar.py` 6 de 6). **Sin medir:** en su
  notebook de verdad.
- **Salieron de los dos mundos** FallingTree, Carry On y RightClickHarvest (Fran: «no quiero mas cosas que ayuden o hagan facil la experiencia»). Pruebas de server y de
  juego en verde (123 s y 238 s), los dos mundos abrieron y se apagaron guardando; conejito 111 mods, Apretundo 237. Respaldos `conejito\20261224-170221` y
  `apretundo\20261224-170739`. **Vein Mining se queda:** «te lo tenes que ganar». Antes de sacar nada se buscó en los dos mundos enteros (823 archivos de mapa y los
  jugadores): de los tres no había nada guardado.
- **Lo que facilita está clasificado** mod por mod en `datos/ayudas.json` (regalado o ganado, y cómo); baja la barra Difícil, más si es regalado. Cada ayuda tiene su carta.
- **Shaders y texturas, los mismos en todas las compus** (L1-66, L1-67): salen de `MinecraftServer\tienda\estilos` (6 y 6), llegan solos y ninguno viene prendido. El botón
  «Compartir» ya no existe. Quedaron afuera los que no son para 1.21.1 y Dramatic Skys, que sin un mod de cielos no hace nada.
- **Hueco de Drive, encontrado y arreglado (L1-58, L1-55):** si el mundo cambiaba de manos sin internet y después una subida se cortaba, la limpieza borraba la versión que Drive
  todavía marcaba como válida, segundos antes de anotar la nueva. No se perdía el mundo (lo tenía la máquina), pero Drive quedaba señalando algo incompleto. Lo encontró el
  azar con semilla 3; `probar_relevo.limpieza` lo repite siempre, con su rotura en rojo.
- **Fichas, guía y línea de progreso:** hechas (4f4aa848). **La app nueva:** en fabricación (`docs/28` y `docs/29`), en la sesión «la app nueva, linda y clara».

**2026-12-24 16:25 — conejito se abrió en la PC DE VERDAD con la Casa de la note apagada (L1-58, L1-56, L1-61), con la llave propia de Google.**
- **Confirmado:** note apagada 16:08:53 → la PC lo tomó de Drive y lo prendió en 33 s (20 de server); desde la note contestó el saludo de
  Minecraft 1.21.1 por ZeroTier; al apagarlo quedó en Drive en 32 s. Después, **PC, Drive y note iguales por SHA-1: 1513 de 1513**.
- **Llave propia** (`tienda/llave.py`): proyecto «Minecraft Casa» de Fran, app en producción, permiso `drive.file`. La carpeta nueva es «Mundos (llave
  propia)», adentro de `Minecraft/Mundos compartidos`, medida sólo de Fran antes y después de subir (1178 objetos). La copia vieja se borró con su
  sí, después de lo de arriba: `casa.json.antes-nube` y `casa.json.antes-llave-propia` ya no sirven para volver atrás.
- **Medido:** crear una carpeta adentro de otra que la llave no ve, anda. La subida entera (2,4 GB) tardó 4 min 20 s.
- `probar_jugar.py` 3 de 3.

**2026-12-24 15:35 — Drive como tercero ANDA con conejito de verdad (L1-58, L1-61), la PC tiene su Casa (L1-16) y la app se actualiza sola
(L1-03, L1-36). El programa nuevo, sin publicar.** Lo que sigue, en orden: `HANDOFF.md`.
- **Confirmado con conejito real:** 1171 archivos en Drive iguales por SHA-1; con la Casa de la note apagada lo abrió una PC de juguete (bajó
  162 MB, 101 s) y, con ésa apagada, lo abrió la note. El programa dijo «ya podés apagar la notebook». Un corte de red en el medio se retomó solo.
- **Confirmado contra el Drive real:** dos reclamos a la vez, 10 carreras, un solo ganador. Antes ganaban las dos: Drive hace dos carpetas con
  el mismo nombre.
- **Confirmado en juguete:** `probar_relevo.py` todo bien (2029 s) y las siete roturas en rojo; `probar_reglas.py` 12, `probar_ajustes.py` 10,
  `probar_actualizar.py` 6. Después se tocó `relevo.py` (pedido justo durante el guardado): repetir.
- **Confirmado en la PC real:** la Casa se ve desde la note, vuelve sola y arranca con la máquina sin que nadie entre.
- **Error, corregido (L1-62):** se subió a la carpeta `Minecraft`, que Fran tenía compartida con tres personas, sin medir el permiso
  antes. Se les sacó el acceso a las 15:27 y se midió: los 1197 objetos quedaron sólo de Fran.
- **Sin medir:** conejito prendido en la PC real, la PC entrando a Drive, y la app nueva en la notebook de Male.

**2026-12-24 13:20 — Prender y apagar desde Minecraft.exe, la página de mods adentro y el testigo note ↔ PC (L1-53 a L1-60;
requisitos v0.5).** Diseño e investigación: `docs/25-un-mundo-dos-casas.md`.
- **Server desde el programa, confirmado en la note:** «Prender server» en la vista principal prendió conejito en :25570 sin
  abrir el juego (13:04:36); lo puede tocar cualquiera desde su máquina y queda prendido al cerrar el programa.
- **Pestaña «Mods», confirmado:** la tienda corre adentro de la ventana (WebView2, embebido en el exe). Suma: cartas que
  chocan trabadas con el motivo, ícono del mundo nuevo, avance que sigue aunque se cierre. «Mundo nuevo» va ahí.
- **Un mundo, dos máquinas:** conejito tiene **un testigo**; sólo la máquina que lo tiene prende el server, y pasarlo es pasar
  el mundo verificado por SHA-1. `probar_relevo.py`: 21 casos bien (cortes de luz, respuestas perdidas, las dos a la vez) y 180
  pasos al azar con una sola historia; `--sabotaje`: las 3 roturas en rojo por su motivo. **Con el conejito real** y una «PC» de
  juguete instalada en la note con el instalador de verdad: ida 2,4 GB en 41 s con el server prendido incluido; vuelta 12 MB en 4 s.
- **Sin medir:** la PC de verdad y la notebook de Male (las dos apagadas hoy). El programa se actualiza solo al abrirlo; la
  PC además necesita un clic: Avanzado → «Que esta PC tambien abra los mundos» (Windows pide permiso una vez).
- **Sin cumplir, L1-58:** abrir en una con la otra **apagada** sin haber pasado el mundo antes. Pide guardar el testigo y la
  copia en el Drive privado de Fran: espera su sí. Hoy, sin eso, el programa se niega y dice cuál lo tiene.
- **JUGAR:** entra al server esté donde esté y pone el mundo visible en Multijugador. `probar_jugar.py` 3 de 3 con un Prism de
  mentira; con el juego de verdad, sin medir (Fran pidió no abrirlo).
- «Compartir mis shaders y texturas» (note): Photon de conejito ya viaja a las demás máquinas, sin prenderlo.
- **Defecto arreglado:** correr una copia de prueba del exe dejaba el comando previo de las instancias apuntando a esa copia.
- Respaldo en frío: `respaldos\conejito\diario-20261224-125952`. Exe publicado `3BA9DDD315…` (antes `D8B5E58CE7…`). La «PC» de
  juguete quedó en `tienda\apartados\prueba-casa-pc-20261224` (2,4 GB: se puede borrar).

## Lo de antes

Entero en [`docs/bitacora.md`](docs/bitacora.md): se busca ahí por palabra, no se lee entero. Qué hay, de lo más nuevo a lo más viejo:

- 2026-12-23 16:35 — A Male se le cortó conejito: el wifi de la note, probable (L0-01, L1-12, L1-13)
- 2026-12-23 14:05 — Elegir la skin en conejito: carta `skins` (Quick Skin 5.0.3), publicada (L1-05, L1-06, L1-49)
- 2026-12-23 13:45 — La notebook de Male: se maneja por SSH y tiene conejito listo (L0-16, L1-04, L1-26, L1-36)
- 2026-12-17 10:21 — Conejito sin trabas, medido con los dos juegos reales (L1-14, L1-37, L1-26)
- 2026-12-16 01:08 — Vegeta vuelto a como estaba antes de jugar esta noche, por decisión de Fran (L1-38)
- 2026-12-16 01:00 — Vegeta reiniciado con los arreglos; una congelada de 36,6 s al volver a entrar (L1-14, L1-37)
- 2026-12-16 00:40 — Vegeta con los tres adentro, medido en vivo; el reinicio quedó armado y SIN correr (L1-14, L1-37)
- 2026-12-15 noche — Kit de máquina invitada rearmado con Prism 9.4 para la notebook nueva de Agus (L0-16, L1-04)
- 2026-12-15 19:45 — Vegeta: la causa del atraso al explorar, CONFIRMADA y arreglada en el server (L1-14, L1-37)
- 2026-12-06 17:05 — Enemigos de otros tipos en Apretundo y Conejito (L0-03, L1-14, L1-37)
- 2026-12-06 15:20 — Vegeta ARREGLADO, Conejito revisado (L1-14, L1-37)
- 2026-12-06 13:45 — El atraso: CAUSA REAL y Apretundo ARREGLADO (L1-14, L1-37). Corrige el bloque de abajo:
- 2026-12-06 — El atraso de 10 s de Fran en Apretundo (L1-14, L1-37): causa CONFIRMADA, arreglo en curso
- 2026-12-05 23:10 — Kit de máquina invitada en casa (la notebook de Agus; L0-16, L1-04): armado y servido
- 2026-12-05 22:12 — Abrir, cerrar y apagar: PROBADO en vivo (`97842da`)
- 2026-12-05 noche — LLUVIA DE IDEAS: el plan queda en pausa hasta que Fran elija camino
- 2026-12-05 noche — el exe terminado, a medias (tope semanal)
- 2026-12-05 — El exe es el único dueño de la puesta al día (plan, incremento 1)
- 2026-12-05 — Terror para Joaqui
- 2026-12-05 — V2: el Doctor del cliente
- 2026-12-05 — V2, 16 §5.5: dos programas abiertos, juego abierto, ZeroTier caído
- 2026-12-05 — V2, tramo 2a: el rojo 2 de V1 (`options.txt` roto) arreglado y probado
- 2026-12-05 — V2, tramo 2b: el nombre de Male, «malita:3», anda (rojo 1 de V1, medido)
- 2026-12-05 — V2, tramo 2c: la Casa arranca sola con la note (rojo 3 de V1)
- 2026-12-05 — V2, tramo 2d-e
- 2026-12-05 — V2, la red: el respaldo de la red de casa rediseñado y publicado
- 2026-12-05 — V2, el semáforo: HECHO y publicado (`EB640E6ADF…`)
- 2026-12-05 — V2, el Doctor v1: HECHO y publicado (programa `E656C7AE62…`)
- 2026-12-05 — V2, casos de §5.5: la puesta al día (publicado `67C6CEF900…`)
- 2026-12-05 — V2, paso 1: la red se queda en ZeroTier
- 2026-12-05 — V1 HECHA: el banco de la noche mide en frío (no arregla)
- 2026-12-05 — plan v2, nada fabricado

Y de las fases 1 y 2: lo confirmado, las hipótesis y los callejones sin salida.
