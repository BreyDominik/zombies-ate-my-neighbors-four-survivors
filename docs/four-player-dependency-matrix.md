# Zombies Ate My Neighbors: Four Survivors — matriz ampliada de dependencias de dos jugadores

**Versión:** 0.1  
**Estado:** Auditoría estática ampliada; pendiente de validación dinámica y revisión exhaustiva de índices.  
**Port de referencia:** `moshferatu/zombies-ate-my-neighbors-pc-port`  
**Commit auditado:** `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`

## 1. Propósito y alcance

Esta matriz amplía la auditoría de viabilidad técnica. Reúne los puntos del port que contienen referencias explícitas a los jugadores A/B, límites de dos participantes o estructuras asociadas.

El objetivo es evitar una ampliación superficial del número de mandos. Cuatro jugadores requieren que el motor pueda registrar, crear, actualizar, identificar, seleccionar, representar y mantener cuatro actores de forma coherente.

La matriz procede de inspección estática del código del commit indicado y búsquedas de símbolos y referencias. **No es todavía una auditoría dinámica completa**: no se ejecutaron compilaciones, pruebas, trazas ni partidas con tres o cuatro jugadores.

## 2. Matriz de dependencias

| Subsistema | Archivos y símbolos observados | Supuesto actual | Trabajo requerido |
|---|---|---|---|
| Registro de jugadores | `level_scene.c`, `players_begin()`, `players_seed()`, `page.c`, `page.h`, `PAGE_SLOT_COUNT` | El inicio y la preparación de páginas recorren dos jugadores; `PAGE_SLOT_COUNT` vale 2. | Diseñar el registro de cuatro actores, las páginas y el ciclo de vida sin romper las rutas heredadas A/B. |
| Registros A/B y tareas | `wram.h`, `W_PLAYER_A_RECORD`, `W_PLAYER_B_RECORD`, `W_PLAYER_A_TASK`, `page.c` | Los registros están en posiciones fijas y el primer jugador recibe tratamiento especial para guardar su tarea. | Crear una capa de compatibilidad y verificar qué rutinas dependen de las direcciones fijas. No extrapolar nuevos offsets WRAM. |
| Entrada física | `pad.h`, `PAD_MAX`, `main_sdl.c`, `config.h`, `launcher.c` | `PAD_MAX` depende de `MOVIE_PORTS`, cuyo valor es 2; el tercer mando se detecta y se ignora. | Ampliar detección, asignación, teclado, configuración, hotkeys, ciclo de armas/objetos y herramientas del launcher. |
| Grabación y reproducción | `analysis/movie.h`, `movie.c`, `movie_apply.h`, pruebas de herramientas | `MOVIE_PORTS` vale 2 y `Movie` contiene dos pistas. | Definir compatibilidad del formato de películas y ampliar parser, serialización, reproducción y corpus de regresión. |
| Selección de objetivos y colisiones | `oam.c`, `oam.h`, `player_pick()`, `NEAREST_ID_PLAYER_A/B`, `ALIGNED_ID_PLAYER_A/B` | Las rutinas de selección comparan explícitamente A/B; otros identificadores como D tienen semántica propia y no deben asumirse como P3/P4. | Diseñar IDs de colisión para cuatro jugadores y adaptar selección, desempates, alineación y exclusión del propio actor. |
| Distancia y proximidad | `step.c`, `partner_near()`, `step_tether_blocked()`, `nearest_player_dist()` | Las funciones consultan los registros A/B y aplican reglas de pareja. | Definir si cada mecánica considera al compañero, a cualquier jugador o al más cercano; generalizar con reglas explícitas. |
| Aparición de enemigos | `spawnlist.c`, `nearest_player_dist()` | La distancia de aparición se calcula respecto de A/B y la validación exige registros A y B. | Determinar cómo se calcula la distancia mínima o prioridad con hasta cuatro jugadores, incluidos participantes fuera de juego. |
| IA de enemigos | `martian.c`, `football.c`, `fishman.c`, `snakeoid.c` | Hay bucles de dos registros, IDs de colisión A/B y ramas específicas para lado A/B. | Auditar cada comportamiento por separado: objetivo más cercano, prioridad, persecución, interacción y casos sin jugadores activos. |
| Radar | `radar_thread.c`, `radar.h`, `RADAR_DP_PLAYER` | El hilo valida índices 0 y 2; los registros se leen mediante la tabla A/B. | Rediseñar slots, indicadores y actualización del radar para cuatro jugadores; comprobar límites de espacio y visibilidad. |
| Salidas y final de nivel | `mainloop.c`, `mainloop.h`, `thread_stretches.c`, `collide.c`, `W_PLAYERS_OUT`, IDs de puerta | El bucle principal suma dos palabras de estado; las colisiones de puerta aceptan IDs A/B y la lógica del otro jugador consulta el par A/B. | Generalizar condición de final de nivel, jugadores fuera, activación de salidas y cooperación entre participantes. |
| HUD | `hud.h`, `hud.c`, `W_HUD_PANEL_ON`, `W_SCORE_SLOT_SIDE` | Los lados del HUD se definen para P1/P2 y las rutinas se ejecutan por dos fases. | Diseñar cuatro paneles legibles y resolver la atribución individual de puntuación sin reutilizar slots heredados por suposición. |
| Cámara | `camera.c` | El objetivo compartido se calcula a partir de los registros A/B. | Sustituir la pareja fija por un conjunto de jugadores activos y definir encuadre, agrupamiento, histéresis y división de vistas. |
| Vidas y límites por jugador | `collide.h`, `collide.c`, `W_PLAYER_CAPPED_COUNT`, `PLAYER_CAPPED_MAX`, `W_PLAYER_SPAWN_COUNT` | Hay contadores indexados por identificador de jugador y un límite de vidas; la semántica y el stride deben validarse antes de extenderlos. | Confirmar tamaño, índices y escrituras de cada contador en trazas completas; probar aislamiento de vidas y recompensas. |
| Salud, selección e inventarios | `wram.h`, `player.c`, `player.h`, `collide.c`, `level_scene.c` | Salud, arma y objeto seleccionado usan offsets indexados por jugador. Las dos bolsas están documentadas como dos arrays: 14 contadores de armas y 12 de objetos por jugador, cada uno con stride `$20`; el inicio de nivel inicializa explícitamente dos participantes. | Verificar todos los lectores/escritores y ampliar los arrays y su inicialización sin colisiones con otras regiones WRAM. |
| Puntuación y atribución por lado | `wram.h`, `score.c`, `page.c`, `collide.c`, `neighbour_thread.c`, `thrown.c`, `spray.c`, `shot5.c`, `frankenstein.c` | Hay dos slots de puntuación BCD. `W_SCORE_SLOT_SIDE` contiene dos lados (0 y 2), y `score_slot()` solo devuelve 0 o 2; `neighbour_thread.c` documenta que la tabla no tiene una tercera palabra. | Diseñar cuatro puntuaciones y atribución de puntos/rescates. Auditar todas las rutinas que traducen lado a slot antes de modificar el formato heredado. |
| Rescates y condición de partida | `bystander.c`, `player_frame.c`, `mainloop.c`, `player_frame.h` | El rescate reconoce IDs A/B; `W_RESCUED` se consulta en dos palabras y `anyone_playing()` comprueba dos paneles del HUD. | Generalizar rescates, jugadores activos, fuera de juego y condición de final de nivel para cuatro participantes. |
| Espacio de IDs de colisión | `football.c`, `snakeoid.h`, `oam.h`, `collide.h`, `collide.c`, `bystander.c` | A/B usan IDs `$05` y `$06`; varias rutinas los comparan literalmente. `COLLIDE_ID_PLAYER` empieza en `$5C` y marca otra familia de IDs relacionada con armas del jugador. | Definir IDs P1–P4 sin solaparse con vecinos, objetos, enemigos ni armas; actualizar filtros y pruebas de cada consumidor.
| Presentación del título | `frontend.c`, `frontend.h`, `title_sprites_begin()` | La rutina crea dos sprites específicos del título. No son cuatro espacios de jugador ni equivalen al HUD. | Mantener este sistema separado de la identidad visual y de la futura presentación de cuatro participantes. |

