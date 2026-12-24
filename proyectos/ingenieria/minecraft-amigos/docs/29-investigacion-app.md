# Cómo resolvieron otros esta app, y qué textos ya están escritos

**2026-12-24.** Lo pide `28-especificacion-app.md` §8 antes de dibujar. Fran: «prioriza que las ideas de como se hace todo esten bien
conceptualmente y de que las solcuiones sean las mejores, investiga cosas que ya puedan estar resuletas, descricpiones etc.».
Grado: lo leído en la fuente, **leído**; lo medido acá, **medido**; lo que sólo contó un buscador, **de segunda mano**.

## 1. Los lanzadores

| Quién | Qué hace | Fuente | Qué nos sirve |
|---|---|---|---|
| **Modrinth App** | el contenido va en una tabla con filtros, y la barra de acciones queda fija abajo mientras se recorre; lo que vino con el paquete va separado de lo que sumó uno; al instalar, la lista no salta | leído: [rediseño de marzo de 2026](https://modrinth.com/news/article/content-management-overhaul/) | carrito y botón siempre a la vista; «En este mundo» aparte de «Todos» |
| | avisa antes de borrar algo que otro mod necesita, y antes de poner uno del lado equivocado | de segunda mano: [cambios 0.14.7](https://modrinth.com/news/changelog/app/0.14.7) | «Sacar» dice quién lo necesita |
| | deja apagar las confirmaciones de poco riesgo; **las peligrosas salen siempre** | leído en sus [textos](https://raw.githubusercontent.com/modrinth/code/main/apps/app-frontend/src/locales/en-US/index.json) (`skip-non-essential-warnings`) | la regla 5: confirmar sólo lo que pierde algo |
| | cada opción tiene, a la vista, un renglón gris debajo del nombre; lo apagado dice por qué («turned off in app settings»); los ajustes del juego se buscan escribiendo | leído, mismos textos | el porqué al lado (regla 7) |
| **CurseForge** | instala dependencias, pero no avisa de choques ni de lo que falta | de segunda mano: [pedido de sus usuarios](https://curseforge-ideas.overwolf.com/ideas/CF-I-6887) | lo nuestro (ficha y «ojo») ya hace más |
| **ATLauncher** | los mods optativos se explican al pasar el mouse por el nombre; lo demás, con clic derecho | leído: [ayuda](https://wiki.atlauncher.com/getting-started/managing-content/) | nada escondido en un clic derecho: no se descubre |
| **Prism** | muy completo, con las opciones agrupadas por tema y una tilde que habilita cada grupo | leído: su [pantalla de ajustes](https://raw.githubusercontent.com/PrismLauncher/PrismLauncher/develop/launcher/ui/widgets/MinecraftSettingsWidget.ui) | es la densidad que Fran no quiere: agrupar y cerrar lo fino |

**Ninguno dice si un mod te va a arruinar un mundo empezado ni qué se pierde al sacarlo.** Eso no se copia de nadie: es `fichas.py`.

## 2. Los paneles de server

| Quién | Cómo ordena | Fuente | Qué nos sirve |
|---|---|---|---|
| **Pterodactyl** | un tema por pantalla, con índice fijo: Consola, Archivos, Tareas, Usuarios, Respaldos, Arranque. **Lo que no podés tocar no aparece, y el server lo niega igual** | leído: [rutas](https://raw.githubusercontent.com/pterodactyl/panel/develop/resources/scripts/routers/routes.ts) | el que no es dueño ve menos, y la Casa le contesta 403 |
| | cada variable trae su descripción **siempre a la vista** y, si no se toca, «Read Only» | leído: [su código](https://raw.githubusercontent.com/pterodactyl/panel/develop/resources/scripts/components/server/startup/VariableBox.tsx) | la descripción vive en el dato que dibuja la opción |
| **Crafty** | Terminal, Registros, Tareas, Respaldos, Archivos, Configuración, Jugadores, Medidas | leído en sus [textos](https://gitlab.com/crafty-controller/crafty-4/-/raw/master/app/translations/en_EN.json) | mismo orden por tema |
| **Exaroton / Aternos** | «cada cambio vale recién al reiniciar», dicho **una vez arriba**; una frase por opción | leído: [opciones](https://support.exaroton.com/hc/en-us/articles/360019857698-The-options-of-your-server-explained) | nosotros podemos más: decir opción por opción si vale ya |
| | las reglas de juego van con el mundo (viven en `level.dat`), no con el server | leído: [reglas](https://support.exaroton.com/hc/en-us/articles/360019857898-Gamerules) | es como está pensado §3 |
| | respaldo con nombre optativo, automático al apagar, con tope; volver «reemplaza todo», dicho al lado del botón | leído: [respaldos](https://support.exaroton.com/hc/en-us/articles/360019857278-Creating-and-restoring-backups) | igual, y mejor: lo de ahora se aparta |

## 3. El globito, bien hecho

- **Lo que hace falta para decidir no puede vivir sólo en el globito**, porque desaparece: [Nielsen Norman](https://www.nngroup.com/articles/tooltip-guidelines/)
  (regla 1) y [Carbon](https://carbondesignsystem.com/components/tooltip/usage/) coinciden. Es para sumar, no para avisar un peligro.
- **Todos o ninguno**: si algunas cosas lo tienen y otras no, nadie lo descubre (Nielsen, regla 5). Le da la razón a la regla 9 de Fran.
- **Con mouse y con teclado**, con flechita que señale de quién es, y sin tapar lo que explica (Nielsen, reglas 3 y 4).
- **Se va con Escape, se le puede poner el mouse encima y no desaparece solo**: [WCAG 1.4.13](https://w3c.github.io/wcag21/understanding/content-on-hover-or-focus.html).
- **Repetir el rótulo es ruido** (Nielsen, regla 2). El `title` de HTML no sirve: no sale con el teclado
  ([Inclusive Components](https://inclusive-components.design/tooltips-toggletips/)). Sin botones adentro.

## 4. Los textos que ya existen (medido el 24/12 en la note)

El archivo `minecraft/lang/es_ar.json` de los recursos que ya bajó Prism (1.21.1) trae 8803 textos.

| Qué | Nombre oficial | Explicación oficial |
|---|---|---|
| las 11 reglas de juego de §3 | 11 de 11 | **2 de 11** (dormir, enojo de todos) |
| dificultad (4) y modo (3) | 7 de 7 | **7 de 7** |
| 14 opciones de §4 (distancia, nubes, sombras…) | 14 de 14 | 1 de 14 (subtítulos), más las dos calidades de gráficos |
| sonidos (6) y teclas (agacharse, correr) | todos | ninguna: no hace falta |
| 43 monstruos de Born in Chaos | 43, **en inglés** | ninguna: repite el nombre |

- De los 100 mods de conejito, 71 traen textos y **31 en castellano de España, 24 de México, 17 de la Argentina** (se pisan entre sí). Born in Chaos sólo
  inglés y ruso: **el nombre en inglés es el que se ve en el juego**, así que es el que sirve para encontrarlo.
- Los nombres oficiales solos confunden: «Regenerar salud», «Ira universal», «Permitir que las criaturas destruyan». Sirven para **reconocer** la opción
  cuando se la busca en el juego o en internet, no para explicarla.

## 5. Qué cambia en la especificación

| `28` decía | Queda | Por qué |
|---|---|---|
| §1.9: el globito trae «Qué hace» y «Tené en cuenta» | igual, y además **lo que se pierde o echa a alguien se ve sin pasar el mouse** (al lado del botón y en la confirmación); «desde cuándo vale» es un rótulo fijo | §3: lo que desaparece no avisa peligros |
| §1.9: primero los textos oficiales | dificultad, modos, dormir, enojo y gráficos salen del archivo del juego; en lo demás, el **nombre oficial** va al pie del globito: «En Minecraft: Regenerar salud» | §4: hay nombre, casi nunca explicación |
| §3: Mundo es una página con diez secciones | un **índice fijo a la izquierda** y un tema por vez | Pterodactyl y Crafty; diez secciones en fila no se recorren |
| §4: «Sacar» | si otro mod del mundo lo necesita, lo dice antes | Modrinth 0.14.7 |
| §1.5: «Guardar» abajo | la barra aparece **sólo si tocaste algo**, y lo sin guardar no se pierde al cambiar de pestaña | la barra fija de Modrinth |

Nada de esto toca lo que Fran decidió textual.

## Conclusion

Se copia el orden de los paneles (un tema por pantalla, lo que no podés tocar no está y el server igual lo niega) y la barra fija de Modrinth. Se
agrega lo que nadie tiene: qué arruina un mod, qué se pierde, si te regala algo o te lo ganás. Los textos oficiales alcanzan para dificultad, modos y
dos reglas; el resto se escribe a mano, una vez, en el mismo dato que dibuja la opción, con el nombre oficial al pie para reconocerla. El globito suma;
el peligro se dice siempre a la vista.
