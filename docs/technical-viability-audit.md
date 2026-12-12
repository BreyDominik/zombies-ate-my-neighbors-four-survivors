# Auditoría de viabilidad técnica — Zombies Ate My Neighbors: Four Survivors

**Versión:** 0.1  
**Estado:** Revisión documental ampliada; validación dinámica pendiente.  
**Port de referencia:** `moshferatu/zombies-ate-my-neighbors-pc-port`  
**Commit de auditoría estructural:** `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`

## 1. Conclusión ejecutiva

La ampliación a cuatro jugadores es técnicamente abordable como una evolución del port nativo, pero no puede resolverse aumentando únicamente el número de mandos. Las restricciones están distribuidas entre la entrada, la representación de películas, el inicio de jugadores, las páginas de ejecución, el scheduler, la lógica cooperativa, el HUD, la cámara, el radar y las estructuras de estado.

La estrategia de menor riesgo sigue siendo:

1. Establecer y registrar una línea base compilable.
2. Implementar un registro nativo aislado de cuatro identidades.
3. Ampliar y probar la entrada y la infraestructura de pruebas.
4. Medir la viabilidad de cuatro actores en el scheduler y el renderizado.
5. Adaptar progresivamente las rutinas heredadas que hoy expresan A/B.

No se recomienda modificar todavía las estructuras WRAM ni crear los hilos de P3/P4.

## 2. Restricciones estructurales verificadas

### 2.1. Entrada y reproducción

- `src/analysis/movie.h` define `MOVIE_PORTS 2`; `Movie` contiene dos pistas.
- `src/pad.h` define `PAD_MAX MOVIE_PORTS`. El comentario del módulo indica que un tercer mando se detecta y se ignora.
- La ampliación debe incluir el sistema de entrada en vivo y el formato/lector de películas. Si solo se amplía SDL, las pruebas deterministas seguirán limitadas a dos puertos.
- También deben revisarse el teclado, la configuración de controles, las herramientas de grabación/reproducción y los puntos que llaman a `snes_setButtonState`.

### 2.2. Inicio de jugadores y páginas

- `src/port/level_scene.c`: `players_seed()` recibe `bool seeded[2]` y recorre dos participantes.
- `players_begin()` crea los hilos de los jugadores mediante `thread_spawn_low()` y actualmente recorre dos participantes.
- `src/port/page.h` define `PAGE_SLOT_COUNT 2`.
- `src/port/level_scene.h` documenta que el registro de nivel contiene las coordenadas de inicio X/Y con cuatro bytes por jugador. Esto no demuestra por sí solo cuántos registros válidos existen en todos los niveles ni que haya posiciones utilizables para cuatro jugadores.
- La creación de P3/P4 exige verificar el origen de los registros de inicio, la asignación de páginas, los argumentos de hilo y las referencias al registro del jugador.

### 2.3. Scheduler y capacidad de actores

El scheduler no debe tratarse como una simple tabla de 24 espacios:

- Hay 24 slots de hilo en total.
- `thread_spawn_low()`, utilizado para iniciar los jugadores, busca en los primeros 15 slots.
- La ruta general `thread_spawn()` puede utilizar los 24 slots.
- `spawn_has_room()` aplica dos límites distintos: carga ponderada máxima 138 y un máximo de 18 hilos vivos.
- El límite de carga ponderada no equivale al número de actores. Cada tipo de actor aporta un peso diferente.
- Los seis slots que quedan fuera del límite de 18 hilos vivos no deben considerarse automáticamente libres para jugadores; hay que identificar qué tareas del motor los necesitan y medir la ocupación real.

**Trabajo pendiente:** instrumentar sesiones representativas, registrar slots y carga a lo largo del tiempo, y determinar el coste incremental de dos actores adicionales en niveles de distinta complejidad.

### 2.4. Lógica de juego dependiente de A/B

La auditoría identificó referencias explícitas a los dos jugadores en:

