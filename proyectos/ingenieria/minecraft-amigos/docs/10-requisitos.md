# Requisitos — fase 2: el pack nuevo y la tienda de mods

**Versión 0.7, 25 de diciembre de 2026: la app nueva** (N-22 a N-24, L0-24, L0-25 y L1-78 a L1-88; cambian L1-31, L1-39, L1-45 y L1-46). Diseño: [`28-especificacion-app.md`](28-especificacion-app.md) y
[`30-reparto-app.md`](30-reparto-app.md). **Borrador:** lo nuevo está fabricado y probado; Fran todavía no lo leyó, y sin su sí no es línea base.

**Versión 0.6, 24 de diciembre de 2026: todo se configura desde el programa** (pedido de Fran del día; N-21, R-07, L0-23 y
L1-61 a L1-77). Inventario y diseño: [`26-todo-en-el-programa.md`](26-todo-en-el-programa.md).

**Versión 0.5, 24 de diciembre de 2026: el server en dos máquinas** (pedido de Fran del día; N-19, N-20, L0-21, L0-22 y
L1-53 a L1-60; cambian N-08, L0-08, L1-16 y L1-30). Diseño: [`25-un-mundo-dos-casas.md`](25-un-mundo-dos-casas.md).

**Versión 0.4, 30 de noviembre de 2026** (0.1 del 24; la 0.2 suma L1-18 y L1-19 por el pedido de Fran del 25; la
0.3 suma la versión del mundo con Agus —N-09, L0-09 y L1-20— y acota L1-01, con el sí de Fran del 27; **la 0.4** es el
repienso como sistema del 30: una sola versión para lo nuevo, Vegeta congelado, independencia sin internet,
compatibilidad automática, combinaciones con concepto, un solo programa, máquinas invitadas, tiempos máximos, indicadores por
aspecto y mundos sin límite —N-10 a N-18, R-04 a R-06, L0-10 a L0-20, L1-21 a L1-52—; cambian N-09, L0-09, L1-02, L1-04 y L1-20). Concepto y arquitectura:
[`13-concepto-sistema.md`](13-concepto-sistema.md). Estado: **línea base** desde el 2026-11-30, con el sí de Fran al
concepto: «me gusta el concepto, mandale y hacelo» (antes, el 2026-11-24, había aprobado la forma: «sí, así, quiero
que sea sencillo y que esté probado»). Un cambio desde acá es una v0.5 con su motivo.

Escrito con los libros abiertos: `perfil-global/pilares/nucleo-ise.md` §4, el INCOSE GtWR, la cátedra de
IISE (M17 y M21) y NASA (`nasa-seh/requisitos.md` §4-14, App. C). Se mide con
`python perfil-global/pilares/incose-gtwr/verificar-requisito.py <enunciados> --idioma es`. El diseño que
los cumple: [`fase-2-tienda.md`](fase-2-tienda.md).

## 1. Glosario

| Término | Qué es |
|---|---|
| **sistema** | el server, la tienda, el pack y las instancias de Prism de cada máquina |
| **pack** | la lista única de mods publicada, con el archivo y el hash de cada uno |
| **tienda** | la página local donde Fran tilda mods y combinaciones y confirma |
| **selección** | el conjunto de mods que Fran confirma en la tienda |
| **combinación** | una selección armada de antemano, con nombre y descripción |
| **familia de contenido** | dimensiones, estructuras, animales, mecanismos, dungeons, minerales y jefes |
| **subfamilia** | un grupo de mods dentro de una familia de contenido (por ejemplo, en animales: bichos nuevos, los de siempre renovados, mascotas y monturas, conejos) |
| **lista de castigos** | los mods de temperatura y de sed (Tough As Nails, Cold Sweat, Thermoo y sus derivados) |
| **instancia** | la instalación de Minecraft con mods de una máquina, en Prism Launcher |
| **server de prueba** | un server efímero que arranca la selección antes de publicarla |
| **versión principal** | las selecciones de Minecraft 1.21.1 de la tienda (las de L0-06) |
| **versión del mundo con Agus** | el mundo Vegeta, Minecraft 1.21.4 con Fabric, congelado desde el 2026-11-30 (L0-09) |
| **la Casa** | la notebook de Fran como única fuente: biblioteca de mods, catálogo, mundos, servers y el servicio local |
| **biblioteca** | los archivos de mod guardados en la Casa, cada uno con su SHA-1 |
| **mundo** | una partida guardada con su combinación, su server y su puerto propios |
| **programa** | la aplicación de entrada de cada máquina: elegir mundo, jugadores y memoria, armar y poner al día |
| **máquina de la casa** | la notebook de Fran o la PC de casa |
| **máquina invitada** | una computadora con Windows que no es de la casa (la de un amigo, la de Kevin) |
| **concepto de una combinación** | lo que la combinación contiene, lo que excluye y su balance, escrito antes de elegir los mods |
| **balance Vanilla+** | minerales con la frecuencia de Minecraft 1.21.1 sin mods; mobs hostiles que con armadura completa de hierro necesitan dos golpes o más para matar a un jugador con la vida llena; jefes que aparecen únicamente por acción del jugador |
| **lista de choques** | los pares de mods que fallan juntos, cada uno con su motivo, la fecha y la evidencia |
| **máquina anfitriona** | la máquina de la casa donde corre el server de un mundo |
| **testigo** | el permiso de prender el server de un mundo: hay uno por mundo y lo tiene una sola máquina |
| **turno** | el número que sube cada vez que se prende el server de un mundo |
| **prueba de cliente** | abrir una instancia de la selección en la Casa hasta el menú principal, sin jugador |
| **reglas del mundo** | la dificultad, el modo de juego, el PvP, el tope de jugadores y la distancia de visión del server de un mundo |
| **ajustes del juego** | el idioma, la distancia de visión, el tope de cuadros por segundo, la calidad gráfica y el volumen de la instancia de una máquina |
| **operador** | el jugador que tiene permiso de usar comandos en un mundo |
| **dueño** | el jugador que puede cambiar los mundos; están escritos en el `casa.json` de cada máquina de la casa |
| **nota** | un mensaje de hasta 280 letras que un jugador le deja a otro en el programa |
| **semáforo** | la lista de chequeos que corre el programa antes de jugar, cada uno en verde, aviso o rojo |

