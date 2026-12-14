# Plan de integración con el port de PC

**Proyecto:** Zombies Ate My Neighbors: Four Survivors  
**Estado:** planificación técnica posterior a la autorización reportada del mantenedor.  
**Base upstream auditada:** `moshferatu/zombies-ate-my-neighbors-pc-port`, rama `main`, commit `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`.  
**Fecha de referencia:** 13 de diciembre de 2026.

## 1. Autorización y límites

El responsable del proyecto informó que moshferatu respondió:

> You can modity, publish and distribute the modified source code and builds.

La autorización se interpreta como permiso para modificar, publicar y distribuir el código fuente modificado y las compilaciones del port. El texto original se conserva tal como fue comunicado, incluida la errata. Todavía debe adjuntarse al registro una captura, enlace o exportación del mensaje original para reforzar su trazabilidad.

Esta autorización no sustituye licencias de componentes de terceros ni concede derechos sobre la ROM, recursos audiovisuales, marcas u otros elementos del videojuego original. Four Survivors no distribuirá la ROM original ni recursos protegidos del juego.

## 2. Estado técnico confirmado

La revisión del código upstream confirma que el port no parte de cero en cooperativo, pero su arquitectura de juego sigue expresando dos jugadores en múltiples subsistemas:

- `src/pad.h`: la capa de entrada conserva dos puertos/movie tracks; el comentario del archivo explica que los mandos se traducen a esos dos puertos. No basta con detectar cuatro dispositivos SDL.
- `src/port/level_scene.c`: `players_seed` y `players_begin` iteran dos jugadores; la creación de actores usa registros y páginas de jugador existentes.
- `src/port/page.c`: asignación de lado, registros de jugador, tareas, inventario y datos de actor dependen de valores y tablas de dos jugadores.
- `src/port/camera.c`: la cámara y el renderizado están integrados con supuestos de la escena existente; la cámara híbrida exige separar decisión de modo, seguimiento y composición de vistas.
- `src/port/hud.h`: el HUD describe explícitamente dos paneles y una distribución de dos jugadores.
- `CMakeLists.txt`: el proyecto está configurado como C11 y permite construir objetivos headless; las pruebas actuales no equivalen a validar cuatro jugadores.

El commit upstream auditado coincide con la referencia de la auditoría técnica previa. Antes de iniciar cada lote de integración se debe volver a comprobar el HEAD de upstream y registrar el commit exacto utilizado.

## 3. Principio de arquitectura

No se debe asumir que cuatro mandos equivalen a cuatro personajes. La extensión debe coordinar cuatro identidades lógicas nativas y adaptar los puntos del motor que hoy codifican P1/P2.

La capa nativa de cuatro jugadores deberá convertirse en la fuente de verdad para:
- identidad estable P1–P4;
- asociación de dispositivos y reasignación;
- estado y ciclo de vida;
- datos individuales que no quepan de forma segura en los slots heredados;
- selección de jugadores activos para cámara, HUD y gameplay.

La WRAM original seguirá siendo una interfaz heredada para las rutinas existentes. No se deben inventar direcciones ni escribir datos de P3/P4 en áreas no auditadas. Las adaptaciones deben ser explícitas y comprobables.

## 4. Secuencia de integración propuesta

### Fase A — Incorporación controlada y baseline

1. Crear un fork de trabajo bajo la cuenta del proyecto o una copia de desarrollo claramente identificada.
2. Fijar upstream como remoto de referencia y registrar el commit base.
3. Reproducir la compilación y los tests existentes en Codespaces.
4. Ejecutar primero los objetivos ROM-free; registrar por separado las pruebas que requieren ROM, movies, SDL o hardware.
5. No mezclar cambios de cuatro jugadores con actualizaciones upstream no revisadas.

**Criterio de salida:** build reproducible y baseline documentado para el commit exacto.

### Fase B — Player Manager integrado

1. Adaptar el módulo autónomo del PR #7 a la estructura de compilación del port, sin duplicar definiciones ni introducir una segunda fuente de identidad.
2. Conectar altas y bajas al flujo real de sesión.
3. Mantener inicialmente los dos jugadores originales funcionales mediante adaptadores P1/P2.
4. Añadir pruebas que demuestren cuatro identidades simultáneas y que las rutas P1/P2 no regresan.

