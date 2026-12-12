# Zombies Ate My Neighbors: Four Survivors — plan de implementación del Player Manager

**Versión:** 0.1  
**Estado:** Plan en ejecución; Fase 0 verificada parcialmente y primer módulo aislado de Fase 1 implementado en el PR #7, pendiente de revisión y fusión.  
**Documento relacionado:** [Player Manager — diseño v0.1](player-manager-design.md)

## 1. Objetivo

Convertir el diseño conceptual del Player Manager en una secuencia de cambios pequeños, comprobables y reversibles. El primer objetivo no es hacer funcionar inmediatamente cuatro personajes en el nivel, sino establecer una representación nativa y verificable de hasta cuatro jugadores sin alterar todavía las estructuras heredadas de dos jugadores.

Este documento define el plan general. La primera implementación aislada existe en la rama `feat/player-manager-core-v0.1` y se presenta en el [PR #7](https://github.com/BreyDominik/zombies-ate-my-neighbors-four-survivors/pull/7). No está fusionada ni integrada con el port.

## 2. Base técnica y restricciones verificadas

La revisión del port original se realizó sobre el commit `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`.

- `src/port/level_scene.c`: `players_begin()` recorre dos jugadores, prepara los datos de inicio y crea un hilo por jugador mediante `thread_spawn_low()`.
- `src/port/level_scene.c`: `players_seed()` inicializa datos de dos participantes.
- `src/port/page.h`: `PAGE_SLOT_COUNT` vale 2.
- `src/port/page.c`: la página del jugador prepara registros, inventario y datos de la rutina original.
- `src/port/thread.h`: el scheduler dispone de 24 slots; `thread_spawn_low()` busca en los primeros 15.
- La ruta general de aparición tiene límites adicionales: `spawn_has_room` considera un máximo de 18 hilos vivos y una carga ponderada máxima de 138. Estos límites no equivalen a la disponibilidad de slots de `thread_spawn_low()`; debe medirse el consumo real y determinarse qué clases de hilo compiten por cada recurso.
- `src/pad.h` y `src/analysis/movie.h`: la entrada y la infraestructura de grabación/reproducción están dimensionadas alrededor de dos puertos.
- Cámara, HUD, proximidad, OAM, radar y estado del jugador contienen supuestos explícitos sobre A/B.
- El mapa WRAM disponible es parcial. No se deben asignar nuevos significados ni ampliar estructuras heredadas por extrapolación.

**Consecuencia:** el Player Manager puede comenzar como registro nativo independiente, pero la creación de cuatro actores requiere una fase posterior de viabilidad del scheduler, las páginas de jugador, los registros de inicio y el renderizado.

## 3. Alcance de la primera implementación

La primera entrega de código deberá limitarse a un registro nativo de cuatro identidades lógicas.

### Incluido

- Capacidad fija de cuatro registros, identificados como P1–P4 (índices lógicos 0–3).
- Inicialización y limpieza del gestor.
- Registro y baja controlada de un jugador.
- Consulta por identificador y enumeración de jugadores registrados y activos.
- Estados de ciclo de vida definidos en el documento de diseño: Unregistered, Ready, Active, Out y Disconnected.
- Asociación lógica de una fuente de entrada como trabajo posterior. El PR #7 no incluye binding de dispositivos porque la política de entradas compartidas y desconexión aún no está definida.
- Pruebas de límites, duplicados, transiciones y aislamiento entre registros.

### Excluido de esta primera entrega

- Crear o ejecutar los hilos de los jugadores P3 y P4.
- Cambiar `PAGE_SLOT_COUNT`, `players_begin()` o `players_seed()`.
- Escribir nuevos datos en WRAM o reinterpretar direcciones existentes.
- Modificar puntuación, vidas, salud o inventarios heredados.
- Ampliar SDL, grabación/reproducción o configuración de mandos.
- Cambiar cámara, HUD, OAM, radar, enemigos o lógica cooperativa.
- Modificar la ROM original.

## 4. Modelo de datos propuesto

La implementación debe seguir las convenciones reales de tipos, nombres y gestión de memoria del proyecto. Como punto de partida, contemplará:

- `PlayerId`: identificador lógico validable dentro del intervalo 0–3.
- `PlayerLifecycleState`: estados Unregistered, Ready, Active, Out y Disconnected.
- `Player`: identidad, estado, asociación de entrada y referencias opacas a recursos del actor cuando existan.
- `PlayerManager`: cuatro registros y contadores o máscaras derivadas solo si son necesarios.

No duplicar todavía dentro de este registro los campos de salud, vidas, puntuación o inventario que actualmente residen en estructuras heredadas. Antes se debe decidir cuál será la fuente de verdad de cada campo y cómo se sincronizará con la capa de compatibilidad. La representación definitiva de handles y dispositivos queda sujeta a inspección de las convenciones existentes.

## 5. Secuencia de trabajo

### Fase 0 — Preparación y línea base

1. Confirmar el commit base del port que se utilizará como referencia.
2. Identificar las convenciones de módulos, headers, pruebas y registro de fuentes en CMake.
3. Ejecutar compilación y pruebas existentes en un entorno Linux o Windows compatible.
4. Registrar resultados como línea base, sin atribuir fallos preexistentes a cambios futuros.

**Salida:** configuración headless y seis pruebas sin ROM verificadas en GitHub Actions. La compilación de todos los objetivos sigue bloqueada por un fallo en una biblioteca de referencia de sonido usada solo por pruebas; las rutas con ROM y películas siguen pendientes. No se modifica la lógica del juego.

### Fase 1 — Registro nativo aislado

1. Incorporar el módulo Player Manager siguiendo la estructura de `src/port`.
2. Implementar capacidad de cuatro registros, inicialización, registro, baja y consultas.
3. Validar IDs, duplicados, estados y transiciones.
4. Mantener el módulo independiente de WRAM, ROM, SDL y scheduler.
5. Añadir pruebas unitarias siguiendo el marco de pruebas ya utilizado por el repositorio.

**Estado:** prototipo implementado en el PR #7. El módulo C11 registra P1–P4, gestiona READY/ACTIVE, ofrece consultas, conteos y enumeración estable, y rechaza IDs y transiciones inválidas. La versión inicial de 14 casos pasó en Ubuntu 24.04; la revisión ampliada a 17 casos está pendiente de la ejecución CI más reciente. El prototipo no incluye todavía OUT, DISCONNECTED ni asociación de entrada; tampoco está integrado con el port.

**Criterio de salida:** cuatro registros pueden coexistir y consultarse de forma determinista; operaciones con IDs inválidos o transiciones no permitidas fallan de forma controlada; las pruebas existentes siguen pasando.

### Fase 2 — Contrato de entrada y ciclo de vida

1. Auditar cómo el frontend representa dispositivos, desconexiones y reasignaciones.
2. Definir un contrato de asociación entre PlayerId y fuente de entrada sin asumir que el índice del dispositivo equivale al ID lógico.
3. Especificar qué significa Ready, Active, Out y Disconnected para las reglas de partida.
4. Determinar cómo se comportan uniones y salidas durante una partida y entre niveles.

**Criterio de salida:** contrato documentado y probado con fuentes simuladas; aún sin cambiar el límite de dos puertos del juego.

### Fase 3 — Viabilidad del motor para cuatro actores

1. Trazar el consumo de slots del scheduler durante inicio de nivel, partida normal, aparición de enemigos, efectos y transiciones.
2. Distinguir los slots de `thread_spawn_low()`, los límites de `spawn_has_room` y la carga ponderada.
3. Auditar `PAGE_SLOT_COUNT`, las páginas directas por jugador y el ciclo de vida de sus registros.
4. Determinar cómo se obtienen las coordenadas de inicio para cada participante y validar si los datos de nivel contienen posiciones adicionales.
5. Auditar las rutinas que indexan jugadores A/B y clasificarlas como extensibles, adaptables mediante compatibilidad o intrínsecamente limitadas.
6. Evaluar el coste de ampliar OAM, radar, HUD y cámara para cuatro identidades.
7. Registrar decisiones y pruebas requeridas antes de autorizar cambios estructurales.

**Criterio de salida:** informe de viabilidad con límites medidos, archivos afectados, riesgos y estrategia elegida. No se amplía el número de actores hasta completar esta fase.

### Fase 4 — Adaptación incremental de actores

Solo después de aprobar la Fase 3:

1. Introducir una capa de compatibilidad que mantenga operativas las rutas originales A/B.
2. Ampliar el registro y la creación de actores de forma controlada.
3. Adaptar primero las rutinas centrales de identidad, posición y actualización.
4. Incorporar pruebas de regresión para uno y dos jugadores antes de probar tres y cuatro.
5. No reutilizar direcciones WRAM ni asumir strides nuevos sin evidencia de trazas y documentación.

**Criterio de salida:** cuatro actores pueden inicializarse, actualizarse y eliminarse sin corromper la partida; el modo original de uno/dos jugadores conserva su comportamiento de referencia.

### Fase 5 — Estado individual y sistemas visibles

Orden propuesto:

1. Entrada independiente por jugador.
2. Salud y vidas individuales.
3. Puntuación individual.
4. Inventario individual.
5. HUD de cuatro participantes.
6. Cámara híbrida: compartida cuando el grupo está reunido y dividida cuando se separa; histéresis entre umbrales para evitar cambios repetidos. La distribución en cuatro cuadrantes sigue siendo una hipótesis técnica por validar.
7. Lógica cooperativa: proximidad, restricciones de separación, rescates y aparición de enemigos.

Cada sistema requiere pruebas específicas y una comprobación de regresión del modo original.

### Fase 6 — Integración, rendimiento y aceptación

1. Ejecutar pruebas automatizadas y sesiones de juego completas.
2. Comprobar reconexión, desconexión, muerte, reaparición, cambio de nivel y fin de partida.
3. Medir rendimiento con cuatro jugadores y carga alta de enemigos/efectos.
4. Verificar que los estados individuales no se mezclan entre participantes.
5. Documentar limitaciones conocidas y preparar una versión experimental separada.

## 6. Archivos candidatos a inspección o modificación

La lista es orientativa; cada cambio debe justificarse con evidencia y mantenerse acotado.

- `src/port/level_scene.c` y `src/port/level_scene.h`: inicialización y creación de participantes.
- `src/port/page.c` y `src/port/page.h`: páginas y registros de jugador.
- `src/port/thread.c` y `src/port/thread.h`: scheduler y disponibilidad de slots.
- `src/pad.c`, `src/pad.h`, frontend SDL y `src/analysis/movie.*`: entrada, captura y reproducción.
- `src/port/player.c` y `src/port/player.h`: estado y rutinas del jugador.
- `src/port/camera.c`, `src/port/hud.c`, `src/port/oam.c`, `src/port/radar_thread.h`: presentación y referencias a jugadores.
- `src/port/step.c`, `src/port/spawnlist.c`, `src/port/collide.h`: lógica cooperativa, proximidad y aparición.
- CMake y herramientas de prueba: integración del nuevo módulo y cobertura.

## 7. Riesgos y decisiones pendientes

- **Permisos y licencia del port de origen:** la revisión del repositorio upstream no encontró una licencia general para el port; la licencia MIT localizada corresponde únicamente al componente LakeSnes. Antes de copiar, modificar o distribuir código derivado del port, se deben aclarar los derechos aplicables y obtener autorización o una licencia adecuada. No asumir que la visibilidad pública del repositorio concede esos permisos.


- **Capacidad del scheduler:** 24 slots totales no garantizan cuatro slots libres para jugadores. Los límites de creación y carga deben medirse en escenarios reales.
- **Páginas por jugador:** las páginas directas y los registros están organizados para dos jugadores en las rutas auditadas.
- **Datos de inicio:** no se ha demostrado que todos los niveles tengan cuatro posiciones de inicio válidas.
- **WRAM:** el mapa es parcial y contiene direcciones con usos dependientes de contexto; no se asignarán extensiones especulativas.
- **Compatibilidad A/B:** numerosas rutinas hacen referencia directa a los dos jugadores.
- **Entrada y películas:** ampliar mandos exige revisar también grabación, reproducción, configuración y herramientas.
- **HUD y renderizado:** las estructuras actuales reflejan dos lados; cuatro participantes requieren diseño y validación adicionales.
- **Comportamiento del juego:** puntuación, vidas, rescates, inventarios y aparición de enemigos deben comprobarse con cuatro identidades.

## 8. Criterios generales de aceptación

- El registro nativo administra cuatro identidades estables sin depender de WRAM.
- Las operaciones inválidas no producen escrituras fuera de límites ni estados incoherentes.
- La entrada lógica puede asociarse sin confundir el ID del jugador con el índice físico del dispositivo.
- La implementación se incorpora mediante cambios pequeños y pruebas reproducibles.
- Las rutas originales de uno/dos jugadores conservan su comportamiento de referencia.
- Ninguna ampliación de WRAM o de estructuras heredadas se basa en suposiciones.
- La capacidad de cuatro actores se declara compatible solo después de superar las pruebas de scheduler, páginas, inicio de nivel y renderizado.

## 9. Referencias técnicas

Port original, commit auditado:  
https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/tree/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb

Archivos principales:
- [level_scene.c](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/level_scene.c)
- [page.h](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/page.h)
- [thread.h](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/thread.h)
- [pad.h](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/pad.h)
- [wram-map.md](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/docs/wram-map.md)