## 2. Necesidades de Fran

| ID | Expectativa |
|---|---|
| N-01 | Jugar Minecraft con mods con Kevin y los amigos, en casa y a distancia. |
| N-02 | Elegir los mods él mismo, tildando como en un carrito, sin pedirle a una sesión que arme la instancia. |
| N-03 | Mods con contenido al estilo de Minecraft: dimensiones, estructuras, animales, mecanismos, dungeons, minerales más fuertes y jefes, sin ser súper complejos. |
| N-04 | Nada de sistemas que castiguen el juego, como el frío y el calor. |
| N-05 | Varias combinaciones de mods, cada una con su descripción. |
| N-06 | La versión más nueva entre las que tienen más mods. |
| N-07 | Que sea sencillo y que esté probado. |
| N-08 | El server en la notebook, que tiene más memoria; si la notebook no está, en la PC (Fran, 2026-12-24). |
| N-09 | Seguir jugando el mundo 1.21.4 con Agus como está (desde el 2026-11-30 no recibe mods nuevos). |
| N-10 | Armar mundos, poner y sacar mods y poner al día las máquinas él solo, sin internet y sin pedirle a una sesión. |
| N-11 | Que al poner un mod entren solas sus dependencias y que ande. |
| N-12 | Combinaciones fáciles de identificar: cuál es más loca, cuál más minecrafty, cuál balanceada. |
| N-13 | Un apartado sencillo para armar la partida —quién juega y cuánta memoria— con lo avanzado aparte. |
| N-14 | Que un amigo que trae su notebook o juega desde su casa instale y se ponga al día fácil. |
| N-15 | No quedarse 15 a 20 minutos esperando cada vez que se cambia algo. |
| N-16 | Un solo programa, todo local, con pocos accesos directos. |
| N-17 | Que un mod o un datapack no trabe el server. |
| N-18 | Ver cómo va a ser un pack —aventurero, difícil y demás aspectos— con indicadores que cambian mientras lo arma, subir o bajar la dificultad con mods de dificultad, y que los texture y resource packs entren con la misma lógica. |
| N-19 | Prender y apagar el server desde el programa, en cualquier máquina, para que cualquiera juegue a la distancia. |
| N-20 | Abrir el mismo mundo desde la notebook o desde la PC, sin depender una de la otra y sin que el mundo se parta en dos. |
| N-21 | Configurar todo lo del Minecraft desde el programa, sin abrir Prism, carpetas, archivos ni una sesión. |
| N-22 | Que la app dé un motivo para volver a jugar: qué hacer hoy, mensajes entre ellos y lo que ya vivieron en el mundo. |
| N-23 | Saber quién está y prender o apagar el mundo desde el celular. |
| N-24 | Que los demás jugadores vean una app simple, sin poder cambiar el mundo. |

## 3. Restricciones

| ID | Restricción | Quién la impone |
|---|---|---|
| R-01 | La cuenta offline de Prism la resuelve cada jugador. | Fran (regla 2 del contrato) |
| R-02 | La clave de RCON, la red de ZeroTier y sus miembros no entran al repo, que es público. | Fran (regla 1 del contrato) |
| R-03 | La notebook de Kevin no está a mano: su instalación se deja preparada. | Fran, 2026-11-24 |
| R-04 | Todo mundo nuevo usa Minecraft 1.21.1 con NeoForge. | Fran, 2026-11-30 |
| R-05 | El mundo Vegeta (1.21.4 Fabric) conserva su lista de mods del 2026-11-30. | Fran, 2026-11-30 |
| R-06 | La cantidad de mundos y de servers no tiene tope. | Fran, 2026-11-30 («no quiero limitar los servers que quiera tener») |
| R-07 | La copia de un mundo compartido va sólo a la carpeta privada `Minecraft/Mundos compartidos` del Drive de Fran. | Fran, 2026-12-24 («Sí, usá mi Drive») |

## 4. Nivel 0

