# Input Frame core v0.1

**Estado:** implementación aislada propuesta en PR #14; pendiente de CI y revisión.  
**Dependencia:** Player Manager v0.1 (rama base de este PR).  
**Lenguaje:** C11.  
**Dependencias externas:** ninguna.

## Propósito

Este módulo materializa únicamente el contrato de instantánea por frame del diseño Input Manager. Permite publicar y consultar una muestra de entrada neutral por cada identidad lógica P1–P4.

Cada muestra contiene:
- indicador explícito de validez;
- máscara opaca de acciones de 32 bits;
- ejes de movimiento X/Y;
- ejes de apuntado X/Y, todos en rango `int16_t`.

El módulo no interpreta los bits de acción ni modifica/clampa los ejes. La traducción de controles y la calibración pertenecen a capas posteriores.

## API

- `input_frame_begin`: inicia un frame e invalida las cuatro muestras anteriores.
- `input_frame_set`: publica o reemplaza la muestra de un jugador.
- `input_frame_get`: obtiene una muestra válida o devuelve NULL.
- `input_frame_clear_player`: invalida una muestra sin modificar las demás.

Los IDs proceden de `player_manager.h`, por lo que la identidad permanece desacoplada del orden de detección de dispositivos.

## Pruebas

Siete pruebas unitarias cubren:
1. reinicio de muestras al comenzar un frame;
2. aislamiento entre cuatro jugadores;
3. reemplazo de una muestra sin alterar las demás;
4. limpieza individual;
5. conservación del rango completo de acciones y ejes;
6. rechazo de muestras/IDs inválidos;
7. argumentos nulos.

## Límites explícitos

No implementa todavía:
- enumeración ni asignación de mandos;
- teclado, SDL, hotplug o reconexión;
- interpretación de botones, twin-stick o hotkeys;
- políticas de desconexión;
- grabación/reproducción de películas;
- conexión con el motor o con WRAM;
- llamadas a puertos SNES.

El módulo es un transporte de muestras, no un Input Manager completo. La asignación de dispositivos y las políticas de desconexión permanecen pendientes de decisión; no se han codificado por suposición.

## Validación

No declarar CI satisfactoria hasta que GitHub Actions compile el módulo y ejecute CTest en el PR. Tampoco representa integración con el port ni demuestra cuatro personajes jugables.
