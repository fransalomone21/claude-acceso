# Estado actual — minecraft-amigos

**Última actualización:** 2026-12-26 20:25 (conejito se prende desde la notebook de Male, con la PC y la note apagadas)

**2026-12-26 20:25 — Male puede prender conejito sola desde su notebook (manda sobre el bloque de las 18:40).** Pedido de Fran, saliendo: «necesito que male pueda abrir el server desde su notebook […] mínimo subí al drive el server actual».
- **Qué hay:** el server entero (mundo, mods, librerías, 2,4 GB) en la carpeta `conejito-server` del usuario de su notebook, con «Prender conejito» en el Escritorio: prende el server, abre el juego, y con ENTER guarda y apaga.
  El mismo zip, en su carpeta de `04 - TERCEROS` del Drive, `Minecraft - server de conejito/` (la ven sólo ella y Fran). Lo arma `paquete/server-suelto/armar.py`.
- **Confirmado:** los tres zips con el mismo SHA-256; en su notebook arrancó en 60 s, guardó y se apagó. **Sin probar:** el doble clic de ella con el juego abierto contra ese server (la prueba fue por SSH y sin juego), y que entre otro por ZeroTier.
- **Es una COPIA, no lleva el testigo.** El de conejito quedó en Drive (20:16) y la PC, apagada; `siempre` no lo levanta porque se apagó por el programa. Si alguien toca JUGAR en conejito desde la PC o la note, abre la versión de las 20:16
  y quedan dos mundos. «Prender conejito» mira primero si ya está prendido en la PC o la note, y entra a ése.
- **Decidido (Fran, 2026-12-26 20:22): el mundo bueno es el de Male** hasta que él vuelva, el **2027-01-09**; su note y la PC no se usan antes. **Con cerrojo:** el testigo en Drive dice `male` (pase 28), y ni la note ni la PC lo prenden.
  Confirmado en la note (pedido por el programa: «el mundo lo tiene male y no contesta»); en la PC no, estaba apagada: lo lee de Drive al querer prenderlo.

**2026-12-26 18:40 — conejito corre en la PC y se cuida solo (L0-21, L1-16, L1-53, L1-55, L1-58, L1-59).** Pedido de Fran: «me voy de vacas y debe quedar andando durante tiempo indefinido ahi».
- **Confirmado:** el pase de la note a la PC tardó 53 s (pase 24); adentro, a la vez, `fran` desde la note, `male` desde la suya y `APRETIN1` (su hermano) desde la PC.
- **La PC no se suspende ni se reinicia sola:** `pc-siempre-prendida.ps1 -Aplicar` corrido por SSH, VERDE. Los parches se siguen instalando. Se deshace con `-Deshacer`.
- **Nuevo, `tienda/siempre.py`:** si el server se cae o la PC reinicia, la Casa lo vuelve a prender; si lo apaga una persona o se lo lleva la note, no se lo pelea. Una vez por día, vacío y de 5 a 9, lo apaga un momento para que quede en Drive
  (con el server prendido Drive no se actualiza nunca). Se elige con `"siempre": ["conejito"]` en el `casa.json` de la PC (el de antes, `casa.json.antes-siempre`).
- **Probado en juguete:** `probar_siempre.py` 9 de 9 y su rojo. **Puesto en la PC** sin cortar la partida: la Casa volvió en 11 s y el server siguió con el mismo proceso.
- **Sin medir en la PC de verdad:** que vuelva después de una caída, la copia del día en Drive y el reinicio de la máquina. `probar_relevo.py` entero, después de tocar `relevo.apagar`, tampoco.
- **Ojo, memoria:** la PC tiene 15,3 GB; con el server (2,5 GB, tope 6) y el juego de `APRETIN1` (4,6 GB) quedan 2,8 libres.
- **No lo cubre nadie:** un corte de luz. La placa (ASUS ROG STRIX B450-F GAMING II) tiene que quedar en la BIOS para prenderse sola al volver la luz; lo hace Fran.

**2026-12-26 17:45 — conejito con cinco cartas nuevas, publicado y prendido en la note (L0-03, L1-05, L1-06, L1-07, L1-49).** 117 mods, 102 en cada compu.
- **Sumado:** `conejos-companeros` (Pet Bunny 1.5.2 y el arreglo de los conejos trabados), `conejos-granero` (Barnyard Buddies 0.7.1), `acariciar` (PatPat 1.3.1), `sombreros` (Simple Hats 0.4.1) y `peluches` (Plushie Buddies 1.0.3).
  Las eligió la sesión, de los cinco recomendados en `docs/27`, por el pedido de Fran («quiero agregar algunos mods de conejitos»).
