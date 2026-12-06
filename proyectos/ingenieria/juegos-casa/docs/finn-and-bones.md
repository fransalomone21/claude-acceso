# Finn and Bones: versión, eventos por fecha y cómo jugarlos

Investigación del 06/12/2026 (sesión de juegos-casa), pedida por Fran mientras jugaba en la notebook (nivel 12,
mapa 1 completo): guardar el progreso, saber si es la mejor versión, pantalla completa, los eventos y niveles
desbloqueados, y si hay continuación o fan-made. Regla de Fran: **no avanzarle el progreso ni perderlo**.

## Fuentes

| Fuente | Qué dio |
|---|---|
| [Wiki de fans, «Game Versions»](https://finn-bones.fandom.com/wiki/Game_Versions) | hay tres versiones: HTML5 (2018, menos calidad), Flash por Ruffle y **la de Flashpoint, la más completa**, la única con mazmorras diarias y legendarias, que «acepta que cambies la fecha de la computadora» para abrirlas |
| [Archivo HTML5 en GitHub (daniemun)](https://github.com/daniemun/FinnAndBones-Archive) | la HTML5 se cuelga al terminar las mazmorras 8 y 16; el código está ofuscado; nadie la mantiene |
| [Wiki de Adventure Time, «Finn & Bones»](https://adventuretime.fandom.com/wiki/Finn_%26_Bones) | juego oficial de Cartoon Network (2013); jefe final y medallas; sin secuela |
| Base de Flashpoint (`flashpoint.sqlite`) | dos entradas: Flash 2013 (Heavy Boat, `cd5d8a3f...`) y HTML5 2018 (`94b5393f...`) |
| `dailyBonus.di` del paquete del juego | `SpecialEvents`: mazmorra **legendaria de hielo** del 25 al 27/11/2013 y **de fuego** del 29/11 al 1/12/2013; más bonos de XP y dificultad del 22 al 28/11/2013; bonos semanales viernes a domingo |
| Búsqueda web (3) | ninguna secuela, remake ni fan-made jugable |
| [RunAsDate (NirSoft)](https://www.nirsoft.net/utils/run_as_date.html) | corre UN programa con otra fecha sin cambiar el reloj de Windows |

## Conclusion

- La versión que Fran tiene (Flashpoint, Flash 2013) **es la mejor**: no hay otra que reemplazarle.
- Los carteles «Available on 11/25/2013» y «11/29/2013» **no son mapas trabados**: son las dos mazmorras
  legendarias, un evento de Acción de Gracias de 2013 que el juego abre comparando la fecha del sistema con
  `SpecialEvents`. El mapa 2 se abre con la flecha azul, sin fecha.
- Para jugarlas, el juego tiene que ver una fecha de esos días. Se hace con **RunAsDate** sobre el Flash Player
  solo (el resto de la máquina sigue en la fecha real). El guardado es el mismo archivo con cualquier fecha:
  el progreso sigue, no se avanza ni se pierde. Respaldo previo con MD5.
- Pantalla completa: Ctrl+F en el Flash Player (menú Ver).
- Sin continuación ni fan-made.
