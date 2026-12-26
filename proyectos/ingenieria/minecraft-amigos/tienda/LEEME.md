# La tienda de mods (fase 2)

## Cómo se le agrega algo a la app

Fran: «preparalo para recibir nuevos pedidos, quiero una arquitectura modular que me sirva integrar facil». Cada cosa tiene **un** lugar; lo demás la encuentra solo. Las páginas (`web/`) se ven al recargar;
un `.py` nuevo de `PARTES` también; un `.py` ya cargado pide reiniciar la Casa de la note, y `Lanzador.cs`, publicar.

| Quiero… | Qué se toca | Lo que sale solo | Cómo sé que quedó |
|---|---|---|---|
| **Una opción del mundo o del juego** | un renglón en `web/opciones.json` (`mundo` o `estilo`): `id`, `t`, `tipo`, `clave` o `valores`, `que`, `ojo`, `vale` | el control, el globito, Guardar, validarla y escribirla. Si es del juego y es una clave nueva, además `OPCIONES` en `Lanzador.cs` | `python opciones.py` en VERDE, y un caso en `probar_app.py` |
| **Un botón con su explicación** | el botón en su página, con `${cosa('mi-boton')}`, y el texto en `web/cosas-<parte>.json` (`t`, `que`, `ojo`, hasta 150 letras) | el globito, con mouse y con teclado | `opciones.py` nombra el que falte |
| **Un dato o una acción nueva** | un módulo `app_<parte>.py` con `get(m, que, q)`, `post(mid, que, p, log)` y `LIBRES` (lo que puede el que no es dueño), y su nombre en `PARTES` de `app.py` | la dirección `/api/app/<mundo>/<que>`, el 403 al que no es dueño y el error dicho en criollo (`mundos.Error`) | un caso que mire el efecto y una rotura que dé rojo |
| **Un bloque en Jugar** | su dato en `app_vida.py` y su dibujo en `web/jugar.html`; si no tiene nada para decir, no aparece | que se actualice solo | `probar_vida.py` |
| **Una pestaña** | `web/<nombre>.html` (arranca con `abrirPagina('<nombre>', …)`), su nombre en `PESTANAS` y su globito en `Lanzador.cs` | el mundo y el jugador elegidos, los colores, el índice, el borrador | `capturar.py` para mirarla; pide publicar |
| **Un mod** | desde la app: Mods, Todos, buscarlo, «Buscar en Modrinth», «Traer». Para dejarlo con texto en castellano y familia: una carta en `datos/curado.json` y `python catalogar.py` | las dependencias, la ficha, las barras, los choques | «Probar y poner en el mundo» lo prueba entero antes de tocarlo |
| **Una combinación** | un bloque en `combos` de `datos/curado.json`, con `concepto` (`es`, `no_tiene`, `balance`) y sus cartas; `"oculta": "por qué"` la saca de la app sin borrarla. Se ofrecen de 4 a 8 | sus barras, la cuenta de mods y la memoria | `python aspectos.py --calibrar`, y `probar_combos.py <id>` |
| **Un jefe o un monstruo en la perilla** | su carta, en el escalón que le toque de `dificultad` (`datos/curado.json`) y en todos los de arriba | que la perilla lo ponga y lo saque | `aspectos.py --calibrar` avisa si quedó afuera, o si en «Justo» pusiste uno que aparece solo |
| **Un shader o una textura** | desde la app: Estilo, «Sumar un shader…» (el dueño) | llega a todas las compus, apagado | — |
| **Una fiesta** (como Navidad) | un renglón en `FIESTAS`, en `web/caras.js`; se mira con `?hoy=2026-12-31` | los dibujos en las cinco pestañas | `probar_vida.py` |

**Reglas que no se saltean:** todo lo que se puede tocar dice qué hace y qué tener en cuenta; lo que facilita el juego va marcado; lo que cambia el mundo lo exige la Casa, no la página; y las pruebas van de a una,
por `python turno.py python <prueba>`. **Publicar** es `lanzador/compilar.ps1`: el orden y la vuelta atrás, en `docs/30-reparto-app.md` §7.

**Dos versiones, un solo código** (L1-01, L1-20): cada proceso atiende una, elegida por `TIENDA_VERSION` (`perfil.py`).