| ID | Padre | Requisito | Tipo | Verificación |
|---|---|---|---|---|
| L0-01 | N-01 | El sistema deberá permitir que Fran, Kevin y los amigos jueguen un mundo compartido con mods desde la casa y desde afuera. | funcional | demostración |
| L0-02 | N-02 | El sistema deberá armar la instancia de cada máquina a partir de la selección de Fran. | funcional | demostración |
| L0-03 | N-03 | El sistema deberá ofrecer mods de cada familia de contenido. | funcional | inspección |
| L0-04 | N-04 | El sistema deberá excluir de cada selección los mods de la lista de castigos. | funcional | ensayo |
| L0-05 | N-05 | El sistema deberá presentar combinaciones de mods con una descripción de cada combinación. | funcional | inspección |
| L0-06 | N-06 | El sistema deberá correr en la versión de Minecraft más nueva entre las versiones con mayor cantidad de mods publicados. | restricción | análisis |
| L0-07 | N-07 | El sistema deberá probar cada selección antes de entregarla a los jugadores. | funcional | ensayo |
| L0-08 | N-08 | El sistema deberá alojar el server en una máquina de la casa. | restricción | inspección |
| L0-09 | N-09, R-05 | El sistema deberá conservar jugable el mundo Vegeta con la lista de mods del mundo Vegeta del 2026-11-30. | funcional | demostración |
| L0-10 | N-10 | El sistema deberá permitir que Fran arme un mundo, ponga y saque mods y ponga al día cada máquina sin una sesión de Claude. | funcional | demostración |
| L0-11 | N-10 | Sin conexión a internet, el sistema deberá ejecutar cada operación que use mods de la biblioteca. | funcional | ensayo |
| L0-12 | N-11 | Cuando Fran pone un mod, el sistema deberá sumar las dependencias obligatorias del mod. | funcional | ensayo |
| L0-13 | N-11 | El sistema deberá detectar las incompatibilidades de una selección antes de publicarla. | funcional | ensayo |
| L0-14 | N-12 | El sistema deberá presentar cada combinación con el concepto de la combinación. | funcional | inspección |
| L0-15 | N-13 | El programa deberá armar la partida a partir del mundo, de los jugadores y de la memoria elegidos. | funcional | demostración |
| L0-16 | N-14 | El sistema deberá instalar y poner al día una máquina invitada. | funcional | demostración |
| L0-17 | N-15 | El sistema deberá completar cada operación dentro del plazo fijado para la operación en el nivel 1. | desempeño | ensayo (cronómetro) |
| L0-18 | N-16 | El sistema deberá ofrecer en cada máquina un único programa de entrada. | restricción | inspección |
| L0-19 | N-17 | El sistema deberá medir el costo por tick del server de cada selección antes de publicarla. | funcional | ensayo |
| L0-20 | N-18 | El sistema deberá mostrar el perfil por aspecto de cada selección. | funcional | demostración |
| L0-21 | N-19 | El sistema deberá prender y apagar el server de un mundo por pedido de cada máquina de los jugadores. | funcional | demostración |
| L0-22 | N-20 | El sistema deberá conservar una única historia de cada mundo. | funcional | ensayo |
| L0-23 | N-21 | El programa deberá ofrecer cada ajuste del inventario de `26-todo-en-el-programa.md`. | funcional | demostración |
| L0-24 | N-22 | El programa deberá mostrar a cada jugador la actividad de los jugadores en el mundo elegido. | funcional | demostración |
| L0-25 | N-24 | El sistema deberá reservar a los dueños los cambios de cada mundo. | funcional | ensayo |

## 5. Nivel 1

