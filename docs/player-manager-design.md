# Zombies Ate My Neighbors: Four Survivors — diseño del Player Manager

**Versión:** 0.1  
**Estado:** Diseño inicial; pendiente de validación durante la implementación.  
**Rama de destino:** `docs/player-manager-design`

## 1. Propósito

Definir el diseño inicial del gestor central de jugadores (*Player Manager*) para **Zombies Ate My Neighbors: Four Survivors**.

El proyecto amplía el port nativo para PC de *Zombies Ate My Neighbors* con el objetivo principal de incorporar cooperativo local para cuatro jugadores. El Player Manager debe proporcionar una representación nativa y coherente de hasta cuatro participantes, sin asumir que el motor original o sus estructuras heredadas admiten directamente esa cantidad.

Este documento describe una arquitectura propuesta. No constituye una afirmación de que las interfaces o estructuras aquí descritas ya existan en el código.

## 2. Requisitos confirmados

Los siguientes requisitos funcionales han sido confirmados para el proyecto:

- **Hasta cuatro jugadores en cooperativo local.**
- **Puntuación individual:** cada participante mantiene su propia puntuación.
- **Vidas individuales:** las vidas pertenecen a cada jugador y se gestionan por separado.
- **Cámara híbrida:** cámara compartida cuando los jugadores están suficientemente agrupados y cámaras divididas cuando se separan. Cuando vuelven a reunirse, el sistema debe regresar a la cámara compartida.
- La transición entre modos de cámara debe evitar cambios repetitivos ante pequeñas variaciones de distancia. Se recomienda utilizar histéresis, con umbrales distintos para entrar y salir del modo dividido.

La distribución de cuatro cuadrantes es una hipótesis inicial para la cámara dividida, no una decisión técnica definitiva. Debe validarse frente a las capacidades del renderizador y la arquitectura del port.

## 3. Principios de diseño

1. **Identidad estable:** cada jugador conserva un identificador lógico durante la sesión, independientemente del dispositivo de entrada asociado.
2. **Estado individual:** salud, vidas, puntuación e inventario deben poder consultarse y modificarse por jugador.
3. **Separación de responsabilidades:** la gestión de jugadores no debe absorber las responsabilidades de entrada, cámara, HUD o lógica de cooperación.
4. **Compatibilidad explícita:** el código original que presupone los jugadores A y B debe acceder a través de una capa de compatibilidad, no mediante supuestos dispersos en el nuevo código.
5. **Cambios incrementales:** primero se establecerá el registro nativo de jugadores y su ciclo de vida; después se adaptarán las mecánicas dependientes de múltiples jugadores.
6. **Protección del estado heredado:** no se deben asignar nuevas estructuras o significados a direcciones WRAM sin completar el análisis de su uso y sus alias.

## 4. Identidad y modelo conceptual

Se proponen cuatro identificadores lógicos estables:

| Identificador | Índice lógico |
|---|---:|
| P1 | 0 |
| P2 | 1 |
| P3 | 2 |
| P4 | 3 |

El identificador lógico no debe confundirse con el índice de un dispositivo físico. Un jugador puede cambiar de dispositivo o quedar temporalmente desconectado sin que su identidad lógica tenga que cambiar.

### 4.1. Estado conceptual de un jugador

Cada registro de jugador debería contemplar, como mínimo:

- Identificador lógico.
- Estado del ciclo de vida.
- Dispositivo o fuente de entrada asociada.
- Referencia al actor o entidad del juego, cuando exista.
- Posición y disponibilidad de datos espaciales.
- Salud.
- Vidas restantes.
- Puntuación.
- Estado del inventario y selecciones actuales.
- Información necesaria para la compatibilidad con rutinas heredadas.

La representación definitiva en C, los tipos concretos y la propiedad de cada campo deberán definirse al inspeccionar las estructuras y convenciones existentes en el port.

## 5. Ciclo de vida

Se propone el siguiente conjunto de estados:

- **Unregistered:** no existe un jugador registrado en ese índice.
- **Ready:** el jugador está registrado y puede participar, pero todavía no está activo en el nivel.
- **Active:** el jugador está presente y participa en la sesión de juego.
- **Out:** el jugador está temporalmente fuera de juego según las reglas que se definan para la partida.
- **Disconnected:** la fuente de entrada asociada dejó de estar disponible; el registro lógico puede conservarse para permitir una política de reconexión.

Las transiciones exactas entre estados —en particular, las condiciones para pasar de Out a Active o de Disconnected a Ready— deben concretarse junto con las reglas de reaparición, pausa y abandono de partida.

El gestor debe impedir registros duplicados y accesos a jugadores que no estén en un estado válido para la operación solicitada.

## 6. Responsabilidades y límites

### 6.1. Player Manager

Responsable de:

- Mantener el registro de hasta cuatro jugadores.
- Asignar y conservar identificadores lógicos.
- Gestionar el ciclo de vida.
- Proporcionar consultas seguras sobre jugadores registrados y activos.
- Exponer operaciones de alto nivel para modificar el estado individual.
- Coordinarse con los demás subsistemas sin asumir sus responsabilidades.

No debe gestionar directamente el sondeo de dispositivos, el renderizado de cámaras ni la composición visual del HUD.

### 6.2. Input Manager

Responsable de:

- Detectar y administrar hasta cuatro fuentes de entrada locales, según las capacidades reales de la plataforma.
- Asociar dispositivos con identidades lógicas.
- Traducir la entrada física a acciones de juego.
- Gestionar conexión y desconexión de dispositivos.

La ampliación de la entrada requiere revisar no solo el sondeo de mandos, sino también teclado, configuración, grabación y reproducción de entradas y herramientas de prueba.

### 6.3. Compatibility Layer

Responsable de mediar entre el modelo nativo de cuatro jugadores y las rutinas del port que actualmente expresan explícitamente los jugadores A y B.

Debe concentrar las conversiones y adaptaciones necesarias, documentando qué operaciones siguen teniendo semántica de dos jugadores y cuáles pueden generalizarse. No se debe simular compatibilidad de cuatro jugadores escribiendo indiscriminadamente en estructuras heredadas.

### 6.4. Cooperative Logic

Responsable de adaptar las reglas que dependen de la presencia, distancia o identidad de otros jugadores: restricciones de separación, proximidad, interacciones y lógica de aparición de enemigos.

Las rutinas originales que consultan A/B deben revisarse individualmente. No todas las mecánicas necesariamente deben aplicar la misma regla cuando existan tres o cuatro participantes.

### 6.5. Camera Manager

Responsable de decidir y administrar el modo de cámara:

- Cámara compartida cuando la distribución de jugadores lo permita.
- Cámara dividida cuando la separación supere el umbral definido.
- Retorno a cámara compartida cuando los jugadores vuelvan a agruparse.
- Histéresis para evitar alternancia frecuente entre modos.

La política debe definir qué jugadores determinan la separación, cómo se trata a participantes fuera de juego y cómo se distribuyen las vistas. Cuatro cuadrantes es una alternativa inicial pendiente de validación.

### 6.6. HUD Manager

Responsable de presentar la información individual de los participantes. Debe contemplar cuatro estados de jugador y evitar depender de las dos posiciones laterales que utiliza actualmente el HUD original.

La presentación visual definitiva debe respetar las limitaciones de resolución, legibilidad y espacio disponible.

## 7. Interfaces conceptuales

Las siguientes operaciones describen responsabilidades deseadas. Son nombres conceptuales, no declaraciones de funciones ya implementadas.

| Operación | Responsabilidad |
|---|---|
| `register_player` | Registrar un participante y asignarle identidad lógica. |
| `unregister_player` | Retirar un registro de jugador de forma controlada. |
| `get_player` | Obtener un registro mediante su identificador lógico. |
| `get_active_players` | Consultar los participantes activos. |
| `set_player_state` | Cambiar el estado del ciclo de vida con validación. |
| `bind_input` | Asociar una fuente de entrada a un jugador. |
| `get_player_position` | Obtener la posición válida del jugador o indicar que no está disponible. |
| `award_score` | Modificar la puntuación del jugador correspondiente. |
| `change_lives` | Modificar las vidas de un jugador respetando las reglas del juego. |
| `apply_damage` | Aplicar daño al jugador correspondiente. |

Las operaciones deben validar el identificador y el estado del jugador. Las funciones que modifican estado deben definir explícitamente cómo manejan valores fuera de rango, jugadores no registrados y transiciones inválidas.

## 8. Estado individual y compatibilidad con el port

El diseño lógico debe representar individualmente, como mínimo, salud, vidas, puntuación e inventario. Sin embargo, la auditoría del port indica que varias de estas funciones están acopladas a estructuras o direcciones heredadas que presuponen dos jugadores.

Por tanto:

- El modelo nativo de cuatro jugadores debe ser la referencia para los nuevos sistemas.
- La WRAM original debe tratarse como una interfaz heredada mientras se determina qué rutinas la leen y escriben.
- La Compatibility Layer debe adaptar los casos en los que el código original siga requiriendo referencias A/B.
- No se deben ampliar arrays heredados ni reutilizar direcciones WRAM basándose únicamente en la apariencia de sus offsets.
- La puntuación debe investigarse por separado: las direcciones y estructuras documentadas organizan los slots por lado, y no se ha demostrado que equivalgan directamente a cuatro puntuaciones independientes.

## 9. Integración: áreas que requieren adaptación

La auditoría del port original identificó áreas con supuestos explícitos de dos jugadores. Entre ellas:

- Registro de participantes y creación de actores al iniciar un nivel.
- Límites y estructuras de páginas de jugador.
- Entrada y representación de mandos.
- Cámara compartida existente para A/B.
- HUD de dos paneles.
- Rutinas de proximidad, separación y movimiento cooperativo.
- Lógica de aparición de enemigos que consulta jugadores.
- Identificación de jugadores en OAM y radar.
- Estado de vidas, puntuación e inventario.
- Grabación, reproducción y herramientas de prueba de entrada.

La ampliación debe abordarse por subsistema y con pruebas específicas. La presencia de cuatro dispositivos de entrada no implica que el motor pueda crear, actualizar, renderizar o mantener el estado de cuatro jugadores.

## 10. Riesgos y cuestiones pendientes

Los siguientes puntos requieren investigación antes de implementar cambios que dependan de ellos:

1. **Mapa WRAM incompleto:** el mapa disponible se generó a partir de una traza limitada y no cubre todas las escenas, transiciones y rutas de juego.
2. **Dirección `$1E84`:** aparece asociada a `W_PLAYERS_CHARACTERS` en `menus.h`, mientras que la documentación WRAM la relaciona con slots de puntuación. Puede existir reutilización temporal, alias o discrepancia documental; debe verificarse.
3. **Registros de inicio:** falta determinar cuántas posiciones de inicio válidas existen realmente para jugadores en la ROM y cómo se organizan.
4. **Scheduler:** se identificaron 24 slots totales y límites de asignación por clase, pero falta medir el consumo real durante una sesión de cuatro jugadores.
5. **Referencias A/B:** deben localizarse y clasificarse todas las rutinas que asumen exactamente dos participantes.
6. **Puntuación y rescates:** es necesario determinar cómo se atribuyen los puntos y rescates a cada jugador en las rutas de uno y dos jugadores.
7. **Renderizado:** falta validar si el sistema de renderizado permite múltiples vistas y qué cambios exige para una disposición de cuatro cuadrantes.
8. **Inventarios:** algunas rutinas presentan peculiaridades de indexación; no deben generalizarse sin analizar sus límites y casos especiales.
9. **Compatibilidad de partidas:** deben definirse las reglas para sesiones de uno, dos, tres y cuatro jugadores, además del comportamiento ante desconexiones.

## 11. Secuencia de implementación propuesta

1. **Registro nativo:** implementar el modelo de cuatro jugadores y su ciclo de vida sin alterar todavía las estructuras heredadas.
2. **Entrada:** ampliar la asociación entre dispositivos y jugadores y revisar las rutas auxiliares de entrada.
3. **Creación y actualización de actores:** incorporar los participantes adicionales al ciclo de vida del nivel y verificar el scheduler.
4. **Estado individual:** adaptar salud, vidas, puntuación e inventario con pruebas de aislamiento entre jugadores.
5. **Lógica cooperativa:** revisar proximidad, restricciones, interacciones y aparición de enemigos.
6. **Cámara e interfaz:** desarrollar la cámara híbrida y el HUD para cuatro participantes.
7. **Compatibilidad y regresión:** validar partidas de uno y dos jugadores y comprobar que las modificaciones no alteren las rutas existentes.

El orden puede ajustarse según los resultados de la investigación técnica, pero no conviene implementar cámara y HUD antes de confirmar que el motor puede mantener correctamente cuatro actores.

## 12. Criterios de aceptación del Player Manager

El diseño se considerará implementado cuando:

- Puedan registrarse hasta cuatro identidades lógicas distintas.
- Cada identidad conserve su registro durante el ciclo de vida previsto.
- Las consultas rechacen índices inválidos y jugadores no registrados.
- Los cambios de estado respeten las transiciones permitidas.
- La asociación entre jugador y fuente de entrada sea explícita.
- Salud, vidas, puntuación e inventario puedan consultarse y modificarse de forma individual, sin contaminación entre registros.
- Los demás subsistemas puedan consultar los jugadores activos sin depender de supuestos implícitos de A/B.
- La implementación no requiera asignaciones no verificadas de WRAM.
- Existan pruebas para sesiones con uno, dos, tres y cuatro participantes, así como para desconexiones y estados fuera de juego.

## 13. Referencias técnicas

La auditoría inicial del port se realizó sobre el commit:

`d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`

- [Repositorio del port original](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port)
- [Mapa WRAM](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/docs/wram-map.md)
- [Gestión de páginas de jugador](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/page.c)
- [Inicio de nivel y creación de jugadores](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/level_scene.c)
- [Cámara](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/camera.c)
- [HUD](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/hud.h)
- [Entrada](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/pad.h)
- [Scheduler](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/src/port/thread.h)

---

**Nota de estado:** este documento es una propuesta técnica inicial. Los detalles que figuran como pendientes deben resolverse mediante inspección del código, trazas y pruebas antes de convertirse en decisiones de implementación.
