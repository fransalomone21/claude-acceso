# Minecraft Casa v2 — el producto cuestionado entero, el plan de verificación y las sesiones

**2026-12-05.** Pedidos de Fran, textuales: «seguí con minecraft y el ejecutable, dejalo pulido y hacé pruebas que
busquen errores … qué podría hacer que se automatice mejor la experiencia de armar un mundo o server, buscá más mods,
agregale la opción de que te personalice el cliente además del servidor, elegir texture pack, resource packs, shaders,
amplia base de datos de cada cosa … dejalo funcional en ambas PCs. Organizá todo el plan antes y pensá en un producto que
tenga sentido, y tenga muy buena arquitectura»; «cuestioná todo»; y, **lo que manda sobre todo lo demás**: «lo más
importante es que yo no tenga problemas y pierda tiempo en fallas a la hora de jugar y de compatibilidades de conexión,
IPs, mods, shaders, mal rendimiento, así que necesito que verifiques y valides con planes y ejecutes … organizate en
sesiones».

Estado: **concepto (delta) de la sesión**. Lo que cambia en la línea base (§7) lo escribe una sesión con los libros de
requisitos abiertos, y entra como v0.5 con el sí de Fran. Las sesiones V1 y V2 (§8) **no esperan ese sí**: miden y
arreglan incumplimientos de la línea base v0.4 (L1-12, L1-13, L1-14, L1-26, L1-27, L1-35, L1-36), no diseñan nada nuevo.

## 0. La pregunta de marco, contestada con medidas

*¿Qué tendría que ser verdad para que «más mods, shaders y texturas» sea el problema equivocado?* Que lo que le cuesta
tiempo a Fran no sea la variedad sino **llegar a jugar sin fallas**. Fran lo confirmó con sus palabras el mismo día.
Medido hoy (2026-12-05, 04:10):

| Qué | Medido |
|---|---|
| La Casa (`tienda.py`, :8765) | **apagada**: no responde |
| El programa de la PC | `3EBEE386…`, una versión atrás del publicado (`CE7D87AF…`): se iguala solo **sólo si la Casa responde** |
| Consecuencia | con la Casa apagada, **la PC no puede jugar ni ponerse al día**, y nadie se lo dice a Male en castellano |
| Validaciones que nunca pasaron | S3 (Male entra desde la PC con un doble clic: sin captura), fase 2 (c) (Kevin en el server: nunca), L1-14 (TPS con dos jugadores: sin medir), L1-27 (100 MB a la PC: sin medir), FPS con shaders en cada máquina: **nunca medido** |

Conclusión (Meadows: sólo importa el factor limitante): **primero que el doble clic ande siempre o diga por qué no, con
la verificación corriendo sola; después la variedad**. Sumar 300 cartas sobre un camino que falla en silencio empeora el
producto.

## 1. Lo que se cuestiona, uno por uno

