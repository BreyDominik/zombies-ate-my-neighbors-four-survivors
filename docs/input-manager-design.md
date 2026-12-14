# Zombies Ate My Neighbors: Four Survivors — diseño del Input Manager

**Versión:** 0.1  
**Estado:** Diseño técnico preliminar; pendiente de decisiones de producto y validación con la PC.  
**Alcance:** arquitectura independiente para entrada local de hasta cuatro jugadores.  
**Dependencias:** Player Manager lógico P1–P4; no requiere ni modifica el port original.

## 1. Objetivo

Definir una capa de entrada que permita recibir acciones de hasta cuatro participantes locales y dirigirlas a identidades lógicas estables P1–P4.

El sistema debe separar tres conceptos que no son intercambiables:

1. **Dispositivo físico:** mando, teclado u otra fuente que el sistema operativo detecta.
2. **Asignación:** vínculo configurable entre una fuente de entrada y un jugador lógico.
3. **Jugador lógico:** P1, P2, P3 o P4, cuya identidad no depende del orden de detección de los dispositivos.

Conectar cuatro mandos no demuestra por sí solo que el juego procese cuatro jugadores. La entrada es un subsistema necesario, pero no sustituye la creación de actores, el estado individual ni la adaptación de las rutinas de gameplay.

## 2. Requisitos confirmados y límites

### 2.1. Requisitos derivados del objetivo del proyecto

- Admitir hasta cuatro jugadores locales.
- Mantener identidades lógicas P1–P4 estables.
- No asignar identidades según el orden de enumeración de dispositivos.
- Mantener separada la entrada física del Player Manager.
- Permitir que las pruebas utilicen fuentes sintéticas, sin mandos físicos.
- No introducir dependencias de SDL en el núcleo lógico de entrada.
- Mantener la posibilidad de adaptar posteriormente el frontend SDL del port, a partir de la autorización reportada por el mantenedor; la integración técnica y los límites de propiedad intelectual del videojuego original siguen sujetos a revisión.

### 2.2. Decisiones todavía no confirmadas

Las siguientes políticas no deben codificarse por suposición:

- Si una misma fuente física puede controlar a más de un jugador.
- Qué ocurre con el jugador cuando se desconecta su mando.
- Si la reconexión recupera automáticamente la asignación anterior.
- Si el teclado puede representar uno o varios jugadores.
- Cómo se asignan inicialmente los mandos: manualmente, por orden de conexión o mediante confirmación en pantalla.
- Si se permitirá cambiar asignaciones durante una partida.
- Qué política se aplicará si se conectan más de cuatro fuentes.
- Qué formato y estrategia de compatibilidad tendrán las películas de entrada de dos jugadores existentes.

## 3. Arquitectura propuesta

### 3.1. Capas

| Capa | Responsabilidad | Dependencia |
|---|---|---|
| Backend de dispositivos | Detectar, enumerar, leer y notificar conexión/desconexión de dispositivos físicos. | SDL u otro backend de plataforma, fuera del núcleo. |
| Input Mapper | Asociar fuentes físicas a jugadores lógicos y validar conflictos. | IDs P1–P4 del Player Manager. |
| Input Translator | Convertir botones, ejes y teclas en acciones lógicas normalizadas. | Perfil de controles independiente del juego. |
| Input Frame | Publicar una instantánea coherente de las acciones de P1–P4 para un frame de simulación. | Núcleo independiente del backend. |
| Recorder/Replay Adapter | Serializar y reproducir instantáneas de entrada para pruebas y, más adelante, películas. | Versión explícita de formato. |

El núcleo no debe incluir tipos SDL ni almacenar punteros a objetos SDL. El backend traduce los eventos físicos a una representación neutral y el núcleo procesa esa representación.

### 3.2. Identidad y asignación

- El jugador lógico es la clave primaria de la asignación.
- El identificador de dispositivo del sistema operativo es una referencia temporal, no una identidad persistente.
- El GUID/modelo del dispositivo puede ayudar a reconocer hardware, pero no debe sustituir el ID lógico del jugador.
- El orden en que el backend enumera dispositivos no debe cambiar qué jugador controla cada uno.
- Las asignaciones deben poder consultarse y validarse antes de publicar una instantánea de entrada.

La estructura conceptual de una asignación es:

| Campo | Significado |
|---|---|
| PlayerId | Identidad lógica P1–P4. |
| SourceId | Identificador temporal de la fuente conectada. |
| SourceType | Mando, teclado u otra fuente admitida. |
| ConnectionState | Conectada, desconectada o no disponible. |
| ProfileId | Perfil de traducción de controles aplicado. |