- `step_tether_blocked()`: restricción de separación/cooperación.
- `partner_near()`: consulta de proximidad del compañero.
- `nearest_player_dist()` y la lógica de aparición de enemigos.
- Rutinas de cámara, selección OAM, radar y renderizado del HUD.
- Rutinas que consultan registros o estados de A y B directamente.

Estas referencias deben clasificarse por semántica. Algunas pueden generalizarse a una colección de jugadores; otras pueden necesitar reglas específicas, por ejemplo, elegir al jugador más cercano, comprobar si existe al menos un compañero o mantener una pareja concreta para una mecánica.

No debe sustituirse mecánicamente cada referencia A/B por un bucle de cuatro elementos sin definir primero la regla de juego equivalente.

## 3. Subsistemas que requieren diseño específico

| Subsistema | Estado actual observado | Trabajo requerido |
| --- | --- | --- |
| Identidad | Referencias heredadas A/B | Registro lógico P1–P4 y capa de compatibilidad |
| Entrada | Dos puertos | Cuatro dispositivos y asignación estable |
| Películas | Dos pistas | Formato y herramientas reproducibles para cuatro entradas |
| Inicio de nivel | Dos participantes | Verificar registros de inicio y creación de actores |
| Scheduler | 24 slots; límites adicionales | Medición de carga y reserva de recursos |
| Páginas | Dos slots de jugador | Evaluar asignación de páginas y direct page |
| Cooperación | Consultas A/B | Definir semántica para tres o cuatro participantes |
| Cámara | Centro y seguimiento basados en A/B | Gestor de grupos y cámaras divididas |
| HUD | Dos lados: P1/P2 | Cuatro paneles o una composición alternativa |
| OAM/radar | Identificadores y referencias A/B | Generalizar selección, identidad y representación |
| Estado individual | Campos con stride por jugador para dos | Validar límites, propiedad y sincronización |
| Rescates/progreso | Algunas comprobaciones combinan dos slots | Definir cómo se agregan resultados de cuatro jugadores |

## 4. Estado individual y memoria heredada

La auditoría previa documentó campos de salud, inventario, selección de armas/objetos, vidas y puntuación con organización para dos participantes.

Puntos de atención:

- Las vidas se almacenan en una dirección con desplazamiento por jugador; el código de inicio y muerte observado está escrito para dos participantes.
- Las estructuras de inventario utilizan strides por jugador. Antes de ampliar el stride o los índices, deben revisarse las rutinas de acceso y los casos en los que algunos IDs pueden exceder los arrays.
- Los slots de puntuación no siguen una organización trivial equivalente a la de todos los demás campos.
- `src/port/menus.h` denomina `W_PLAYERS_CHARACTERS` a `0x1e84`, dirección que el mapa WRAM parcial también identifica en el contexto de los slots de puntuación. Puede tratarse de reutilización contextual o de un alias, pero requiere trazas antes de asignarle un significado definitivo.
- `player_frame.c` consulta dos palabras de rescate para determinar si el nivel puede continuar. La regla de progreso con cuatro participantes debe definirse y verificarse.

El mapa `docs/wram-map.md` del port es parcial y procede de trazas acotadas. No constituye una autorización para reutilizar direcciones sin análisis adicional.

**Decisión técnica:** el Player Manager inicial debe mantener su registro nativo fuera de WRAM. La compatibilidad con el estado heredado se añadirá después de identificar una fuente de verdad por campo.

## 5. Cámara y HUD

### Cámara

El port ya implementa una cámara compartida para dos participantes. La ampliación requiere definir cómo se forman los grupos de cámara cuando hay tres o cuatro jugadores, cuándo se divide la vista y cómo se vuelve a unir.

El requisito funcional confirmado para Zombies Ate My Neighbors: Four Survivors es cámara compartida cuando los jugadores están agrupados y dividida cuando se separan, con retorno a la vista compartida al reunirse. La histéresis sigue siendo necesaria para evitar alternancias rápidas.