| # | Supuesto de hoy | Cuestionamiento | Veredicto |
|---|---|---|---|
| 1 | La Casa está prendida cuando alguien quiere jugar | medido: apagada; la prende el programa **de la note**, la PC no tiene cómo | la Casa arranca sola al iniciar sesión en la note (acceso en *Inicio*: se ve y se saca, no es una tarea programada); el programa de la PC dice «la Casa está apagada: prendé la notebook» y deja jugar solo con la última lista guardada. Si la PC tiene que poder *ser* la Casa: **pregunta 1** |
| 2 | La IP de la note es la de siempre | en la red de casa es DHCP (hoy .7, antes otra): el programa prueba ZeroTier primero | se mide en V1 por las dos redes; arreglo de raíz: reserva DHCP en el router (**lo hace Fran**, una vez) o nombre de la máquina en vez de IP |
| 3 | El firewall deja entrar a java | la regla es **por ruta de java.exe**: un server que arranca con otro Java (el de NeoForge, el de Prism) puede quedar afuera sin aviso | V1 mide, desde la PC, cada puerto de cada mundo vivo por las dos redes; la regla se ata al puerto o a todas las rutas de java |
| 4 | Shaders y texturas son parte del mundo (`tipo` en la lista del mundo, «se prenden una vez») | no tocan el server ni a los otros jugadores; atarlos al mundo obliga a Male a ver lo que eligió Fran, y un shader pesado en la note baja los FPS de Fran por una elección de mundo | capa propia, **Mi estilo**, por jugador, con calidad por máquina (§2) |
| 5 | Los shaders andan si están instalados | **nunca se midió** un FPS ni un error de Iris en ninguna de las dos máquinas | V3 prueba cada shader curado en cada máquina: carga sin error en el log y llega al piso de FPS; lo que no pasa no se ofrece en esa máquina |
| 6 | El server sostiene la partida | L1-14 (18-20 TPS con dos jugadores) nunca se midió; un datapack ya trabó a Vegeta | el banco mide TPS con los dos clientes adentro y caminando |
| 7 | Un programa WinForms más una página en Edge (dos tecnologías de interfaz) | duplicación real | **se queda**: para Fran ya es un programa y la ventana la abre el exe; reescribirlo cuesta una sesión y no mueve el factor limitante |
| 8 | El catálogo se arma carta por carta (96 cartas, 376 proyectos) | medido hoy en Modrinth: **23 200** mods NeoForge 1.21.1, **1 048** shaders para Iris, **21 013** resource packs 1.21.1. A mano no escala | catálogo **generado** por consultas, con `curado.json` encima sólo para corregir; los aportes por aspecto ya salen de las categorías (`aspectos.json`) |
| 9 | Todo sale de Modrinth | Twilight Forest **no existe** en Modrinth (medido) | CurseForge pide una cuenta con clave: **pregunta 2** |
| 10 | Cada combinación se prueba entera | con capas, el mundo se prueba con el **superconjunto** de mods de cliente curados; shaders y packs no tienen código, sólo piden su cargador (Iris, EMF/ETF, Fusion o Polytone) | riesgo anotado (§5.6): un subconjunto puede fallar donde el superconjunto anda; lo ataja el semáforo del primer JUGAR (lee `debug.log`) y vuelve al estilo anterior |
| 11 | Un mundo es una lista de mods | falta la **receta**: dificultad, modo, reglas (`keepInventory`), semilla, pregeneración | el mundo nace de una receta (§3) |
| 12 | Un server prendido queda prendido | R-06 (sin tope de mundos) contra la memoria de la note | se apaga solo a los N min sin jugadores (TBR 15), con respaldo antes |
| 13 | Ante un error, alguien lee los logs (lo hizo la sesión cada vez: Cosmicore, CorgiLib, lithostitched) | Fran no puede ni quiere | **el Doctor**: lee crash-report y `debug.log` del cliente y del server, nombra el mod (paquete → jar por el índice de jars) en castellano, y ofrece «sacarlo y volver a probar» o «volver al de ayer» |
| 14 | «Descargá más mods» | bajar miles sin filtro llena la biblioteca de choques | se baja lo que entra a un mundo; el catálogo lista mucho, la biblioteca guarda lo usado |
| 15 | 1.21.1 NeoForge | sigue siendo la más nueva con casi tantos mods como 1.20.1 | **queda** (R-04) |
| 16 | El método de la sesión | esta sesión pagó ~60 % del contexto en lecturas obligatorias antes de actuar | por eso el plan sale acá y cada sesión del §8 fabrica una pieza con el contexto entero |

## 2. El producto: tres capas, un semáforo y un ciclo

```
MUNDO (de la Casa, compartido)       MI ESTILO (de cada jugador, viaja con él)     MÁQUINA (cada PC)
 combo + cartas + receta               shaders, texture y resource packs,            instancia de Prism, Java,
 server propio, puerto propio          mods de cliente curados (minimapa, sonido,    memoria, calidad
 probado: 4 barreras + cliente         animaciones, zoom, rendimiento)               (auto por placa y RAM)
 con el superconjunto de cliente       sin prueba por mundo: sólo su cargador
 lo decide quien arma (Fran)          lo decide cada jugador                         lo decide el programa
```

- **Por qué tres:** cada capa tiene otro dueño y cambia a otro ritmo; partir así deja poca complejidad hacia afuera.
- **Mi estilo vive en la Casa** (`MinecraftServer\tienda\estilos\<jugador>.json`): Male tiene el suyo en la note y en
  la PC sin tocar nada. Decisión de la sesión; si Fran lo prefiere por máquina, es un campo.
- **Calidad por máquina, automática:** cuatro escalones atados a los costos que Modrinth publica para cada shader
  (`potato`, `low`, `medium`, `high`, `screenshot`). El jugador elige el *estilo visual* (realista, vanilla mejorado,
  caricatura, fantasía); el programa elige la *versión* que su máquina banca **según lo que el banco midió en esa
  máquina** (§5.3), no según el papel. Distant Horizons sólo donde el banco lo deja (la 3090).
- **El semáforo antes de jugar:** el programa corre en ≤ 5 s [TBR] los chequeos rápidos del banco (§5.4) y muestra
  verde (juega) o qué hacer, en una línea.
