# Zombies Ate My Neighbors: Four Survivors — evaluación técnica de identidad de la pantalla de título

**Versión:** 0.1  
**Estado:** Requisito visual confirmado; solución técnica propuesta, pendiente de prototipo y validación.  
**Port de referencia:** `moshferatu/zombies-ate-my-neighbors-pc-port`  
**Commit auditado:** `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`

## 1. Decisión visual confirmada

La presentación de apertura debe conservar la identidad visual reconocible de *Zombies Ate My Neighbors* e incorporar **FOUR SURVIVORS** como subtítulo integrado en el logotipo.

El resultado buscado es que la pantalla de título identifique claramente esta versión independiente sin sustituir ni redibujar innecesariamente el logotipo original.

La decisión es de diseño. No significa que el cambio esté implementado ni autoriza a modificar la ROM o el repositorio upstream.

## 2. Distinción esencial: pantalla del juego y encabezado del launcher

El port contiene dos elementos que no deben confundirse:

1. **Presentación dentro del juego:** secuencia de logotipo y pantalla de título que ejecuta el juego al arrancar.
2. **Encabezado del launcher de PC:** imagen que el programa de configuración muestra como identidad visual de su propia ventana.

En el commit auditado, `tools/make_logo.c` genera un encabezado para el launcher a partir de la ROM que aporta el usuario. El comentario de `CMakeLists.txt` lo identifica expresamente como el encabezado del launcher. No es, por sí mismo, el mecanismo que dibuja el logotipo durante la partida.

Por tanto, modificar únicamente `zamn_logo.h` o el resultado de `tools/make_logo.c` no cumpliría el requisito de cambiar la pantalla que aparece al abrir el juego.

## 3. Cómo se construye la presentación de apertura

La inspección del port identifica este recorrido:

- `src/port/intro.c` implementa los tramos nativos de la rutina de introducción.
- `src/port/intro.h` documenta que el mapa de la primera capa se prepara en memoria de trabajo y se envía a VRAM en `$4000`; el segundo mapa se envía a `$6000`, y los gráficos de tiles a VRAM en `$0000`.
- Los datos comprimidos del mapa y de los tiles se leen de la ROM. No se mantienen como un conjunto de imágenes editables independientes dentro del repositorio.
- `src/port/logo.c` implementa los pasos temporales de la animación del logotipo: desplazamiento, ciclos de color, barrido, destello, espera y fundido.
- `src/port/frontend.h` documenta el trabajo de pantalla `intro_screen_job`, que actualiza colores, desplazamientos y un byte del mapa de tiles durante la animación.
- La pantalla de título y sus elementos de interfaz pertenecen a otra parte del frontend. El encabezado del port documenta dos sprites propios del título, además del fondo y los elementos del menú.

Esto significa que el logotipo visible no es simplemente una etiqueta de texto de SDL: forma parte de una presentación gráfica construida con datos de la ROM y rutinas de vídeo que el port reproduce.

## 4. Enfoque técnico recomendado

### 4.1. Conservar intacto el logotipo original

El logotipo original debe seguir siendo el elemento principal. El subtítulo debe ser una pieza gráfica nueva e independiente, diseñada expresamente para el proyecto.

### 4.2. Investigar una capa de presentación propia

La primera alternativa que debe evaluarse es componer el subtítulo como un elemento adicional de presentación del port, sin alterar el contenido de la ROM ni cambiar el estado heredado de WRAM.

Esta vía podría permitir:
- Mostrar el subtítulo en la presentación de apertura.
- Mantener intactos los datos originales del cartucho.
- Evitar que la personalización altere innecesariamente la lógica de la introducción.
- Separar el recurso visual propio de los recursos originales del juego.

No se da por confirmada la viabilidad de esta alternativa. Antes de implementarla habrá que localizar el punto común y correcto de composición de imagen, determinar cómo identificar de forma fiable la escena de introducción/título y comprobar que el elemento adicional respeta el escalado y los distintos modos de pantalla.

### 4.3. Evitar una modificación directa de la ROM como primera opción

No se recomienda comenzar parcheando los gráficos comprimidos de la ROM ni sustituyendo datos del cartucho. Esa estrategia aumenta el acoplamiento, complica la compatibilidad y exige un análisis de formatos y rutinas que no es necesario asumir de entrada.

Tampoco se debe escribir el subtítulo en direcciones WRAM elegidas por conveniencia: el port mantiene estructuras heredadas y el mapa de memoria disponible no cubre todas las escenas.

## 5. Requisitos de composición

El prototipo visual deberá cumplir estos criterios:

- El texto **FOUR SURVIVORS** debe leerse como subtítulo del logotipo, no como un segundo título competidor.
- Debe respetar la composición, proporciones y jerarquía del logotipo original.
- No debe ocultar ni interferir con las opciones del menú, como START y PASSWORD.
- Debe integrarse con la secuencia de apertura sin parpadeos, saltos de posición ni cambios de escala perceptibles.
- Debe comprobarse en los modos de pantalla admitidos por el port: 16:9, 16:10 y 21:9, además del modo original.
- Debe mantener legibilidad en ventana, pantalla completa y distintas resoluciones.
- El recurso añadido debe ser original y no contener material de la ROM extraído o redistribuido por el proyecto.
- La presentación debe poder desactivarse o aislarse durante pruebas de regresión si interfiere con capturas de referencia o comparaciones de vídeo.

## 6. Pruebas requeridas antes de aceptar el cambio

1. Capturar la secuencia original y registrar los fotogramas relevantes antes de introducir el subtítulo.
2. Determinar cuándo aparece el logotipo y cuándo queda estable en la pantalla de título.
3. Probar el subtítulo durante la animación y en el estado estable; decidir si debe acompañar toda la secuencia o aparecer solo al asentarse el logotipo.
4. Verificar que el menú conserva su posición, lectura y navegación.
5. Comparar capturas con y sin la capa adicional para comprobar que el resto de la imagen no cambia.
6. Comprobar los modos de aspecto y escalado admitidos.
7. Ejecutar las pruebas de regresión de vídeo y de la secuencia de apertura que estén disponibles.
8. Confirmar que la ruta original de arranque sigue funcionando cuando la personalización está desactivada.

## 7. Archivos del upstream identificados

Auditoría realizada sobre el commit `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`.

- [`src/port/intro.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/intro.c): tramos de la rutina de introducción.
- [`src/port/intro.h`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/intro.h): mapas, tiles, VRAM y secuencia de llamadas.
- [`src/port/logo.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/logo.c): animación del logotipo.
- [`src/port/logo.h`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/logo.h): etapas y direcciones relacionadas.
- [`src/port/frontend.h`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/frontend.h): composición de la introducción y pantallas del frontend.
- [`tools/make_logo.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/tools/make_logo.c): extracción del logotipo para el encabezado del launcher, no para modificar directamente la pantalla del juego.
- [`CMakeLists.txt`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/CMakeLists.txt): separación entre la herramienta del launcher y el código de la presentación del juego.

## 8. Límites y estado

Este documento registra una decisión visual y una evaluación estática del código. No se ha generado un diseño gráfico final, no se ha ejecutado el juego, no se ha probado una composición de subtítulo y no se ha modificado el port original.

La solución definitiva debe elegirse después de disponer de capturas de la presentación real y de un entorno que permita compilar y comparar el resultado.

---

**Criterio de cierre:** el requisito se considerará satisfecho cuando la pantalla de apertura de **Zombies Ate My Neighbors: Four Survivors** conserve el logotipo original y muestre el subtítulo **FOUR SURVIVORS** con integración visual limpia, sin alterar el funcionamiento del menú ni la lógica original del juego.