La distribución en cuatro cuadrantes es una hipótesis de diseño, no una capacidad ya demostrada del renderizador. Debe probarse con el sistema de composición, límites de renderizado, escalado y HUD.

### HUD

`src/port/hud.h` define dos lados, `HUD_SIDE_P1` y `HUD_SIDE_P2`. El código de dibujo está organizado alrededor de dos paneles y sus posiciones en el tilemap.

No basta con duplicar los paneles: deben verificarse el presupuesto de ciclos, las actualizaciones parciales, la puntuación, los contadores individuales y la legibilidad en cámara dividida.

## 6. Clasificación inicial de pruebas

La auditoría de CMake confirma que no se debe asumir que `ctest` ejecutará la batería: el proyecto define ejecutables de prueba individuales y no se encontró `enable_testing()` ni `add_test()` en el archivo revisado.

### Pruebas iniciales sin ROM

Los siguientes ejecutables contienen pruebas que pueden funcionar con datos sintéticos o sin cargar una ROM:

- `zamn_test_video`
- `zamn_test_registers`
- `zamn_test_scale`
- `zamn_test_smooth`
- `zamn_test_twinstick`
- `zamn_test_cheats`

### Pruebas con recursos adicionales

- `zamn_test_radar`: requiere ROM y película de entrada.
- `zamn_test_layers`: requiere ROM y película.
- `zamn_test_player`: requiere ROM y una o más películas.
- Otras pruebas de cosimulación, audio o ejecución del juego deben clasificarse según sus argumentos y recursos documentados.

No disponer de ROM o películas no convierte una prueba en un fallo: debe registrarse como **BLOCKED**. No se deben subir recursos protegidos al repositorio.

## 7. Orden recomendado de ingeniería

1. **Línea base:** compilar y ejecutar pruebas sin ROM en Codespaces; registrar versiones y resultados.
2. **Player Manager aislado:** cuatro identidades, ciclo de vida y pruebas unitarias, sin WRAM ni cambios de gameplay.
3. **Contrato de entrada:** ampliar la asociación entre dispositivos e identidades; mantener por separado el índice de dispositivo y PlayerId.
4. **Películas y pruebas:** ampliar la infraestructura determinista para poder reproducir cuatro entradas.
5. **Viabilidad del motor:** instrumentar scheduler, páginas, registros de inicio, OAM, radar y memoria.
6. **Actores adicionales:** implementar P3/P4 solo cuando la fase anterior identifique una ruta segura.
7. **Estado individual y gameplay:** adaptar salud, vidas, puntuación, inventario, rescates, cooperación y HUD.
8. **Cámara híbrida:** implementar agrupación, división, histéresis y retorno a cámara compartida.
9. **Validación local:** probar cuatro mandos, renderizado, rendimiento y comportamiento en la notebook.

## 8. Criterios para autorizar la primera modificación del motor

No iniciar cambios de gameplay hasta que se cumpla lo siguiente:

- La compilación de referencia se reproduce en el entorno remoto.
- Las pruebas sin ROM se ejecutan y sus resultados quedan registrados.
- El Player Manager aislado tiene diseño e interfaces revisados.
- Existe una estrategia comprobable para cuatro fuentes de entrada y cuatro pistas de prueba.
- Se dispone de mediciones de ocupación del scheduler en sesiones representativas.
- Se ha identificado cómo se asignarán páginas, registros de inicio y referencias de actor para P3/P4.
- Las ambigüedades WRAM relevantes se han resuelto con trazas o permanecen encapsuladas sin reutilización.

## 9. Alcance y limitaciones de esta auditoría

Esta revisión es documental. No se ha compilado el port, ejecutado el juego, conectado mandos ni medido el scheduler en tiempo de ejecución. Las conclusiones sobre capacidad real de cuatro actores permanecen pendientes de validación dinámica.

El repositorio original de moshferatu no se ha modificado. Este documento registra análisis para Zombies Ate My Neighbors: Four Survivors y no constituye una afirmación de compatibilidad oficial con Co-op Anything.