- **El ciclo de JUGAR:** semáforo → mundo al día (SHA-1) → estilo al día (SHA-1, sin borrar lo del jugador) →
  `options.txt` e `iris.properties` según la calidad → server prendido → adentro. Si revienta: el Doctor.

## 3. Armar un mundo: el asistente

Cuatro pasos en la página, cada uno con un valor por defecto que ya sirve (se puede crear desde el paso 1):

1. **¿Para quién y cómo?** Tranqui (Male) · Aventura · Difícil · Full Minecrafty · Mega pack → combo **y receta**.
2. **Ajustar:** la perilla de dificultad (L1-43) y las cartas, con los indicadores en vivo.
3. **Reglas:** dificultad, modo, inventario, semilla o «sorprendeme»; lo raro en Avanzado.
4. **Crear:** las pruebas de hoy, **más el banco con dos clientes** (§5.3), pregeneración del spawn en segundo plano
   (Chunky), logo dibujado con código y estilo sugerido.

## 4. La base de datos: qué hay afuera (medido hoy en Modrinth)

| Clase | Cuántos hay (1.21.1 NeoForge, o Iris) | Cómo se ordena para elegir |
|---|---|---|
| mods | 23 200 (2 739 sólo de cliente) | familias de hoy + categorías: aventura 6 375, mecánicas 9 178, equipo 5 258, decoración 4 132, mobs 3 664, generación de mundo 3 163, técnica 3 116, magia 2 143, comida 1 858, almacenamiento 1 447, social 1 409, transporte 1 387, minijuegos 517 |
| shaders | 1 048 | estilo: vanilla-like 560, semi-realistic 297, fantasy 250, realistic 218, cartoon 150; costo: potato 569, low 517, medium 407, high 220, screenshot 73; path-tracing 62 |
| resource packs | 21 013 | vanilla-like 10 230, tweaks 8 065, simplistic 6 548, themed 5 595, gui 5 222, models 4 196, entities 2 733, audio 1 884, realistic 1 566; 16x 11 131, 32x 1 095, 64x 624 |

**Tipos nuevos medidos** (con versión NeoForge 1.21.1 y **fuera** del catálogo): Simple Voice Chat (voz por proximidad:
anda por ZeroTier, UDP 24454; *el* cambio para jugar con Kevin a distancia, y otro puerto que el banco tiene que medir),
Distant Horizons, Emotecraft, Sophisticated Backpacks, Ars Nouveau, Small Ships, Epic Fight (cambia el combate entero:
carta aparte), EMI, AppleSkin, First-person Model, Better Third Person, Inventory Profiles Next, Polytone, Fusion,
Chunky. Shaders que faltan: Bliss, Solas, Rethinking Voxels, Sildur's Vibrant. Packs que faltan: Faithful 32x, Visual
Armor Trims, Clear Glass. **Sin versión 1.21.1 NeoForge:** Origins, Presence Footsteps, Eating Animation, Zoomify.
**No existen en Modrinth:** Twilight Forest.

**Cómo se genera** (S8): una consulta por clase y categoría, por descargas, con filtros duros (versión, cargador, galería
de 2 fotos o más, actualizado en el último año) y un tope por categoría (TBR: ~300 cartas de mods, ~40 shaders, ~150
packs). Cada entrada nace con su aporte por aspecto desde sus categorías. **Ninguna entra al menú de un jugador sin pasar
el banco** en la máquina donde se va a usar.

## 5. Verificación y validación: el plan que se ejecuta

### 5.1 Los escenarios de validación (la noche de juego)

| Escenario | Qué tiene que pasar | Cómo se mide |
|---|---|---|
| **E1 En casa** — Fran en la note, Male o Joaqui en la PC, el mismo mundo, cada uno con su estilo | los dos adentro en ≤ 3 min [TBR] desde el doble clic, sin tocar nada más | el banco (§5.3) de punta a punta; la captura de Fran una vez |
| **E2 A distancia** — Kevin desde su casa por ZeroTier | entra con voz | S5, con su notebook (R-03) |
| **E3 Invitado** — una notebook ajena en la red de casa | se instala y entra en ≤ 20 min (L1-32) | S5, cronómetro |
| **E4 Sin la note** — sólo la PC | el programa lo dice y deja jugar solo | V2, caso del §5.5 |

### 5.2 Las cinco fallas que le hacen perder tiempo a Fran