**Criterio de salida:** el motor puede representar cuatro identidades nativas, aunque todavía no todos puedan jugar simultáneamente.

### Fase C — Entrada para cuatro jugadores

1. Ampliar la enumeración y el sondeo SDL a cuatro dispositivos.
2. Separar índice de dispositivo físico de identidad lógica.
3. Definir y probar desconexión, reconexión y reasignación.
4. Auditar `MOVIE_PORTS`, `MovieTrack`, grabación/reproducción, teclado, launcher y herramientas de test. No ampliar el formato de películas sin una decisión de compatibilidad explícita.
5. Mantener entradas deterministas para tests headless.

**Criterio de salida:** cuatro fuentes de entrada producen snapshots independientes y reproducibles.

### Fase D — Creación y ejecución de cuatro actores

1. El parser y el formato de encabezado documentan dos pares de coordenadas por nivel; extraer los datos de los 56 niveles para diseñar apariciones nativas seguras de P3/P4.
2. Extender páginas/tareas de jugador y comprobar el presupuesto del scheduler.
3. Auditar IDs de colisión, selección OAM, radar, rescates, IA enemiga, proximidad, salidas y lógica de compañero.
4. Mantener rutas originales de dos jugadores como regresión obligatoria.
5. Evitar sobrescribir slots WRAM de P1/P2 para simular P3/P4.

**Criterio de salida:** cuatro actores controlables coexisten en una misma sesión y sobreviven a escenarios de juego definidos.

### Fase E — Estado individual y HUD

1. Integrar puntuación y vidas individuales usando el Player State Store como base, después de mapear las reglas originales de score, vidas extra, continues y game over.
2. Auditar salud, armas, objetos e inventarios antes de decidir qué estado se almacena en WRAM y cuál en estructuras nativas.
3. Diseñar HUD de cuatro jugadores sin corromper el tilemap heredado ni las tareas VBlank.
4. Validar aislamiento de estado con escenarios reproducibles.

**Criterio de salida:** cada jugador conserva puntuación, vidas, salud e inventario según las reglas de diseño confirmadas, con UI coherente.

### Fase F — Cámara híbrida y presentación

1. Implementar cámara compartida cuando el grupo esté dentro del umbral.
2. Cambiar a vistas separadas cuando la dispersión supere el umbral sostenido.
3. Volver a cámara compartida al reunirse.
4. Usar histéresis y ventanas temporales para evitar oscilaciones.
5. Determinar mediante pruebas si cuatro cuadrantes son viables; sigue siendo una hipótesis, no un requisito confirmado.
6. Verificar rendimiento, límites de viewport, HUD, transiciones y resolución.

**Criterio de salida:** las transiciones de cámara son estables y no ocultan jugadores ni información esencial.

### Fase G — Validación y distribución

- Ejecutar pruebas unitarias, integración, regresión, mutación y escenarios de gameplay.
- Validar Windows y Linux; no afirmar compatibilidad móvil u online en esta etapa.
- Revisar avisos y licencias de terceros que entren en la compilación.
- Comprobar que los paquetes no contienen ROM ni recursos protegidos.
- Publicar código y builds únicamente con atribuciones, avisos y descargos claros.

## 5. Riesgos técnicos que bloquean una implementación apresurada

- Las rutinas de gameplay consultan A/B explícitamente; añadir P3/P4 al input no las actualiza.
- La memoria WRAM contiene slots y estructuras heredadas limitadas; los offsets de P3/P4 no están establecidos.
- El scheduler tiene límites globales y ponderados; se debe medir el coste real de cada hilo de jugador.
- OAM, colisiones, radar, IA, rescates, score y HUD tienen supuestos de dos jugadores.
- El sistema de movies y los tests asociados tienen dos tracks; no deben romperse silenciosamente.
- Las pruebas ROM-free no demuestran que un nivel completo funcione con cuatro personajes.

## 6. PRs y trabajo existente