| ID | Padre | Requisito | Tipo | Verificación |
|---|---|---|---|---|
| L1-01 | L0-06 | En la versión principal, el sistema deberá usar Minecraft 1.21.1 con el cargador NeoForge. | restricción | inspección |
| L1-20 | L0-09 | En el mundo Vegeta, el sistema deberá usar Minecraft 1.21.4 con el cargador Fabric. | restricción | inspección |
| L1-02 | L0-02, L0-17 | Cuando Fran confirma una selección, el sistema deberá publicarla o rechazarla, con la prueba de server y la prueba de cliente terminadas, dentro de los 360 s posteriores a la confirmación [TBR]. | desempeño | ensayo (cronómetro) |
| L1-03 | L0-02 | Al abrir el juego, la instancia de cada máquina deberá igualar la lista de mods del pack, comparada por hash SHA-1. | funcional | ensayo |
| L1-04 | L0-02, L0-16 | El sistema deberá sincronizar con el pack la instancia de cada máquina de la casa y de cada máquina invitada. | interfaz | demostración |
| L1-05 | L0-07 | Antes de publicar una selección, el sistema deberá arrancar el server de prueba con la selección. | funcional | ensayo |
| L1-06 | L0-07 | El sistema deberá publicar una selección únicamente después de que el server de prueba complete el arranque. | funcional | ensayo (sabotaje: una selección rota no se publica) |
| L1-07 | L0-03 | La tienda deberá mostrar para cada mod el nombre, una imagen, una descripción en castellano, la familia de contenido y el peso en memoria. | funcional | inspección |
| L1-18 | L0-03 | La tienda deberá ubicar cada mod en una subfamilia de su familia de contenido. | funcional | inspección (script) |
| L1-19 | L0-03 | La tienda deberá ofrecer para cada mod un desplegable con entre 2 y 3 fotos del mod. | funcional | inspección (script) |
| L1-08 | L0-05 | La tienda deberá ofrecer entre 4 y 8 combinaciones de mods. | funcional | inspección |
| L1-09 | L0-05 | La tienda deberá mostrar para cada combinación una descripción, la cantidad de mods y la memoria recomendada. | funcional | inspección |
| L1-10 | L0-04 | El sistema deberá bloquear la publicación de una selección que contenga un mod de la lista de castigos. | funcional | ensayo (sabotaje: Tough As Nails) |
| L1-11 | L0-03 | El sistema deberá guardar en la PC una copia de cada archivo de mod del catálogo, ordenada por familia de contenido. | funcional | inspección |
| L1-12 | L0-01 | El server deberá aceptar conexiones desde la red de la casa. | interfaz | demostración |
| L1-13 | L0-01 | El server deberá aceptar conexiones desde ZeroTier. | interfaz | demostración |
| L1-14 | L0-01 | Con dos jugadores conectados, el server deberá sostener entre 18 y 20 ticks por segundo medidos con spark. | desempeño | ensayo |
| L1-15 | L0-01 | El cliente de la combinación más pesada deberá llegar al menú principal con 8 GB de memoria asignada. | desempeño | ensayo |
| L1-16 | L0-08 | El sistema deberá alojar el server en la notebook de Fran o en la PC de casa. | restricción | inspección |
| L1-17 | L0-02 | El sistema deberá dejar listo un paquete de instalación para la notebook de Kevin. | funcional | inspección |
| L1-21 | L0-12 | El sistema deberá leer las dependencias obligatorias declaradas dentro del archivo de cada mod de la selección. | funcional | ensayo (sabotaje: un mod con una dependencia que Modrinth no declara) |
| L1-22 | L0-13 | El sistema deberá bloquear la publicación de una selección que contenga un par de la lista de choques. | funcional | ensayo (sabotaje: Cosmicore con Galosphere) |
| L1-23 | L0-13 | El sistema deberá bloquear la publicación de una selección con un par de mods declarado incompatible en el archivo de uno de los dos mods. | funcional | ensayo (sabotaje) |
| L1-24 | L0-07, L0-13 | Antes de publicar una selección, el sistema deberá completar la prueba de cliente sin la línea «Caught exception during event» en `debug.log`. | funcional | ensayo (sabotaje: el caso de Cosmicore tiene que dar rojo) |
| L1-25 | L0-17 | El sistema deberá actualizar las versiones del catálogo completo dentro de los 60 s [TBR]. | desempeño | ensayo (cronómetro) |
| L1-26 | L0-17 | Con el mundo elegido igual al publicado, el programa deberá dejar la máquina al día dentro de los 15 s posteriores a apretar Jugar [TBR]. | desempeño | ensayo (cronómetro) |
| L1-27 | L0-17 | En la red de la casa, el programa deberá traer a la PC un mod nuevo de 100 MB dentro de los 60 s [TBR]. | desempeño | ensayo (cronómetro) |
| L1-28 | L0-14 | La tienda deberá mostrar para cada combinación el contenido, las exclusiones y el balance de la combinación. | funcional | inspección |
| L1-29 | L0-14 | La combinación Full Minecrafty deberá generar cada bioma de superficie de Minecraft 1.21.1 sin mods. | funcional | ensayo (`/locate biome` de seis biomas en el server de prueba) |
| L1-30 | L0-15 | La vista principal del programa deberá contener cinco controles: mundo, jugadores, memoria, Jugar y server. | funcional | inspección |
| L1-31 | L0-15 | El programa deberá ubicar cada ajuste del inventario en una de las pestañas Mundo, Mods, Estilo o Máquinas. | funcional | inspección |
| L1-32 | L0-16 | El instalador deberá dejar lista una máquina invitada con Windows 10 u 11 dentro de los 20 min posteriores a ejecutarlo [TBR]. | desempeño | ensayo (cronómetro) |
| L1-33 | L0-11 | Sin conexión a internet, el sistema deberá publicar una selección formada por mods de la biblioteca. | funcional | ensayo (cable de internet sacado) |
| L1-34 | L0-11 | Sin conexión a internet, el sistema deberá poner al día la PC y una máquina invitada desde la notebook. | funcional | ensayo (cable de internet sacado) |
| L1-35 | L0-18 | Cada máquina de la casa deberá tener un único acceso de Minecraft en el Escritorio. | restricción | inspección |
| L1-36 | L0-18 | Al abrirse, el programa deberá igualar la versión del programa a la versión publicada en la notebook. | funcional | ensayo |
| L1-37 | L0-19 | Con el mundo de prueba cargado, el server de prueba deberá sostener un tiempo por tick de 30 ms o menos, promediado por spark durante 60 s [TBR]. | desempeño | ensayo (sabotaje: el datapack de Deeper Dark sin el freno) |
| L1-39 | L0-20 | La tienda deberá mostrar para la selección en armado un puntaje de 0 a 10 en cada aspecto: peligro, ayuda, ternura, variedad, aventura, granja, técnica y magia, minecraftidad, visual y peso. | funcional | inspección |
| L1-40 | L0-20 | Al tildar o destildar una carta, la tienda deberá recalcular los puntajes de la selección dentro de 1 s [TBR]. | desempeño | ensayo (cronómetro) |
| L1-41 | L0-20 | El sistema deberá asignar a cada mod, shader y texture pack del catálogo un aporte por aspecto entre −3 y +3, con el motivo escrito. | funcional | inspección (script: ningún proyecto sin aporte ni motivo) |
| L1-42 | L0-20 | La tienda deberá mostrar para cada aspecto los tres mods de mayor aporte de la selección. | funcional | inspección |
| L1-43 | L0-20 | La tienda deberá ofrecer una perilla de dificultad de cuatro escalones, con cada escalón formado por un conjunto de cartas de dificultad. | funcional | demostración |
| L1-44 | L0-20 | La tienda deberá mostrar el perfil por aspecto de cada combinación. | funcional | inspección |
| L1-45 | L0-14, L0-20 | La combinación Tranqui para Male deberá tener un puntaje de peligro entre 0 y 3 puntos. | funcional | ensayo (script de calibración) |
| L1-46 | L0-14, L0-20 | La combinación Difícil deberá tener un puntaje de peligro entre 7 y 10 puntos. | funcional | ensayo (script de calibración) |
| L1-47 | L0-14, L0-20 | La combinación Full Minecrafty deberá tener un puntaje de minecraftidad entre 8 y 10 puntos. | funcional | ensayo (script de calibración) |
| L1-48 | L0-14, L0-20 | La combinación Mega pack deberá tener un puntaje de aventura entre 8 y 10 puntos. | funcional | ensayo (script de calibración) |
| L1-49 | L0-10, R-06 | Cuando Fran cambia la lista de mods de un mundo, el sistema deberá probar y publicar el mundo cambiado sin probar los demás mundos. | funcional | ensayo |
| L1-50 | L0-17, R-06 | Al apretar Jugar, el programa deberá traer a la máquina los mods del mundo elegido sin traer los mods de los demás mundos. | funcional | ensayo |
| L1-51 | L0-10, R-06 | El programa deberá crear un mundo nuevo con server, carpeta y puerto propios a partir de un combo y un nombre elegidos por Fran. | funcional | demostración |
| L1-52 | L0-08, R-06 | Antes de prender un server, el programa deberá avisar si la memoria libre de la notebook queda por debajo de la memoria del server más 2 GB [TBR]. | funcional | ensayo |
| L1-53 | L0-21 | El programa deberá prender el server del mundo elegido con el juego cerrado. | funcional | demostración |
| L1-54 | L0-21 | El programa deberá apagar el server del mundo elegido con el mundo guardado en el disco de la máquina anfitriona. | funcional | ensayo |
| L1-55 | L0-22 | El sistema deberá asignar el testigo de cada mundo a una única máquina a la vez. | funcional | ensayo (sabotaje: el corte en cada paso del pase) |
| L1-56 | L0-22 | Antes de prender el server, la máquina anfitriona deberá igualar la copia del mundo a la copia del último turno, comparada por hash SHA-1. | funcional | ensayo |
| L1-57 | L0-22 | Cuando la máquina que tiene el testigo está sin contestar, el sistema deberá rechazar el arranque con el nombre de la máquina que tiene el testigo. | funcional | ensayo |
| L1-58 | L0-22 | Con la notebook de Fran o la PC de casa apagada, el sistema deberá prender el server en la máquina de la casa encendida. | funcional | ensayo |
| L1-59 | L0-21 | Al apretar Jugar, el programa deberá conectar el juego a la máquina anfitriona del mundo elegido. | interfaz | demostración |
| L1-60 | L0-18 | El programa deberá mostrar la tienda dentro de la ventana del programa. | funcional | inspección |
| L1-61 | L0-22 | Con el mundo guardado en Drive, el programa deberá mostrar el aviso de que la máquina anfitriona se puede apagar. | funcional | ensayo |
| L1-62 | L0-22, R-07 | El sistema deberá guardar cada archivo de Drive con permiso de acceso únicamente para el dueño. | restricción | inspección (el permiso del objeto) |
| L1-63 | L0-23 | El programa deberá cambiar las reglas del mundo elegido. | funcional | ensayo |
| L1-64 | L0-23 | Cuando el sistema publica una selección, el sistema deberá conservar las reglas del mundo. | funcional | ensayo |
| L1-65 | L0-23 | El programa deberá cambiar los ajustes del juego de la máquina donde corre. | funcional | ensayo |
| L1-66 | L0-23 | El programa deberá activar el shader elegido por el jugador en la instancia del mundo elegido. | funcional | ensayo |
| L1-67 | L0-23 | El programa deberá activar los packs de texturas elegidos por el jugador en la instancia del mundo elegido. | funcional | ensayo |
| L1-68 | L0-23 | El programa deberá sumar el archivo de skin elegido por el jugador a la biblioteca de skins del juego. | funcional | ensayo |
| L1-69 | L0-23 | El programa deberá cambiar el permiso de operador de cada jugador del mundo elegido. | funcional | ensayo |
| L1-70 | L0-23 | Con el server prendido, el programa deberá enviar el aviso escrito a los jugadores conectados. | funcional | demostración |
| L1-71 | L0-23 | Con el server prendido, el programa deberá desconectar al jugador elegido. | funcional | demostración |
| L1-72 | L0-23, L0-10 | El programa deberá devolver el mundo elegido al respaldo elegido. | funcional | ensayo |
| L1-73 | L0-23 | El programa deberá cambiar el nombre del mundo elegido. | funcional | ensayo |
| L1-74 | L0-23 | El programa deberá apartar el mundo elegido con los archivos del mundo conservados. | funcional | ensayo |
| L1-75 | L0-23 | El programa deberá mostrar cada chequeo del semáforo con la acción que lo pone en verde. | funcional | inspección |
| L1-76 | L0-23, R-01 | El programa deberá abrir la pantalla de cuentas de Prism. | interfaz | demostración |
| L1-77 | L0-23, L0-16 | El programa deberá armar el paquete de instalación de una máquina invitada. | funcional | demostración |
| L1-78 | L0-10, L0-12 | El programa deberá sumar a la lista de mods el mod de Modrinth elegido por el dueño, con las dependencias obligatorias del mod. | funcional | ensayo (`probar_mods.py`, M9) |
| L1-79 | L0-21, N-23 | La página del celular deberá prender el server del mundo elegido. | funcional | demostración (desde un celular) |
| L1-80 | L0-21, N-23 | La página del celular deberá apagar el server del mundo elegido. | funcional | demostración (desde un celular) |
| L1-81 | L0-24 | El programa deberá proponer tres actividades del mundo elegido que los jugadores tienen sin hacer. | funcional | ensayo (`probar_vida.py`; sabotaje: proponer una hecha) |
| L1-82 | L0-24 | El programa deberá mostrar cada nota al jugador destinatario de la nota. | funcional | ensayo (`probar_vida.py`) |
| L1-83 | L0-24 | El programa deberá mostrar la distancia, las muertes y los bichos vencidos de cada jugador en los últimos 7 días. | funcional | ensayo (`probar_vida.py`) |
| L1-84 | L0-24 | El programa deberá mostrar en tres dimensiones el terreno del mundo elegido pisado por los jugadores. | funcional | demostración |
| L1-85 | L0-24 | El mapa del mundo deberá excluir del dibujo los minerales de diamante y de redstone. | restricción | ensayo (contar los triángulos de cada mineral) |
| L1-86 | L0-25 | Cuando un jugador que carece del permiso de dueño pide un cambio del mundo, el sistema deberá rechazar el pedido con el motivo. | funcional | ensayo (`probar_app.py`, A1, A2 y A2b, con su sabotaje) |
| L1-87 | L0-21 | Con la notebook de Fran apagada y la PC de casa en la versión anterior del sistema, el programa deberá prender el server del mundo elegido. | interfaz | ensayo (`probar_maquinas.py`, Q9 a Q11) |
| L1-88 | L0-18 | El sistema deberá reemplazar en cada máquina el programa publicado por el programa anterior. | funcional | ensayo (`probar_actualizar.py`, U7) |
| L1-38 | L0-10 | Ante el pedido de Fran, el sistema deberá devolver el mundo elegido y la lista de mods del mundo al respaldo previo al último cambio de mods. | funcional | ensayo |