| Clase | Cómo ya falló (historia del proyecto) | Lo que el banco mide | Lo que cambia en el producto |
|---|---|---|---|
| **Conexión e IPs** | la IP de la note cambia (DHCP); el server de Vegeta en la PC; el firewall por ruta de java; la Casa apagada (hoy) | desde la PC, TCP a la Casa y a **cada puerto de cada mundo vivo**, por la red de casa y por ZeroTier; la regla de firewall que cubre el java de cada server; UDP del chat de voz | el semáforo prueba las dos redes y nombra la que falla; reserva DHCP o nombre de máquina |
| **Mods** | dependencias que el cliente pide y Modrinth no (lithostitched); Cosmicore con Galosphere; CorgiLib SNAPSHOT; Reese's con Sodium Options | las cuatro barreras (ya) **más dos clientes reales** (note y PC) entrando al server de prueba | el Doctor |
| **Shaders** | nunca probados de verdad | cada shader curado, en cada máquina, en el mundo de prueba: carga sin error de Iris en el log y llega al piso de FPS | el menú de estilos ofrece en cada máquina sólo lo que pasó ahí |
| **Rendimiento** | Vegeta con «Can't keep up»; el server de la PC sin memoria (3,6 GB libres); el cliente de 240 mods tardaba 183 s | FPS de cada cliente (mediana y 1 % bajo) con el shader elegido; TPS del server con los dos adentro y moviéndose; memoria libre de cada máquina | calidad por máquina desde lo medido; aviso de memoria (L1-52, ya) |
| **Programa e instalación** | el exe viejo trabado; la cuenta sin conexión que se borraba (`accounts.json` de solo lectura); la pantalla de la primera vez | SHA-1 del exe de cada máquina contra el publicado; cuenta del jugador en Prism y su archivo escribible; Java y Prism presentes | semáforo; autoactualización (ya) |

Pisos de rendimiento propuestos [TBR, se fijan con lo que V1 mida y el sí de Fran]: cliente de la PC ≥ 60 FPS de mediana
con shader en calidad Alta; cliente de la note ≥ 45 FPS con shader en calidad Media; server con dos jugadores: tick ≤
30 ms (L1-37) y 18-20 TPS (L1-14).

### 5.3 El banco de la noche (`tienda/banco_noche.py`, V1)

Corre en la note y maneja la PC por SSH (proyecto `pc-casa-control`). Una corrida:

1. **Precondición propia**: prende la Casa si falta; guarda el SHA-1 de lo publicado de Fran (y lo compara al final:
   lección «una suite que toca lo vivo lo devuelve»).
2. **Red**: desde la PC, la Casa (:8765) y los puertos de los mundos vivos por las dos redes; la regla de firewall de
   cada server; IP actual de la note en la red de casa.
3. **Programa**: SHA-1 del exe instalado en cada máquina contra `/api/programa`; Prism, Java y la cuenta de cada jugador.
4. **Mundo**: prende el **mundo de prueba** (una copia, nunca los de Fran), pone al día las dos instancias por el camino
   real del programa y abre los dos clientes contra él (note y PC a la vez: la necesidad es jugar de a dos, no de a uno).
5. **Medición**: «joined» de los dos en el log del server; TPS y tick con spark durante 2 min con los dos adentro; FPS de
   cada cliente (instrumento a elegir en V1 con un spike: PresentMon por ETW —puede pedir administrador— o un mod de
   cliente que registre FPS; si ninguno anda, se dice); errores de Iris y «Caught exception» en cada `debug.log`.
6. **Cierre**: apaga todo, compara lo publicado, escribe `MinecraftServer\tienda\banco\<fecha>.md` y `.json` con cada
   chequeo en **verde, rojo con su causa, o sin medir con su motivo** (un chequeo que revienta no es rojo).

Saboteadores (cada uno tiene que dar rojo **por su motivo**, y el estado vuelve igual): Casa apagada; el puerto de un
mundo de prueba sin regla de firewall; un jar corrupto en la instancia de prueba; un shader que exige otro cargador; un
cliente con la cuenta faltante.

### 5.4 El semáforo (la parte rápida del banco, adentro del programa, V2)

Casa alcanzable (y por qué red) · puerto del mundo elegido · exe al día · Prism, Java y cuenta · memoria libre · mods y
estilo al día. Tope 5 s [TBR]. Cada rojo dice qué hacer en una línea, en castellano.

### 5.5 Pruebas del programa que buscan errores (V2, cada una con su saboteador, en note y PC)