- PR #1: Codespaces, baseline y viabilidad técnica.
- PR #3: diseño, plan y estrategia de pruebas del Player Manager.
- PR #7: Player Manager autónomo (21 pruebas unitarias).
- PR #8: auditoría de licencias actualizada con la autorización reportada.
- PR #10: diseño del Input Manager.
- PR #11: Player State Store (15 pruebas unitarias).
- PR #12: diseño de cámara híbrida.

Estos PR permanecen sujetos a revisión. Este plan no los fusiona ni declara integrada ninguna función al juego.

## 7. Próxima tarea técnica

La primera tarea de código tras preparar el entorno de trabajo debe ser crear una rama de integración basada en un fork/copia controlada del commit upstream vigente, reproducir la baseline y adaptar el Player Manager como biblioteca interna del port. No se debe iniciar modificando `players_begin`, WRAM o la cámara hasta que la baseline esté reproducida y los puntos de extensión estén cubiertos por pruebas.


## 8. Actualización de auditoría técnica (14 de diciembre de 2026)

La auditoría estática ampliada de la copia independiente del port ha confirmado las siguientes restricciones concretas:

- **Inicio de nivel:** `LEVEL_RECORD_BYTES = 0x36`; el parser define P1 en `+0x2a/+0x2c` y P2 en `+0x2e/+0x30`. Los campos siguientes son música (`+0x32`) y banco de muestras (`+0x34`). El formato reconocido no define posiciones P3/P4. El volcado de coordenadas de los 56 niveles sigue pendiente de la ROM local.
- **Entrada:** `MOVIE_PORTS = 2` dimensiona las películas y la entrada heredada. No debe cambiarse a cuatro. P3/P4 requieren una ruta nativa independiente; las películas de dos pistas deben conservar compatibilidad.
- **IA y aparición:** `martian.c`, `oam.c` y `spawnlist.c` contienen consultas explícitas a A/B y clasificación por IDs concretos. Añadir actores no hace que enemigos ni listas de aparición los consideren automáticamente.
- **Tether y compañeros:** `step_tether_blocked()` y `partner_near()` consultan referencias A/B directamente. Su semántica no equivale a una política genérica de agrupamiento para cuatro jugadores.
- **Puntuación y HUD:** `score.c` asigna dos slots BCD y `hud.c` dibuja dos lados. P3/P4 necesitan estado nativo y una presentación propia; no se deben extender direcciones WRAM contiguas por intuición.
- **Rescates:** se confirmaron contadores heredados de rescate para P1/P2 y una bonificación secundaria de vecino por umbral de puntuación en `$82:D492`. El escritor del rescate ordinario continúa sin localizarse en el código C nativo inspeccionado.
- **Capacidad:** cuatro páginas de jugador consumirían nominalmente 112 de 138 unidades de carga ponderada antes de actores y otros procesos. Es un cálculo, no una medición de runtime.

La evidencia detallada está registrada en la auditoría del port:
https://github.com/BreyDominik/zombies-ate-my-neighbors-pc-port/pull/1

La nueva auditoría de IA, colisiones, puntuación y HUD se encuentra en `docs/four-player-ai-collision-hud-audit.md` dentro de ese PR.

## 9. Orden de trabajo actualizado

1. Reproducir el baseline headless en Codespaces y registrar resultados reales.
2. Adaptar Player Manager y Player State Store como módulos nativos, sin fusionar aún los PR de los repositorios de diseño.
3. Implementar Input Manager neutral y pruebas sintéticas, manteniendo el camino heredado de dos puertos.
4. Crear el contrato de compatibilidad entre PlayerId P1–P4 y los campos A/B heredados.
5. Diseñar y probar el registro de actores y las apariciones P3/P4 antes de modificar el ciclo de inicio de nivel.
6. Adaptar, por familias y con pruebas, IA, spawnlist, colisiones, puntuación, rescates, radar, HUD y cámara.
7. Ejecutar regresión de uno/dos jugadores y pruebas integrales de cuatro jugadores en runtime.

## 10. Límites de validación

Esta actualización procede de inspección estática de código y documentación. No afirma que el juego compile, que el baseline esté ejecutado, que cuatro actores funcionen, ni que la ROM haya sido inspeccionada. La autorización del mantenedor fue comunicada por el usuario; el mensaje original todavía no se ha incorporado como evidencia verificable al repositorio.