## 6. Rationale

- **L1-01 (1.21.1 con NeoForge).** Medido en la API de Modrinth el 2026-11-24 (`fase-2-tienda.md` §1):
  1.20.1 tiene 35 652 mods, 1.21.1 33 826, 1.21.11 20 723, 26.1.2 16 514, 26.2 15 469 y 26.3 (la última,
  2026-09-15) 11 567. **1.21.1 es la más nueva con menos de 6 % de diferencia contra el máximo**, y un año
  más nueva que 1.20.1. NeoForge porque en 1.21.1 tiene más mods que Fabric (22 827 contra 20 558) y lleva
  los de contenido grande (Aether, Cataclysm, Mowzie's Mobs, Undergarden, Bumblezone, Dungeons Arise).
  Lo que se pierde: los que quedaron en 1.20.1 (Alex's Mobs, Alex's Caves, Blue Skies). Es el resultado
  de un trade cerrado: por eso el L1 fija la implementación (SEH p. 60).
- **N-09, L0-09 y L1-20 (la versión del mundo con Agus).** Pedido de Fran del 2026-11-27, textual: «Prepara la
  tienda para ambas versiones y todo», sobre «nuestro server nuevo 1.21.4». El mundo con Agus ya existe en Fabric
  1.21.4 (100 mods, `pack/manifiesto.json`): la versión y el cargador los impone ese mundo, no un trade, y por eso
  L1-20 los fija (SEH p. 60; GtWR R31, restricción del interesado). Lo que se pierde, medido en Modrinth el mismo
  día: en Fabric 1.21.4 no hay mods de naves ni de planetas; esos siguen en la versión principal. El resto de los
  L1 (prueba antes de publicar, castigos, cartas, combinaciones) rige igual para las dos versiones.
- **L1-02, 360 s (v0.4; antes 300 s sin prueba de cliente).** TBR: medido el server de prueba del combo Todo (240
  mods) en 113-198 s y su cliente en 183 s hasta el menú (`12-investigacion-sistema.md` §1); corriendo los dos en
  paralelo más la lectura de jars, 360 s deja margen. Lo cierra la sesión que fabrique la prueba de cliente, con el
  cronómetro sobre el combo más grande. La prueba de cliente entra porque las tres fallas del 29-30/11 llegaron al
  jugador con el server en verde (lección del proyecto).
- **N-09, L0-09 y L1-20 (v0.4): Vegeta congelado.** Fran, 2026-11-30: una sola versión para todo lo nuevo, 1.21.1
  NeoForge; Vegeta «se juega como está, no recibe mods nuevos». La tienda 1.21.4 (`:8766`, server `:25569`) deja de
  tener padre y se aparta con el sí de Fran (`13-concepto-sistema.md` §5).
- **N-10 a N-17 (v0.4)** son el pedido de Fran del 2026-11-30, resumido en sus palabras (independencia, compatibilidad
  automática, combos identificables, apartado sencillo, notebooks ajenas, velocidad, un programa, server sin trabas).
- **L0-11, L1-33 y L1-34 (sin internet).** «Sin internet» es el pedido de Fran; buscar un mod que no está en la
  biblioteca necesita Modrinth, y por eso L0-11 se limita a lo que usa la biblioteca.
- **L1-21 a L1-24 (compatibilidad como sistema).** Las cuatro barreras de `13-concepto-sistema.md` §4, de la más
  barata a la más cara. Cada una nace de una falla del 29-30/11: dependencias que Modrinth no declara
  (`deps_faltan`), Cosmicore con Galosphere (`ClassCastException` sólo en `debug.log`), Reese's con Sodium Options
  API. L1-23 usa lo que el autor declara en el jar (`incompatible` en NeoForge, `breaks` en Fabric).
- **L1-25, 60 s.** TBR: medido el 2026-11-30, `POST /version_files/update` resuelve los 376 SHA-1 en 2,0 s; de a uno,
  14,2 s por mod. 60 s deja lugar a las fotos y a los proyectos nuevos.
- **L1-26, 15 s, y L1-27, 60 s.** TBR: comparar ~240 SHA-1 locales contra la lista son segundos; 100 MB por la red de
  la casa (100 Mb/s o más) son ~8 s más el arranque. Se cierran con el cronómetro en la PC.
- **L1-29.** «Full Minecrafty: nada que borre los biomas vanilla» es de Fran; el ensayo con `/locate biome` es idea de
  la sesión (`13-concepto-sistema.md` §6, idea 2): seis biomas de muestra (llanura, cerezal, desierto, manglar, taiga,
  jungla) como verificación de un requisito que pide todos.
- **L1-30 y L1-31.** El pedido de Fran: «quién juega, cuánta RAM, y un submenú de avanzado que no ensucie la vista».
- **L1-32, 20 min.** TBR: Prism + Java 21 (~200 MB) + un mundo de 240 mods (1,2 GB) por la red de casa. No cuenta
  unirse a ZeroTier ni la cuenta sin conexión (R-01).
- **L1-35.** Hoy son 6 accesos en la note y 7 en la PC, más 2 tareas programadas (medido el 2026-11-30).
- **L1-37, 30 ms.** TBR: 50 ms es el límite de 20 ticks por segundo; 30 ms deja el margen para jugadores y
  generación. Lo de Deeper Dark (2434 entidades recorridas ~69 veces por tick) es el sabotaje.
- **N-18, L0-20 y L1-39 a L1-45 (indicadores por aspecto).** Pedido de Fran del 2026-11-30, traído por la sesión
  «Vegeta world loading issue»: «quiero que se pueda agregar más o menos dificultad con mods de dificultad que
  muestren como un indicador del modpack armado o en armado va obteniendo distintos puntajes de aspectos de cómo será,
  aventurero, dificultad […] agrega texture y resource pack con la misma lógica». Ninguna tienda lo hace
  (`12-investigacion-sistema.md` §3); la base de cada aporte son las categorías de Modrinth y lo que falta se cura por
  carta (`13-concepto-sistema.md` §6b). Los siete aspectos y la perilla de cuatro escalones son decisión de la sesión,
  a confirmar por Fran. L1-40 (1 s, TBR): la suma es local sobre unos cientos de proyectos; 1 s es lo que se percibe
  como «en el momento». L1-45 a L1-48 son la calibración: si un combo no cae en su concepto, está mal el combo o la tabla.
- **R-06 y L1-49 a L1-52 (mundos sin límite).** La sesión propuso limitar a tres mundos vivos y Fran lo rechazó: con
  el programa, actualizar un server sin la sesión es lo que pide N-10. El costo de cada mundo se vuelve cero haciendo
  que el trabajo dependa del mundo que se toca o se juega, no de cuántos hay (`13-concepto-sistema.md` §6c). El único
  límite físico es la memoria de los servers prendidos a la vez (L1-52; 2 GB de margen para Windows y el cliente de
  Fran, TBR).
- **L1-38 (volver al de ayer).** Idea de la sesión (`13-concepto-sistema.md` §6, idea 3), derivada de N-10: sin una
  vuelta atrás, probar un mod nuevo sin la sesión es un riesgo que Fran no va a correr. Entra con su sí.
- **N-19 y N-20 (v0.5).** Fran, 2026-12-24: «agregá esa opción de prender y apagar desde el .exe […] así cualquiera puede
  jugar a la distancia» y «que esta note o la PC puedan abrir el mismo server sin divergencias independientemente».
  «Integrá la página de mods al .exe así todo se maneja desde ahí» es N-16, y su requisito, L1-60.
- **L0-08 y L1-16 (v0.5).** Fijaban la notebook; N-20 pide las dos. La notebook sigue siendo la primera opción por memoria
  (23,8 GB contra 15,3): es la regla de elección del diseño (`25-un-mundo-dos-casas.md` §2), no un requisito. L1-52
  rige en la máquina que aloja: el 2026-11-27 un server en la PC se quedó sin memoria.
- **L1-55 a L1-57 (una única historia).** El método —un testigo con número de turno— lo fija el estudio de
  `25-un-mundo-dos-casas.md` §1 (SEH p. 60): un candado solo, o sincronizar la carpeta, dejan dos copias vivas. L1-57
  prefiere no abrir antes que abrir viejo: la consecuencia de abrir viejo es perder una de las dos partidas.
- **L1-58 (la otra apagada).** Necesita un lugar siempre prendido que guarde el testigo y la última copia: el Drive privado de
  Fran, con su sí del 2026-12-24. El método lo fija el estudio de `25-un-mundo-dos-casas.md` §1 y §5 (SEH p. 60); lo medido está
  en `ESTADO_ACTUAL.md`. **L1-61** nace de ahí: apagar la máquina a mitad de la subida deja el mundo sin poder abrirse en la otra,
  y la persona no tiene otra forma de saberlo.
- **N-21 y L0-23 (v0.6).** Fran, 2026-12-24: «quiero que este todo en esa app, de forma tal que configure todo lo del minecraft
  ahi». El inventario es la lista cerrada contra la que se verifica: un ajuste nuevo se suma ahí primero.
- **L1-64.** Medido: preparar el server pisa el tope de jugadores y otras cuatro líneas en cada prendido, así que una regla
  cambiada a mano hoy se pierde.
- **L1-65 a L1-68** son de cada máquina y de cada jugador: Fran maneja lo visual y el sistema no elige por él (su reparto del
  2026-12-05). **L1-63 y L1-69 a L1-74** valen para todos los jugadores del mundo, y viajan con el mundo.
- **L1-76.** La cuenta la crea cada uno (R-01): el requisito llega hasta la puerta.
- **L1-06 y L1-10** son lo «probado» de N-07: la tienda no puede publicar lo que no arranca ni lo que trae
  un castigo. Cada uno nace con su sabotaje.
- **L1-14, 18 a 20 TPS.** 20 es el máximo del juego; 18 deja el margen que spark muestra sin que se note.
- **L1-15, 8 GB.** La recomendación del pack más pesado (Better MC 5); la PC tiene 15 GB y la notebook
  24 GB con el server adentro.
- **L1-16** baja L0-08 con el dato medido: notebook 23,8 GB, PC 15,3 GB.
- **L1-18 y L1-19** son el pedido de Fran del 2026-11-25, textual: «quiero que agregues muchos mods mas, y los
  organices con desplegables en cada uno con 2 o 3 imagenes iconicas del mismo. Me gusto como sectorizaste, pero al
  agregar mas debes sub sectorizar inteligente, y simplemente. Agrega mods de conejos tmb.» Las fotos salen de la
  galería que el autor eligió en Modrinth; si tiene menos de 2, de las imágenes de la página del mod. Un mod sin
  imágenes publicadas incumple L1-19: `tienda/verificar_cartas.py` lo nombra, y se resuelve con otra fuente o
  sacando la carta, nunca con una foto inventada.
- **N-22 y L0-24 (v0.7).** Las ideas son de la sesión, no un pedido textual: Fran dijo «no me consultes solo hace e informame […] despues vemos si sacamos o agregamos algo» (2026-12-24). El motivo, en `30-reparto-app.md` §1: los
  mundos chicos se dejan cuando se acaban las metas. L1-81 dice qué hacer y nunca dónde: la ayuda se gana.
- **N-23, L1-79 y L1-80.** Nacen de un caso: el 24/12 Fran se iba y tuvo que pedirle a una sesión que dejara conejito prendido. «La página del celular» fija la solución a propósito: el programa es de Windows y el celular sólo tiene navegador.
- **N-24, L0-25 y L1-86.** Los dueños los eligió Fran (`28-especificacion-app.md` §1). No es una clave: el que ponga una cuenta con ese nombre entra como dueño; es suficiente entre ellos, y así está dicho.
- **L1-31 (v0.7).** Pedía una sección Avanzado; el diseño nuevo la sacó y puso cada ajuste en su pestaña. **L1-39, L1-45 y L1-46:** «dificultad» restaba lo que ayuda y decía «casi nada» de un mundo con tres mods de jefes; se partió en peligro y ayuda.
- **L1-85.** Mostrar minerales sería regalar una ayuda. Diamante y redstone son los que se midieron: quedan a la vista cobre y carbón de barrancos a cielo abierto, que ya se ven jugando.
- **L1-87.** La PC toma el código nuevo recién cuando su server se apaga: hasta entonces atiende con el anterior, y ahí el programa nuevo tiene que servir igual.