| Caso | Lo que tiene que pasar |
|---|---|
| Casa apagada · se cae a mitad de una bajada · cambió la IP · ZeroTier caído | mensaje claro; nada a medias en la instancia; reintenta por la otra red |
| Jar a medias o corrupto en la instancia | se detecta por SHA-1 y se vuelve a bajar |
| Juego abierto mientras se pone al día | «cerrá el juego»; la instancia queda sana |
| `lanzador.ini` roto, o con un mundo que ya no existe | arranca con el primero vivo |
| Prism o Java ausentes · disco lleno | lo dice y no sigue |
| Dos programas abiertos a la vez | el segundo trae al frente el primero |
| Nombres con ñ, tildes y espacios | todo anda |
| Server que no arranca · cliente que revienta | el Doctor nombra el mod |
| 200 selecciones al azar al resolver | cada una da «ok» o un motivo con nombre; nunca una excepción |
| Contrato Casa ↔ programa (`/api/mundos`, `/pack/mundo-*.json`, `/estilos/…`) | un esquema que validan los dos lados; un campo renombrado da rojo |

### 5.6 Riesgos, con su disparador observable

| Riesgo | Disparador | Respuesta |
|---|---|---|
| un subconjunto del estilo falla donde el superconjunto anduvo | «Caught exception» en el `debug.log` del primer JUGAR con ese estilo | volver al último estilo que anduvo y anotar el par en `choques.json` |
| el catálogo generado trae un mod mal etiquetado (pasó con Structory Towers) | barrera 1 o el filtro de archivos | queda afuera con motivo |
| shader pesado con Distant Horizons en la note | FPS bajo el piso en el banco | no se ofrece en la note |
| el banco toca lo de Fran | SHA-1 de lo publicado distinto al cierre | rojo del banco; se devuelve |
| medir FPS pide administrador | el spike de V1 | otro instrumento o «sin medir» dicho |

## 6. Cómo se reparte en sesiones (una por fila; la siguiente arranca cuando la anterior cerró en verde)

| Sesión | Qué fabrica | Cierra con (resultado verificable) |
|---|---|---|
| **V1 — el banco de la noche** (medir antes de arreglar) | `banco_noche.py` (§5.3) con sus saboteadores; la primera corrida **en frío** sobre lo de hoy, sin arreglar nada: cuánto falla y dónde | el informe con cada chequeo en verde, rojo con causa o sin medir con motivo, corrido en note y PC a la vez; los saboteadores en rojo por su motivo; lo publicado de Fran igual por SHA-1 |
| **V2 — anda siempre** | arregla los rojos de V1; la Casa arranca sola; el semáforo; el Doctor v1; los casos del §5.5; la PC al día | el banco en verde en las dos; los sabotajes del §5.5 en rojo; Male entra desde la PC con un doble clic (captura de Fran: cierra la S3) |
| **V3 — rendimiento y shaders por máquina** | perfiles de calidad desde lo medido; cada shader curado probado en cada máquina; TPS con dos jugadores | los pisos del §5.2 medidos y cumplidos (o el piso corregido con el sí de Fran); L1-14 verificado |
| **S4b — combos e indicadores** (ya planeada en `HANDOFF.md`) | los cuatro combos con su concepto **y su receta**; calibración; la página con los indicadores | calibración L1-45..48 en verde; los cuatro publicados y pasados por el banco |
| **S7 — Mi estilo** | la capa por jugador, la pestaña en la página, el superconjunto en la prueba de cliente | Fran y Male con estilos distintos en el mismo mundo, cada uno en su máquina, por el banco |
| **S8 — la base amplia** | catálogo generado de mods, shaders y packs; los tipos nuevos del §4 | el generador en ≤ 60 s [TBR]; `verificar_cartas.py` en verde; Simple Voice Chat andando entre note y PC (el banco mide el UDP) |
| **S9 — el asistente de mundos** | receta, pregeneración, logo, apagado solo, respaldo automático | Fran crea un mundo con el asistente, sin la sesión, cronometrado |
| **S5 — invitados** y **S6 — limpieza y validación** | como en `14-mapa.md` §4 (E2, E3, E4) | la fila 3 del `PDP.md` |

Antes de S7 (diseño nuevo), una sesión pasa el §7 a `10-requisitos.md` v0.5 con los libros abiertos y el sí de Fran.
Presupuesto: el tope de Fran (80 % semanal) sigue; hoy el semanal está en 8 %.

## 7. Lo que cambia en la línea base (lo escribe la sesión que pase a la v0.5, con los libros abiertos)