## 3. Hallazgos concretos ampliados

### 3.1. IA y selección de jugadores

- `martian.c`: `a_player_is_above()` mantiene una tabla fija de dos direcciones de registro y examina ambas.
- `football.c`: `players_overflow()` consulta primero B y después A; la selección de colisión también reconoce IDs de jugador A/B.
- `fishman.c`: contiene una selección equivalente de registros B/A para su lógica de proximidad.
- `snakeoid.c`: incluye ramas explícitas para los lados A y B, y comprueba IDs de colisión específicos de esos jugadores. Aunque otras funciones del mismo archivo consultan al jugador más cercano, eso no elimina las ramas de dos jugadores.

No debe aplicarse una sustitución mecánica de arrays de tamaño 2 por arrays de tamaño 4. Cada enemigo tiene reglas de selección y prioridad propias, que deben conservarse o redefinirse de forma deliberada.

### 3.2. Radar

- `radar_thread.c` rechaza índices de jugador distintos de 0 y 2.
- El registro del jugador se obtiene sumando el índice a `W_PLAYER_A_RECORD`.
- `radar.h` usa la misma disposición de registros.

El radar requiere revisar tanto la lógica como el espacio visual disponible. Aumentar el número de entradas sin diseñar su representación puede provocar solapamientos o información ilegible.

### 3.3. Puertas y fin de nivel

- `collide.c` acepta dos identificadores de jugador para la colisión con la salida.
- `thread_stretches.c` lee `W_PLAYERS_OUT` por índice y después obtiene el registro del otro jugador desde la tabla A/B.
- `mainloop.c` suma dos palabras de jugadores fuera y dos estados de panel para decidir si el nivel termina.

Esta zona afecta directamente a la posibilidad de que tres o cuatro jugadores completen un nivel, mueran o permanezcan fuera de la partida. No basta con crear sus actores.