- **Confirmado:** prueba de server (tick 1,5 ms de mediana) y de cliente (139 s al menú) en verde; publicado en 226 s; respaldo de antes en `respaldos\conejito\20261226-174124`.
- **Male, confirmado:** su programa se había cambiado solo a `480E4910F2`; bajó los 5 mods y el juego se le abrió por SSH.
- **Ojo:** Pet Bunny ayuda (mochila de 36 lugares, algunos conejos pelean): está marcado «Lo hace más fácil», ganada. Sacar cualquiera de estas cartas borra del mundo sus bichos y sus cosas.
- **Sin poner:** Bunny Land y el jardín de conejos (sólo en CurseForge), la liebre saltadora, y las texturas «Corazones con orejas» y «Aldeanos conejo». La PC no contestaba por SSH: se pone al día al apretar Jugar.

**2026-12-26 01:40 — La PC al día y lo que quedaba de lo aprobado, hecho (L1-08, L1-11, L1-27 a L1-29, L1-34, L1-36, L1-43 a L1-48, L1-84).** Programa `480E4910F2`, versión 202612260434 (antes `EE2596447B`).
- **PC, confirmado:** tiene el código de hoy; su cuidador, reiniciado, se quedó con la Casa que ya estaba; el programa se cambió solo en 1,6 s **desde el mismo viejo que tiene Male**, y después en 0,8 s; semáforo todo en verde;
  biblioteca de mods 414 de 414; el repo y el perfil, al día.
- **Sin internet (L1-34), un hueco que nadie había probado:** las compus bajaban los mods de Modrinth aunque estuvieran en casa. Ahora, en casa salen de la notebook, y si uno no contesta se le pide al otro. **Medido en la PC:** 109 archivos, 199 MB, 4,1 s por el
  cable. `probar_aldia.py` 6 de 6, con su rojo.
- **Perilla «Qué tan peligroso»** (Tranqui, Justo, Bravo, Muy bravo) **y ocho combinaciones** que dicen qué son, qué no tienen y su balance. `aspectos.py --calibrar` en verde y sus siete roturas en rojo; `probar_mods.py` 14 de 14 en la ventana.
  **Las ocho, enteras en server y en juego** (`probar_combos.py`); Full Minecrafty genera los seis biomas.
- **Descubierto:** Terralith y Oh The Biomes We've Gone andan juntos en Apretundo, con 90 cartas, y **se caían en el Mega pack, que es una parte de ésas** (Feature order cycle). Quedó sin Terralith; si pasa con otra lista, el rechazo ahora lo dice en criollo.
- **Mapa en 3D, los primeros dibujos en la Casa de verdad:** Apretundo 377 s y 30 MB; conejito 144 s y 38 MB. Mirados.
- **Texturas:** «Animaciones nuevas: agregados» quedaba abajo de «Animaciones nuevas» y no se veía; corregido. Los textos de shaders y texturas, contra la página de cada autor (`docs/31`).
- **conejito:** guardado en Drive (pase 22), con la última copia también en la note y en la PC. Nadie adentro.
- **Sin medir:** la notebook de Male (apagada); `celu.html` desde un teléfono (desde la PC, por la red de casa, abre); armar un mundo con el cable de internet sacado (L1-33); el paquete en una compu nueva.
- **Espera el sí de Fran:** los requisitos v0.7.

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

## Lo de antes

Entero en [`docs/bitacora.md`](docs/bitacora.md): se busca ahí por palabra, no se lee entero. Qué hay, de lo más nuevo a lo más viejo:

- 2026-12-24 22:15 — La app nueva: cuatro pestañas de cinco hechas y probadas en juguete, sin publicar a esa hora (L0-23, L1-75, L1-76, L1-77, L1-61, L1-58)
- 2026-12-24 18:05 — Que la PC no se apague sola mientras hostea conejito (pedido de Fran; L1-16, L1-58): a medias
- 2026-12-24 17:55 — Entrar desde la note a conejito prendido en la PC, con el juego de verdad: anda (L1-59, L1-55, L1-57)
- 2026-12-24 17:15 — El programa nuevo está PUBLICADO, y conejito y Apretundo quedaron sin lo que ayudaba gratis (L1-36, L1-03, L1-49, L0-03)
- 2026-12-24 16:25 — conejito se abrió en la PC DE VERDAD con la Casa de la note apagada (L1-58, L1-56, L1-61), con la llave propia de Google
- 2026-12-24 15:35 — Drive como tercero ANDA con conejito de verdad (L1-58, L1-61), la PC tiene su Casa (L1-16) y la app se actualiza sola
- 2026-12-24 13:20 — Prender y apagar desde Minecraft.exe, la página de mods adentro y el testigo note ↔ PC (L1-53 a L1-60;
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