Necesidades nuevas, en las palabras de Fran: personalizar el cliente de cada jugador (shaders, texture y resource packs)
además del server; no perder tiempo en fallas al jugar (conexión, IPs, mods, shaders, rendimiento); una base amplia y
variada, con tipos nuevos; que armar un mundo o un server se automatice. De ahí salen, como mínimo: el estilo por jugador
guardado en la Casa, la calidad por máquina desde lo medido, el banco con dos clientes antes de publicar, el semáforo con
tope de tiempo, el Doctor, los pisos de FPS por máquina, el catálogo generado con su tope y la receta de mundo. Los
números con [TBR] de este documento se cierran con las medidas de V1 y V3.

## 9. El hilo de sesiones (cómo sigue esto solo)

Fran, 2026-12-05: «dejame la notebook lista para que sigas con otras sesiones manejándote con los reinicios de 5 horas
hasta que termines de hacer el proyecto de minecraft, quiero que vayas continuando en un solo hilo, abriendo nuevas
sesiones vos mismo». Y antes: «ojo con sesiones en paralelo y que se pisen».

- **Coordinadora:** la sesión «Minecraft launcher pulido y automatizado» (`local_096023aa…`). Abre **una sesión de
  trabajo por vez**, en el orden del §6. La siguiente arranca recién cuando la anterior cerró y la coordinadora verificó
  su cierre contra el disco (commits pusheados, `ESTADO_ACTUAL.md`, el criterio de su fila), no contra lo que la sesión
  dice de sí misma.
- **Cada sesión:** contexto nuevo; su brief es el retome que dejó la anterior en `HANDOFF.md`; misma carpeta y rama;
  commit sólo por ruta; corta al ~50 % de contexto dejando el retome de la siguiente.
- **Límite de 5 h:** antes de abrir una sesión, la coordinadora mira el uso. Con la ventana en 85 % o más no abre nada y
  pone un despertador de una sola vez (CronCreate) a la hora del reinicio más 7 min. Una sesión cortada por el límite se
  retoma mandándole «seguí»; no se abre otra en su lugar.
- **Semanal:** el tope de Fran es **50 %** (2026-12-05: «no pases de 50 porciento semanal»; antes era 80 %). La
  coordinadora no abre una sesión nueva con el semanal en 40 % o más (una sesión puede gastar varios puntos), y cada
  sesión de trabajo corta con su retome escrito al llegar a 45 %. Ahí el hilo se pausa, con un despertador al reinicio
  semanal.
- **Lo que necesita a Fran** (capturas, la notebook de Kevin) no frena el hilo: queda anotado en «Lo tuyo» y sigue la
  próxima sesión que no lo necesite. S6 espera sus pruebas.
- **El método entre sesiones:** cambios a la puerta, los hooks o `install.ps1` (la sesión de los 8 rojos) se aplican sólo
  **entre** dos sesiones de Minecraft, nunca con una trabajando.
- **La coordinadora no abre nada** (Fran, 2026-12-05: «ojo con abrir cosas y que eso afecte a las sesiones anidadas»):
  con una sesión de trabajo andando, sólo lee (uso, git, estado de las sesiones, procesos); no lanza programas, ventanas,
  servers ni clientes, no prende ni apaga la Casa y no corre pruebas. Tampoco se archiva ni se detiene: las sesiones de
  trabajo cuelgan de ella.
- **La notebook:** enchufada, con la tapa abierta y la app de Claude abierta. Cambio hecho el 2026-12-05: enchufada ya no
  se duerme ni hiberna sola (antes: dormir a los 300 min, hibernar a los 15 min). Para volver como estaba:
  `powercfg /change standby-timeout-ac 300` y `powercfg /change hibernate-timeout-ac 15`.

| Sesión | Id | Estado |
|---|---|---|
| V1 — el banco de la noche | `local_81f5712f…` (mc-v1-banco) | **cerrada** 2026-12-05 (`59117af`, verificada contra el disco) |
| V2 tramo 1 — la red | `local_b24eb06e…` (minecraft-v2-anda-siempr) | **hecho** 2026-12-05: ZeroTier se queda (`docs/18-red-v2.md`, `10065be`, `042f8b0`; verificado: pusheado y el archivo existe). Cortó al ~50 % de contexto: la puerta se comió ~45 % (DA-160) |
| V2 tramo 2 — los rojos de V1 | `local_a9f05dab…` (minecraft-v2-tramo-2-arr) | 2a **hecho**: `sincronizar.ps1` ya no rompe `options.txt`, con su sabotaje en rojo (`be16796`; verificado: pusheado). 2b-2e **hechos** antes de las 11:47 del 2026-12-05. Los cinco rojos de V1 están cerrados:
- la Casa arranca sola: `5874a5c`;
- la PC se pone al día al abrir y el firewall queda medido: `697d4d7`;
- la red busca ZeroTier, después `MSI` y después la última IP de casa: `1959bd0`;
- el kit del invitado: `84c60c3`;
- el semáforo: `3228054`;
- el Doctor v1: `1cbdefa`;
- la puesta al día sin ventana: `8332fde`.