### 3.4. Identidad de colisión y selección de actores

Las rutinas de OAM distinguen IDs A/B y otros tipos de actor, incluyendo un ID D. El ID D no se considera automáticamente un jugador adicional: su función debe investigarse en el contexto de cada rutina. La ampliación exige reservar identidades inequívocas para P1–P4 y revisar todos los filtros que actualmente solo admiten A/B.

### 3.5. Estado individual, inventario y puntuación

El mapa de `src/port/wram.h` ofrece datos más concretos que deben tratarse como estructuras de dos jugadores, no como espacio libre:

- `W_PLAYER_HEALTH = $1CB8`, `W_PLAYER_WEAPON = $1CBC` y `W_PLAYER_ITEM = $1CC0`: estado indexado por el índice de jugador que ya se encuentra duplicado.
- `W_PLAYER_INVENTORY = $1CCC`: 14 contadores BCD por jugador, con stride `$20`; el código documenta dos bases, `$1CCC` y `$1CEC`.
- `W_PLAYER_ITEMS = $1D0C`: 12 contadores BCD por jugador, también con stride `$20`; las dos bases documentadas son `$1D0C` y `$1D2C`.
- `level_scene.c` inicializa los arrays con un bucle explícito de dos participantes (`whose < 2`).
- `W_PLAYER_SCORE = $1E72` contiene dos slots de puntuación BCD de 32 bits. `W_SCORE_SLOT_SIDE = $1E84` identifica los dos lados/slots (0 y 2).
- `score.c` busca entre esos dos slots y devuelve 0 o 2. `neighbour_thread.c` rechaza cualquier lado que no coincida con los dos valores, y comenta que no existe una tercera palabra en la tabla.

Esto confirma que la puntuación individual para cuatro jugadores no se resuelve simplemente ampliando el HUD: requiere una estrategia de almacenamiento y atribución de puntos que preserve las semánticas heredadas de los dos lados.

### 3.6. Rescates y namespace de colisiones

- `bystander.c` solo atribuye las colisiones de rescate a `ALIGNED_ID_PLAYER_A` y `ALIGNED_ID_PLAYER_B`.
- `player_frame.c` consulta `W_RESCUED` y `W_RESCUED + 2`; `mainloop.c` determina si alguien sigue jugando a partir de los dos valores de `W_HUD_PANEL_ON`.
- Los IDs de jugador A/B son `$05` y `$06` en las rutinas de fútbol, OAM y Snakeoid. `COLLIDE_ID_PLAYER = $5C` es un umbral distinto usado por el sistema de colisiones para la familia de IDs de armas del jugador.

P1–P4 necesitarán identificadores inequívocos en todos los consumidores. No se debe reutilizar el ID D de OAM como P3 ni asumir que el umbral de armas admite automáticamente cuatro IDs de jugador.

## 4. Orden recomendado para cerrar los riesgos

1. Construir un inventario de todos los IDs de colisión que puedan representar a un jugador y sus usos.
2. Trazar los accesos a los registros A/B, a las páginas y a los campos indexados por jugador.
3. Verificar tamaños, strides y alias de WRAM en escenas de introducción, selección, juego, muerte, pausa, cambio de nivel y game over.
4. Definir una política común de enumeración de jugadores activos, pero permitir reglas específicas por mecánica.
5. Preparar pruebas de regresión de uno y dos jugadores antes de introducir P3/P4.
6. Solo entonces aprobar cambios al ciclo de vida de actores, cámara, HUD, radar, enemigos y fin de nivel.

## 5. Riesgos que siguen abiertos

- No se ha demostrado que los registros de inicio de todos los niveles admitan cuatro participantes.
- No se ha medido el consumo del scheduler en escenarios representativos de cuatro jugadores.
- El mapa WRAM disponible es parcial y no cubre todas las escenas ni transiciones.
- La semántica de puntuación, rescates y contadores debe comprobarse con trazas.
- No se ha probado la capacidad del renderizador para cuatro vistas simultáneas.
- La compatibilidad del formato de películas de dos puertos con cuatro entradas está sin definir.
- No se ha ejecutado una compilación ni la batería de pruebas del port en este trabajo.

## 6. Referencias

Todas las referencias apuntan al commit auditado:

- [`level_scene.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/level_scene.c)
- [`page.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/page.c)
- [`oam.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/oam.c)
- [`step.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/step.c)
- [`spawnlist.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/spawnlist.c)
- [`martian.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/martian.c)
- [`football.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/football.c)
- [`fishman.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/fishman.c)
- [`snakeoid.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/snakeoid.c)
- [`radar_thread.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/radar_thread.c)
- [`mainloop.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/mainloop.c)
- [`collide.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/collide.c)
- [`frontend.c`](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/frontend.c)

---

**Conclusión:** la ampliación a cuatro jugadores es un cambio transversal del modelo de actores y de las reglas que los consultan. La matriz identifica puntos concretos que deben revisarse; no declara que todos hayan sido adaptados ni que el motor ya admita cuatro participantes.