| Versión | Página y pack | Server de la tienda | Datos | Fuera del repo | Instancia |
|---|---|---|---|---|---|
| 1.21.1 NeoForge (principal) | `abrir-tienda.bat`, `:8765` | `iniciar-server-tienda.bat`, `:25568` | `datos/` | `MinecraftServer\tienda\` | «Tienda 1.21.1» |
| 1.21.4 Fabric (el mundo con Agus) | `abrir-tienda-1.21.4.bat`, `:8766` | `iniciar-server-tienda-1.21.4.bat`, `:25569` | `datos-1.21.4/` | `MinecraftServer\tienda-1.21.4\` | «Tienda 1.21.4» |

Cada página tiene arriba el botón para pasar a la otra. Por consola, la 1.21.4 es la misma orden con
`$env:TIENDA_VERSION='1.21.4'` antes. El mundo de Fran y Agus (`MinecraftServer\agus-1.21.4`, `:25566`) **no** es de
la tienda: su pack sigue siendo `pack/agregar.txt` + `armar_pack.py`; la combinación «El mundo con Agus» de la tienda
es ese mismo pack, con un mundo propio en el server de la tienda.

| Archivo | Qué hace | Requisitos |
|---|---|---|
| `abrir-tienda.bat` | abre `tienda.py` (página + pack en `:8765`) y el navegador | L0-02, L1-07..09 |
| `tienda.py` | la página (por mundo: la abre Minecraft.exe con `?mundo=<id>`), `/api/catalogo`, `/api/armar` (POST, siempre de un mundo: detalle en `docs/14-mapa.md` §2), `/api/estado`, `/pack/...` | L1-02, L1-49, L1-51 |
| `armar.py` | resolver (núcleo + cartas + dependencias), castigos, cache con SHA-1, server de prueba, publicar; `--server` pone al día el server de la tienda | L1-05, L1-06, L1-10 |
| `mundos.py` (S2) | el registro `MinecraftServer\tienda\mundos.json`: un server por mundo, crear, respaldar y volver al de ayer, apartar, prender y apagar con aviso de memoria; `python mundos.py` los lista (detalle y API: `docs/14-mapa.md` §2) | L1-38, L1-49..L1-52 |
| `relevo.py` + `casa_pc.pyw` | un mundo que se prende en la note o en la PC, en una sola a la vez: el testigo, el pase verificado por SHA-1, a cuál se le pide prender; la Casa de la PC (`docs/25-un-mundo-dos-casas.md`) | L1-16, L1-53..L1-57 |
| `nube.py` | Drive como tercero: el mundo y su testigo quedan ahí cuando nadie lo usa (`python nube.py prender`, una vez; `docs/25` §5) | L1-58 |
| `siempre.py` | los mundos de `"siempre"` en `casa.json` quedan prendidos por tiempo indefinido en esa máquina: los levanta si se caen o si reinicia, y una vez por día los deja en Drive | L0-21, L1-16, L1-58 |
| `probar_siempre.py` | lo de arriba, con las Casas de juguete: caída, corte de luz, sin internet, apagado a mano, la otra máquina se lo lleva, la copia del día; y su rojo | L1-58 |
| `probar_relevo.py` | dos Casas de juguete con cortes de luz, respuestas perdidas, sin internet y azar, sin Drive y con Drive (una carpeta): el testigo nunca en dos y una sola historia; `--nube`, `--sabotaje` | L1-55..L1-58 |
| `probar_jugar.py` | JUGAR de punta a punta con un Prism de mentira (no abre el juego ni toca las instancias) | L1-13, L1-59 |
| `perfil.py` | las dos versiones: Minecraft, cargador, puertos, carpetas y nombre de la instancia | L1-01, L1-20 |
| `catalogar.py` + `modrinth.py` | arma `catalogo.json` desde la base (1.21.1: la instancia Better MC 5; 1.21.4: «Nuevo 1.21.4»), por SHA-1, y los extras de `curado.json`; una dependencia de la base sin versión suelta queda en `deps_adentro` (viene dentro del mod) | L0-03 |
| `datos/curado.json` (y `datos-1.21.4/curado.json`) | cartas en castellano, familias, núcleo, combinaciones, lista de castigos, `deps_faltan` (dependencias que el mod pide al arrancar y Modrinth no declara) y `lado_forzado` (un mod que Modrinth marca de un solo lado y otro lo pide en los dos: Fusion, para Rechiseled) — lo único que se edita a mano | L1-06, L1-07, L1-08, L1-09 |
| `datos/locales.json` | los 20 jars de Better MC 5 que no están en Modrinth | — |
| `sincronizar.ps1` | el sincronizador de antes (iguala `mods/` al pack genérico por SHA-1). Ningún comando previo de un mundo lo llama desde el 2026-12-05 (el dueño es el exe); queda para la tienda 1.21.4 y para la prueba de `options.txt` | L1-03 |
| `verificar-instancia.ps1` | compara una instancia contra el pack de su mundo y su comando previo contra la línea que dice `Minecraft.exe --linea-previo <mundo>` (`-Mundo` obligatorio; 0 igual, 1 distinto, 2 sin pack o sin la línea) | L1-03, L1-04 |
| `crear-instancia.ps1` | `-Mundo <id>`: la instancia del mundo en el Prism de esta máquina, hecha por `Minecraft.exe --preparar` (memoria, comando previo) y su primera puesta al día; `-Version 1.21.4` crea «Tienda 1.21.4» (Fabric, `:25569`, otra Casa) como era | L1-04, L1-26 |
| `comando-previo.ps1` | `-Mundo <id>`: deja la memoria y el comando previo de la instancia (`Minecraft.exe --preparar`; con Prism cerrado) | L1-04 |
| `probar_previo.py` | el comando previo de Prism, sobre una copia de Apretundo: la línea se parte como la parte Prism, un jar sacado vuelve, la línea vieja da rojo, la de otro mundo no trae el jar, sin Casa sale 0 sin tocar `mods/`, el programa cura una instancia real | L1-03, L1-04, L1-26, L1-50 |
| `iniciar-server-tienda.bat` | prende el server de la tienda (25568) con lo último publicado, y el pack (8765) si estaba apagado | L1-12, L1-13 |
| `probar_red.py` | prende el server, prueba desde la PC el 25568 por ZeroTier y por la red de casa (con un puerto de control) y lo apaga con `stop` | L1-12, L1-13 |
| `biblioteca.py` | guarda en `C:\Games\Minecraft-mods\<familia>` de la PC **cada** jar del catálogo (baja al cache lo que falte), por SHA-1; `--solo-verificar` sólo mide | L1-11 |
| `paquete-kevin/` | instalador de doble clic para la compu de Kevin | L1-17 |
| `probar_opciones.py` | corre el `sincronizar.ps1` real sobre una instancia de juguete: `options.txt` sigue legible para el juego (C1 lista sana, C2 línea ya rota que se aplana) y el `sincronizar.ps1` de antes del arreglo da rojo «elemento no string» (S1; rojo 2 de V1) | L1-03, L1-26 |
| `casa-al-iniciar.ps1` + `casa_sola.pyw` | la Casa (:8765) arranca sola al iniciar sesión en la note: tarea `mc-casa` (sin ventana, también con batería, reintenta 3 veces; salida en `MinecraftServer\tienda\casa.log`). `-Instalar`, `-Desinstalar`, `-Probar` (con la Casa apagada la corre por el Programador y mide :8765) y `-Sabotaje` (tarea aparte con el lanzador roto: rojo «no contestó») | L1-36, L0-10 |
| `firewall-privado.ps1` | mide (sin permisos) si java delta, python y pythonw 3.11 entran con la red en perfil Privado; `-Arreglar` pide el permiso de administrador y les suma Privado; `-Sabotaje` corre la medición sobre una copia sin Privado (rojo) y con Privado (verde) | L1-12, L1-13 |
| `probar_semaforo.py` | el semáforo del programa (`Minecraft.exe --semaforo`, sin ventana: escribe `semaforo.txt`, sale 0/1) compilado aparte: C1 control en la note, S1 «Malita :3» rojo por el espacio, S2 la Casa apagada rojo (y la vuelve a prender la tarea), P1 en la PC por SSH (llega por ZeroTier y aprende `casa-red.txt`) | 16 §5.4, L1-13, L1-36 |
| `doctor.py` | el Doctor v1: de un log que falló, el mod y el motivo (carga de NeoForge, dependencia que falta, mixin, sospechosos del cuelgue; si no, los marcos `modid@` y los jars que traen los paquetes del error). La Casa lo sirve en `GET /api/doctor/<mundo>` (el server; el programa lo muestra si no prende) y `POST /api/doctor/<mundo>` con el log del juego que revento (el cliente: busca entre los jars del pack de ese mundo) | 16 §5.5 |
| `probar_doctor.py` | el Doctor contra fallas reales: Cataclysm sin LionfishAPI (`cataclysm`), la línea real del choque Cosmicore + Galosphere contra los jars del cache (sólo `cosmicore-1.0.0.jar`) y un log sano (nada); por HTTP contra la Casa viva: D4 una clase real de Galosphere en apretundo (su jar), D5 Cosmicore en apretundo, que no lo trae (nada), D6 un mundo que no existe (404) | 16 §5.5 |
| `probar_aldia.py` | la puesta al día de JUGAR sin ventanas (`Minecraft.exe --al-dia <mundo> <carpeta>`, compilado aparte) sobre una carpeta temporal: A1 en frío (todos los mods con su SHA-1), A2 un jar a medias se vuelve a bajar, A3 en caliente dentro de los 15 s | L1-03, L1-26, L1-50, 16 §5.5 |
| `probar_vigia.py` | el Doctor del cliente del lado del programa (`Minecraft.exe --vigia <mundo> <.minecraft> <seg>`, compilado aparte, sin ventana: escribe `vigia.txt`), simulando en disco lo que hace el juego, contra la Casa viva: V1 debug.log rotado y el error de Galosphere (su jar), V2 control el error es del debug.log viejo (nada), V3 crash report nuevo (el sospechoso), V4 control rotado y sano (nada). Con el mutante que lee el debug.log viejo, V2 y V4 dan rojo | 16 §5.5 |
| `probar_unico.py` | dos programas abiertos: una copia del `Minecraft.exe` publicado, minimizada: U1 el segundo sale y el primero sigue, U2 control (uno solo queda abierto), U3 el Mutex `MinecraftCasa-Lanzador` tomado por otro proceso hace salir al programa; no corre si hay un `Minecraft.exe` de alguien abierto | 16 §5.5 |
| `probar_azar.py` | 200 selecciones de cartas al azar (semilla fija) por las barreras 1 y 2 (`armar(..., hasta='jars')`): cada una da ok o motivo, nunca excepción; controles de rechazo (choque Cosmicore + Galosphere, castigo Tough As Nails) con su motivo; lo publicado de Fran igual por SHA-1 | 16 §5.5, L1-21..L1-23 |
| `probar_contrato.py` + `datos/contrato.json` | el contrato Casa ↔ programa: K1 cada campo que lee `Lanzador.cs` está en el contrato, K2 la Casa viva manda los campos de las 5 respuestas; S1 «puerto» renombrado en `/api/mundos` y S2 el programa leyendo un campo nuevo, los dos rojos nombrando el campo | 16 §5.5 |
| `probar_nombre.py` | qué nombres de jugador acepta el server, por el efecto: levanta un NeoForge 1.21.1 descartable (sin mods, :25597, RCON con clave al azar), entra con un cliente mínimo hasta «joined the game» y prueba `op` y `tp` con y sin comillas; controles «Malita :3» rechazado y «malita_3» adentro (rojo 1 de V1) | L1-13, R-01 |
| `probar_tienda.py` | sabotajes y controles (S1 castigo, S2 dependencia faltante —1.21.4: Mutant Monsters sin Puzzles Lib—, S3 instancia distinta, S4 sin pack) | L1-03, L1-06, L1-10 |
| `probar_sin_publicar.py` | arranca una combinación o unas cartas en el server de prueba sin tocar lo publicado | L1-05 |
| `probar_combos.py` | cada combinación que ofrece la app por todo el camino de «Probar y poner» (server con su tick y juego hasta el menú), cortado justo antes de publicar; y los seis biomas de siempre en Full Minecrafty | L1-05, L1-24, L1-29, L1-37 |
| `verificar_cartas.py` | cada carta en una subfamilia de su familia y con 2-3 fotos (`--sabotaje` exige el rojo) | L1-18, L1-19 |

Fuera del repo (pesa): `C:\Users\frans\MinecraftServer\tienda\` con `cache\`, `publicado\`, `prueba\`,
`server\` y `neoforge\` (NeoForge 21.1.267); `C:\Users\frans\MinecraftServer\tienda-1.21.4\` igual, con `fabric\` en
vez de `neoforge\` (el lanzador oficial de Fabric 0.20.1 y lo que baja; se arma una vez con
`python armar.py --preparar-fabric`, y si se le da un server Fabric que ya anda —`C:\Users\frans\MinecraftServer\agus-1.21.4`—
copia de ahí, sólo leyendo, lo que ya bajó de Mojang).

Sumar un mod a la tienda: agregarlo a `extras` y a una carta en `datos/curado.json` (con su `familia` y su `sub`,
una de `subfamilias`), correr `python catalogar.py` (avisa si no existe o no tiene versión 1.21.1 NeoForge, y trae
sus fotos de Modrinth), `python verificar_cartas.py`, y armar una combinación que lo use: si el server de prueba no
arranca, no se publica. La página: sectores desplegables, subsectores adentro, y en cada carta «Ver fotos».