Estos campos describen el modelo; no constituyen todavía una API C implementada.

## 4. Modelo de acciones

El núcleo debe recibir acciones normalizadas y no códigos de botones específicos de un fabricante.

Como mínimo, el contrato debe poder representar:

- Movimiento direccional.
- Dirección de puntería, si el dispositivo y el esquema de controles la proporcionan.
- Acción principal.
- Acción secundaria.
- Cambio de arma/objeto.
- Pausa u otras acciones de sesión, si se determina que pertenecen al jugador.

La lista definitiva debe cotejarse con el mapa real de controles del port antes de implementar el adaptador. No se deben inventar equivalencias para acciones que el juego no exponga.

Los ejes analógicos deben conservar un rango normalizado y documentado. La zona muerta, inversión, sensibilidad y umbrales deben pertenecer al perfil de entrada, no a la lógica del Player Manager.

## 5. Instantánea por frame

El Input Manager debe publicar una instantánea por frame de simulación. La instantánea representa el conjunto completo de acciones observadas para los jugadores lógicos disponibles en ese frame.

Principios:

1. Todas las acciones de un frame deben pertenecer a una misma muestra temporal.
2. Una fuente no asignada no debe producir acciones para ningún jugador.
3. Una fuente desconectada no debe dejar botones atascados en estado pulsado.
4. La ausencia de una fuente debe representarse explícitamente; no debe confundirse con una pulsación neutra voluntaria.
5. Las pruebas deben poder inyectar instantáneas deterministas sin SDL ni hardware.
6. La simulación no debe consultar directamente el backend físico en múltiples puntos del motor.

La política exacta para una fuente desconectada —neutralizar entrada, pausar, permitir sustitución o mantener un jugador inactivo— queda pendiente de decisión.

## 6. Conexión, desconexión y reasignación

El backend debe notificar cambios de disponibilidad. El Input Manager debe traducirlos a eventos de fuente y actualizar el estado de conexión de la asignación.

La desconexión física no debe borrar por sí sola la identidad lógica ni los datos de juego del jugador. La gestión de vidas, puntuación, inventario y reaparición pertenece a los sistemas de estado y gameplay.

Flujo conceptual:

1. El backend detecta que una fuente dejó de estar disponible.
2. El Input Manager marca la fuente como desconectada.
3. La instantánea siguiente no conserva botones pulsados de esa fuente.
4. Se aplica la política de desconexión definida por el proyecto.
5. Si vuelve a conectarse, se resuelve la asignación según la política de reconexión.
6. El Player Manager conserva o cambia el ciclo de vida lógico solo mediante una transición explícita.

No se debe asumir que desconectar un mando equivale a dar de baja al jugador.

## 7. Grabación y reproducción

El port auditado contiene estructuras de película con dos pistas (MOVIE_PORTS = 2). La ampliación futura a cuatro jugadores puede afectar la estructura serializada, el parser, el escritor, la reproducción, las herramientas y las pruebas.

Antes de modificar ese formato será necesario:

- Inventariar todos los lectores y escritores.
- Determinar si existen archivos de película publicados o utilizados por usuarios.
- Definir un identificador de versión y una estrategia de compatibilidad.
- Mantener pruebas de reproducción para películas antiguas de uno y dos jugadores.
- Añadir fixtures sintéticos de tres y cuatro jugadores.
- No reinterpretar silenciosamente archivos antiguos con una estructura nueva.

El núcleo independiente puede probarse con instantáneas en memoria. El contenedor Input Frame v0.1 ya implementa la publicación y consulta de muestras P1–P4, sin interpretar acciones ni mapear dispositivos. No necesita implementar ahora el formato de película del port.

## 8. Contrato conceptual de API

Operaciones que deberá cubrir una futura API:

| Operación | Resultado esperado |
|---|---|
| Inicializar el Input Manager | Estado vacío y consistente. |
| Registrar una fuente | Fuente disponible con identificador válido. |
| Retirar una fuente | Fuente marcada como no disponible sin corromper otras asignaciones. |
| Asignar fuente a jugador | Asociación validada entre SourceId y PlayerId. |
| Desasignar fuente | Retirar el vínculo sin cambiar identidad lógica. |
| Consultar asignación | Obtener la fuente y estado asociados a un jugador. |
| Actualizar estado físico | Procesar conexión, desconexión y valores de entrada. |
| Construir Input Frame | Producir una instantánea coherente de P1–P4. |
| Inyectar entrada sintética | Permitir pruebas deterministas sin hardware. |