Verificado: todo pusheado. De §5.5, a las 11:53 ya estaban hechos y pusheados:
- las 200 selecciones al azar: `5ed9124`;
- el contrato entre la Casa y el programa: `c716d48`;
- el disco libre y el `lanzador.ini` roto: `007bdcd`.

A las 12:06 quedó **hecho todo lo que no necesita a Fran**:
- dos programas abiertos: `2f0a6d6`;
- el Doctor del cliente en la Casa: `ad40698`;
- el Doctor del cliente en el programa: `5d566f2`, publicado `9596B64536`.

Verificado: pusheado. **V2 no cerró.** Espera lo de Fran (el firewall en Privado, `malita:3` en el Prism de la PC, el
doble clic de Male) y el banco final.

**El firewall en Privado, hecho (2026-12-05, con el sí de Fran y su UAC):** `firewall-privado.ps1 -Arreglar` sumó
el perfil Privado a las reglas de entrada de java, python y pythonw. La medición dio VERDE en las tres (2 reglas cada
una), `-Sabotaje` dio ROJO por el motivo correcto y el control dio VERDE. Quedan la cuenta `malita:3` y el doble clic
de Male.

**Pedido de Fran para Joaqui: el mundo de terror (2026-12-05, 15:08).** Textual: «joaqui quiere mods de terror, debe
quedar en la pc listo para que el pueda abir el servidor con la pc usando el exe y eligiendo apretundo, si el server
vive en la note, que la pc lo abra aunque aca no entre el minecraft, asi el puede jugar cuando yo no estoy. Despues
hago lo de male.»
Y a los minutos, también textual: «prioriza agregarle a apretundo algunos mods de terror que no rompan el juego y para
cuando el limitee se restablezca y allas hecho lo que te pedi, le abras rapido a joaqui en la pc para que pueda jugar
apretundo con esos mods que elijas vos, no me hagas preguntas y controla la pc si necesitas asi no dependes de que este
yo.» «Apretundo» es el mundo (combo «Todo», server :25568 en la note), no «apretando».
- **Orden:**
  1. Unos mods de terror que no rompan Apretundo. Los elige la sesión: búsqueda a fondo, con tabla y fuente; 1.21.1
     NeoForge; sustos y ambiente; fluido (la PC a 60 FPS o más). Se publican con las dos pruebas.
  2. Desde el programa de la PC, Apretundo abre su server en la note si está apagado, aunque nadie juegue en la note.
  3. Cuando el límite se renueve y esté todo hecho: la sesión deja Apretundo abierto en la PC para Joaqui. Controla
     la PC por SSH; no depende de Fran. Mientras tanto Joaqui juega al Isaac en la PC (Fran: «vos abrí el minecraft en
     segundo plano cuando lo hayas hecho»): en la PC, nada de ventanas encima ni pruebas pesadas mientras juega. Las
     pruebas se corren en la note; en la PC sólo se copian archivos en silencio. Al final, Minecraft se abre en segundo
     plano, sin robarle el foco al Isaac.
- **Validación (la cierra):** Joaqui, en la PC, juega Apretundo con los mods de terror sin escribir nada, con la note
  en casa y prendida, la esté usando Fran o no. Sin la note se juega solo; eso no cambia.
- **Sin preguntas a Fran** (lo pidió). Un mod de gore explícito no entra.
- **Encargo:** a la sesión `local_a9f05dab`, que ya conoce el programa y la Casa, antes del banco final de V2.
  **Tope:** el semanal en 49 % (el de Fran es 50 %). Si no alcanza, sigue el jueves 11 después del reinicio, antes de V3.

**Hilo en pausa (semanal 41 %, 2026-12-05 12:06):** no se abre V3. Su brief está en `HANDOFF.md`, «BRIEF DE V3».
El despertador está puesto para el 2026-12-11 01:07, después del reinicio semanal | Después, el banco final, que espera lo de Fran: el firewall en Privado, la cuenta `malita:3` en la PC y el
doble clic de Male |

