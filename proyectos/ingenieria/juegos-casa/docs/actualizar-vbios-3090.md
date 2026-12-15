# Actualizar la BIOS de la Zotac 3090 (para Resizable BAR)

Hoja para abrir desde el celular. Escrita el 2026-12-15. **HECHO el 2026-12-15, 01:40, con el sí de Fran: BAR1 pasó
de 256 a 32768 MiB, medido a las 01:50.** Sin pantalla negra ni errores. Queda como hoja de rescate.

> Orden que anduvo: Resize BAR apagado → programa de Zotac (un minuto, reinicia solo) → imagen → Resize BAR en Automática.

## Antes (una sola vez)

1. Que no haya tormenta ni cortes de luz. Nada de apuro: lleva unos 15 minutos.
2. Tener a mano un cable HDMI o DisplayPort que llegue del monitor a la **placa madre** (el plan B).
3. Reiniciar a la BIOS (**Supr**) y en **Opciones avanzadas → Configuración del subsistema PCI**:
   **Compatibilidad con Resize BAR** en **Deshabilitada**. Lo demás no se toca. **F10**.
   *Por qué: a otros dueños de Zotac les quedó la pantalla negra al reiniciar con Resizable BAR ya prendido.*

## La actualización

4. De vuelta en Windows, la sesión corre `scripts/preparar-actualizacion-placa.ps1`: cierra lo que usa la placa y evita
   que se apague la pantalla. Tiene que dar todo VERDE.
5. Fran cierra lo demás (Spotify, navegador, Claude incluido) y abre
   `C:\Games\_respaldos\vbios-zotac-3090\actualizador-zotac\ZT-A30900J-10P_rebar.exe`.
6. **No tocar nada hasta que termine**, aunque la pantalla parpadee o quede negra un rato. Puede reiniciar solo.
7. **Si da error: NO reiniciar.** Volver a abrir el mismo programa. (Es lo que indica NVIDIA, leído en un resumen.)
8. Si dice que la placa no es compatible, no escribió nada: cerrar y avisar.

## Después

9. Con imagen y Windows andando, se mide la BIOS de la placa con GPU-Z (fecha 05/03/21).
10. Recién ahí, a la BIOS otra vez: **Compatibilidad con Resize BAR** en **Automática**. **F10**.
11. Comprobar: `nvidia-smi -q -d MEMORY` → BAR1 cerca de 32768 MiB (hoy, 256).
12. `preparar-actualizacion-placa.ps1 -Restaurar` vuelve los tiempos de pantalla.

## Si no hay imagen

En este orden, y parando apenas vuelva:

1. Esperar 5 minutos completos. No cortar la luz antes.
2. Apagar, desenchufar y **borrar la configuración de la BIOS** (Clear CMOS: puente o sacar la pila 5 minutos). Es lo
   que más les resultó a otros. Después hay que volver a prender el perfil de la RAM (D.O.C.P., 3000).
3. Enchufar el monitor a la **placa madre** (HDMI o DisplayPort): el Ryzen 5700G tiene video propio. Si tampoco da
   imagen, sacar la 3090 y probar así.
4. Con imagen por la placa madre y la 3090 puesta, volver a correr el programa de Zotac.
5. Último recurso: escribir el respaldo con NVFlash. El respaldo está en `C:\Games\_respaldos\vbios-zotac-3090` y hay
   una copia idéntica publicada: TechPowerUp, VGA BIOS 229495 (MD5 `f7f54e00b98c9636b11bdd193de6b8f5`).

## Lo que se comprobó

| Qué | Resultado |
|---|---|
| Modelo | Trinity OC, ZT-A30900J-10P (boost 1710, +10 % de consumo, subsistema 19DA:1613) |
| BIOS actual | 94.02.42.80.9F del 06/01/21, sin Resizable BAR; MD5 igual a TechPowerUp 229495 |
| Archivo de Zotac | de zotac.com; sin firma digital; Defender limpio; VirusTotal 0 de 72 (análisis de hace 4 años) |
| Qué trae adentro | 94.02.42.80.9F del 05/03/21, mismo subsistema, sumas correctas; cambian 8 de 244 bloques de 4 KB |
| No coincide | el MD5 de esa BIOS con el de TechPowerUp 231771; no se sabe por qué |
| Driver del programa | `nvflash.sys` 1.10.0; la lista de bloqueo de Windows llega hasta 1.9.x |
| Respaldos | partidas de las cinco instalaciones y punto de restauración (15/12 01:11) |

## Experiencias de otros

- Trinity OC: al menos dos dueños cuentan que anduvo; uno habla de 7 a 10 % más en sus juegos.
- Zotac 3060 Ti con placa B450: mismo síntoma que acá, resuelto (Tom's Hardware, hilo 3892062, leído entero).
- Trinity 3080 y 3070 Twin Edge: pantalla negra al reiniciar; se recuperaron borrando la CMOS o arrancando con el
  video integrado.
- Trinity común: el programa la rechazó por no compatible. No es este modelo.
- No apareció ningún caso de placa muerta con este archivo. Salvo el hilo de Tom's Hardware, son de Reddit y se
  leyeron por el resumen del buscador: `probable`.