La firma, tipos, códigos de error y política de propiedad de memoria se definirán al implementar el módulo. No se presenta aquí una API ya existente.

## 9. Estrategia de pruebas

La primera suite debe ser independiente del port, SDL, ROM y dispositivos físicos.

### 9.1. Pruebas unitarias propuestas

- Inicialización sin fuentes ni asignaciones.
- Registro de cuatro fuentes distintas.
- Rechazo de una quinta fuente si el límite de cuatro se confirma para fuentes, no solo para jugadores.
- Asignación independiente de P1–P4.
- Identidad estable al cambiar el orden de enumeración de fuentes.
- Fuente no asignada que no genera entrada para ningún jugador.
- Aislamiento: la entrada de P3 no modifica la instantánea de P1, P2 ni P4.
- Desconexión que no deja botones atascados.
- Reconexión sin reasignación accidental.
- Manejo de identificadores inválidos y punteros nulos.
- Detección de conflictos de asignación según la política elegida.
- Reproducción determinista de una secuencia sintética de frames.
- Instantáneas idénticas para una misma secuencia de eventos.
- Cambios de perfil que no alteran la identidad lógica.

### 9.2. Escenarios deterministas

**Escenario A — cuatro fuentes independientes:** asignar una fuente distinta a cada jugador y verificar que cada acción llega únicamente al jugador correspondiente.

**Escenario B — reordenamiento de dispositivos:** cambiar el orden de enumeración del backend y comprobar que las asignaciones lógicas permanecen estables.

**Escenario C — desconexión:** desconectar la fuente de P2 mientras P1, P3 y P4 siguen enviando acciones; verificar aislamiento y ausencia de botones atascados.

**Escenario D — reconexión:** reconectar una fuente y comprobar la política de recuperación seleccionada.

**Escenario E — entrada reproducible:** alimentar una secuencia sintética y comprobar que produce las mismas instantáneas en ejecuciones repetidas.

**Escenario F — compatibilidad de películas:** una vez diseñado el adaptador, reproducir fixtures de formatos antiguos y nuevos sin pérdida silenciosa de datos.

## 10. Secuencia de implementación propuesta

1. Definir las políticas pendientes de asignación y desconexión.
2. Implementar tipos neutrales para SourceId, PlayerId, acciones e instantáneas.
3. Implementar el núcleo Input Mapper sin dependencia de SDL.
4. Añadir pruebas unitarias y escenarios sintéticos.
5. Diseñar el adaptador del backend SDL por separado.
6. Auditar las rutas de teclado, mandos, configuración, hotkeys, movies y herramientas.
7. Diseñar una migración versionada de películas si se decide ampliar su formato.
8. Integrar con el port solo después de completar las puertas técnicas y de autorización.

## 11. Dependencias y bloqueos

- **Player Manager:** PR #7 contiene una implementación independiente del registro lógico P1–P4; todavía no está fusionada ni integrada con el motor.
- **Input Frame:** PR #14 implementa un contenedor neutral de muestras por frame y siete pruebas unitarias; no es todavía un Input Manager completo.
- **Políticas de producto:** asignación compartida, teclado, desconexión y reconexión siguen pendientes.
- **Port upstream:** no modificar ni incorporar su código mientras no se aclare la autorización necesaria.
- **Validación física:** el comportamiento de mandos, SDL, hotplug, latencia y experiencia de usuario requiere pruebas en una PC.
- **Gameplay:** un Input Manager funcional no demuestra que el motor pueda crear o mantener cuatro actores.

## 12. Criterios de aceptación de esta fase de diseño

- Se distingue claramente dispositivo, asignación y jugador lógico.
- El orden de enumeración no determina la identidad del jugador.
- La entrada del núcleo es neutral respecto del backend.
- La instantánea de entrada es determinista y se puede probar sin hardware.
- La desconexión no borra implícitamente estado de gameplay.
- Las políticas no confirmadas quedan identificadas como decisiones pendientes.
- El formato de películas antiguas no se modifica por suposición.
- No se requiere copiar ni modificar código del port para validar el núcleo independiente.

---

**Estado:** especificación preliminar con una primera capa de datos implementada en el PR #14. No se ha implementado el asignador/traductor de dispositivos, no se ha probado con SDL ni con mandos físicos y no se ha modificado el port original.