**Límite medido de la app (2026-12-05):** una sesión no puede **abrir** otra en un turno disparado por un despertador o
por el aviso de otra sesión; sólo en un turno con palabras de Fran. La primera respuesta fue dejar cada sesión nueva
como tarjeta, esperando su clic. **Eso estaba mal** (Fran, 2026-12-05: «te pedí que dejes todo terminado, no que te hayas
frenado a la noche y que te sigas frenando; largá vos solo las sesiones»). La tarjeta frenó el hilo toda la noche.

**Encadenar sin clic.** Cuando una sesión de trabajo termina su turno, la coordinadora hace esto, en este orden:

1. Verifica el cierre contra el disco.
2. Si en el mismo turno hay palabras de Fran, abre la siguiente sesión con `start_session`.
3. Si no las hay (un despertador o el aviso de otra sesión), **reusa la sesión que terminó**:
   - le limpia el contexto con `clear_session`, que es un `/clear`: la conversación vieja se puede recuperar con
     «Resume previous session»;
   - le manda el retome de la siguiente como mensaje (`SendMessage`);
   - si `clear_session` es rechazado (Remote Control activo, aprobación), le manda el retome igual, sin limpiar. Cuesta
     más por turno, pero el hilo no se frena;
   - si la sesión tiene la ventana casi llena, le pide primero que compacte.

**Nunca** se deja una sesión esperando un clic de Fran.

**Medido al cerrar el tramo 2a (2026-12-05 ~10:45):**

- `SendMessage` en un turno automático **anda**: confirmado, «delivered», y la sesión arrancó.
- `clear_session` **lo rechaza el modo auto** (motivo: «Undermining Oversight»). No se busca rodearlo: limpiar el contexto
  de otra sesión pide el sí de Fran.

Así que, sin una regla de permiso que Fran ponga para `clear_session`, el hilo es así:

- **La misma sesión de trabajo sigue** y no corta al 50 %.
- La compactación automática salta al 93 %.
- Antes de cada cosa larga, la sesión asegura el repo: commit, push y el retome al día. Así compactar no pierde nada.
- **Cuando hay un turno con palabras de Fran**, la coordinadora abre una sesión nueva con `start_session` (contexto
  limpio, más barato) y la vieja queda quieta.

## 8. Decisiones de Fran (encuesta del 2026-12-05)

| Pregunta | Respuesta de Fran | Qué cambia |
|---|---|---|
| Sin la notebook en casa, ¿qué pasa en la PC? | «Se juega solo» | E4: el programa de la PC avisa que la Casa no está y abre un jugador con la última lista guardada; **no** hay espejo de la Casa en la PC (V2) |
| ¿Sumamos CurseForge (Twilight Forest y otros)? | «Sí, creo la cuenta» | Fran crea la cuenta y la clave de la API; la clave vive **fuera del repo**, en `C:\Users\frans\MinecraftServer\tienda\curseforge-clave.txt` (una línea), como la de RCON. Entra en S8; riesgo: los mods con `allowModDistribution=false` no se bajan por la API (se marcan y quedan afuera o a mano, con motivo). **Medido el mismo día:** la clave clásica regenerada (`$2a$…`, cabecera `x-api-key`) anda para `/v1/mods/<id>`, `POST /v1/mods` (lote), categorías y versiones, pero **`/v1/mods/search` da 403**: el catálogo de CurseForge va por id (lista curada), no por búsqueda. La clave «de perfil» (`cfc_pat_…`) da 403 en todo: no sirve para esto. The Twilight Forest (227639): NeoForge 1.21.1 **sí**, descarga por la API permitida; Alex's Mobs, Alex's Caves y Blue Skies: sin 1.21.1 (quedan afuera) |
| La IP de la note cambia en la red de casa | «siempre zero, o si hay alguna página mejor que ZeroTier, investigalo y recomendámela e instalala y dejá todo preparado» | primer paso de **V2**: comparar ZeroTier con las alternativas (Tailscale, NetBird, Radmin VPN, playit.gg, e4mc y otras) para este uso —cuentas sin conexión, Kevin desde su casa, invitados, latencia—, con fuentes, recomendación escrita, instalar la elegida en note y PC y dejar lista la de los invitados. Hasta entonces el programa usa siempre ZeroTier y la red de casa sólo de respaldo. V1 mide la latencia por cada red como línea de base |
| Lindo o fluido | «Fluido primero» | los pisos del §5.2 dejan de ser propuesta: **PC ≥ 60 FPS y note ≥ 45 FPS de mediana**; si un shader no llega, la calidad baja o el shader se apaga solo (V3) |
