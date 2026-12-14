# Zombies Ate My Neighbors: Four Survivors — diseño del Camera Manager

**Versión:** 0.1  
**Estado:** Diseño técnico preliminar; pendiente de validación con el renderizador y pruebas en PC.  
**Requisito confirmado:** cámara compartida cuando los jugadores están agrupados y cámara dividida cuando se separan; retorno a cámara compartida al reunirse.  
**Decisiones no confirmadas:** distribución de vistas, política de agrupamiento, umbrales numéricos y tratamiento de jugadores fuera de juego.

## 1. Objetivo

Definir una arquitectura de cámara híbrida para hasta cuatro jugadores locales. El sistema debe seleccionar entre:

- **Shared:** una vista que encuadra al conjunto de jugadores activos.
- **Split:** dos o más vistas independientes cuando una sola vista ya no puede mantener a los jugadores dentro de un encuadre útil.

La transición de Split a Shared debe ocurrir cuando los participantes vuelvan a estar suficientemente agrupados. El sistema debe evitar alternancias frecuentes cuando la distancia fluctúe cerca del límite.

Este documento describe un diseño independiente. No afirma que el renderizador actual admita varias cámaras simultáneas ni que el port pueda crear cuatro actores.

## 2. Requisitos confirmados

1. Hasta cuatro jugadores locales.
2. Cámara compartida mientras los jugadores estén agrupados.
3. Cámara dividida cuando se separen.
4. Retorno a cámara compartida cuando vuelvan a reunirse.
5. La transición debe ser estable y no oscilar por pequeñas variaciones de posición.

Se recomienda utilizar **histéresis**: el umbral para entrar en Split debe ser distinto del umbral para regresar a Shared.

## 3. Arquitectura propuesta

### 3.1. Responsabilidades

| Componente | Responsabilidad |
|---|---|
| Player Position Provider | Proporcionar posiciones válidas e identidad de cada jugador activo. |
| Camera State Evaluator | Calcular si el grupo cabe en una vista compartida con escala y encuadre aceptables. |
| Camera Mode Controller | Gestionar Shared/Split y aplicar histéresis. |
| View Layout Manager | Determinar la cantidad y distribución de vistas en modo Split. |
| Camera Target Solver | Calcular objetivo, encuadre y escala de cada vista. |
| Camera Transition Controller | Suavizar cambios de posición, escala y composición. |
| Renderer Adapter | Traducir las vistas lógicas a viewports reales del renderizador. |

El Camera Manager no debe gestionar entrada, vidas, puntuación, inventario ni ciclo de vida de los jugadores.

### 3.2. Fuente de posiciones

Cada muestra debe incluir:

- PlayerId estable P1–P4.
- Estado de disponibilidad de la posición.
- Coordenadas de mundo.
- Estado de participación que permita decidir si el jugador debe influir en el encuadre.

La cámara debe consumir una instantánea coherente por frame. No debe consultar posiciones parcialmente actualizadas de distintos jugadores.

La política sobre jugadores Out o Disconnected sigue pendiente. No se debe inferir que un jugador desconectado debe desaparecer del encuadre ni que uno fuera de juego deba ser ignorado.

## 4. Modo Shared

En Shared, una sola cámara debe encuadrar el conjunto de jugadores incluidos por la política de cámara.

Propuesta de cálculo:

1. Obtener el rectángulo delimitador mínimo que contiene las posiciones de los jugadores considerados.
2. Calcular su centro.
3. Estimar la escala necesaria para que el rectángulo entre en el área visible, respetando márgenes de seguridad.
4. Aplicar límites de zoom y encuadre definidos por el renderizador.
5. Suavizar el movimiento del centro y los cambios de escala para evitar vibración.

El criterio de agrupamiento no debe depender únicamente de la distancia entre P1 y P2. Debe considerar la extensión total del conjunto de jugadores incluidos.

La posibilidad de alejar la cámara tiene un límite práctico: si el zoom reduce demasiado el tamaño de los personajes o compromete la legibilidad, debe considerarse que el grupo ya no cabe en Shared.

Los límites de zoom, márgenes y tamaño mínimo de personaje requieren medición en el renderizador real.

## 5. Modo Split

Split utiliza varias vistas para reducir la separación visible entre participantes.

La arquitectura debe separar la decisión de entrar en Split de la decisión sobre cómo distribuir las vistas.

### 5.1. Distribuciones candidatas

| Distribución | Uso posible | Estado |
|---|---|---|
| Dos paneles | Dos grupos de jugadores alejados entre sí. | Alternativa por evaluar. |
| Cuatro cuadrantes | Cuatro vistas individuales o cuatro grupos. | Hipótesis inicial; no confirmada. |
| División dinámica | Reorganizar paneles según agrupamiento. | Mayor complejidad; reservar para evaluación. |

No debe asumirse que cuatro cuadrantes son la solución definitiva. El renderizador puede imponer restricciones de resolución, render targets, profundidad, HUD o rendimiento.

### 5.2. Asignación de jugadores a vistas

La lógica de agrupamiento debe ser independiente del dibujo de los paneles.

Criterios que deberán evaluarse:

- Evitar separar jugadores que se encuentran próximos.
- Evitar incluir en un mismo panel a jugadores que no caben en un encuadre legible.
- Minimizar cambios de grupo que no aporten una mejora perceptible.
- Mantener una identidad de cámara estable durante el combate y las transiciones de nivel.
- Definir qué sucede con uno, dos, tres o cuatro jugadores activos.

La cantidad de vistas no tiene por qué coincidir automáticamente con la cantidad de mandos conectados.

## 6. Histéresis y estabilidad

Se propone una máquina de estados con dos modos principales:

- **SHARED**
- **SPLIT**

El evaluador calcula una métrica de encuadre compartido. Puede expresarse como el factor de zoom requerido para incluir a todos los jugadores considerados, o como una combinación normalizada de extensión horizontal y vertical.

Definir dos umbrales:

- split_enter_threshold: si la métrica supera este valor de forma sostenida, entrar en Split.
- shared_return_threshold: si la métrica cae por debajo de este valor de forma sostenida, volver a Shared.

Debe cumplirse:

shared_return_threshold < split_enter_threshold

Además, se recomiendan ventanas de confirmación temporal distintas:

- Mantener la condición de separación durante varios frames antes de entrar en Split.
- Mantener la condición de reunión durante varios frames antes de regresar a Shared.

Los valores concretos no deben fijarse hasta medir velocidad de movimiento, escala de cámara, resolución y comportamiento del juego.

La histéresis evita que una pequeña oscilación alrededor de un único umbral provoque alternancia constante entre modos.

## 7. Transiciones visuales

Cambiar entre Shared y Split no debe producir saltos bruscos.

La transición deberá contemplar:

- Animación de apertura/cierre de divisores o paneles, si el renderizador lo permite.
- Reubicación progresiva de objetivos de cámara.
- Conservación de la posición de los personajes en pantalla cuando sea posible.
- Protección frente a cámaras que atraviesen límites del nivel o muestren áreas no válidas.
- Sincronización del HUD con la cantidad y ubicación de vistas.

Si el renderizador no permite una transición continua, se deberá priorizar una transición discreta pero estable, evitando cambios repetidos.

## 8. HUD y área visible

El HUD actual del port está diseñado para dos jugadores. La cámara híbrida para cuatro participantes requiere un diseño visual independiente.

La distribución del HUD deberá tener en cuenta:

- Identificación inequívoca de P1–P4.
- Puntuación y vidas individuales.
- Escala y legibilidad en cada viewport.
- Espacio reservado para el juego y márgenes de seguridad.
- Diferencias entre Shared y Split.

El HUD no debe asumir que el número de paneles equivale al número de jugadores activos. Un panel puede contener un grupo, según la política que finalmente se elija.

El diseño del HUD se documentará por separado y deberá validarse con el renderizador.

## 9. Escenarios de prueba

La primera fase de pruebas debe utilizar posiciones sintéticas, sin ROM ni renderizador.

| ID | Escenario | Resultado esperado |
|---|---|---|
| CAM-001 | Un jugador activo | Shared; no se crean vistas vacías. |
| CAM-002 | Cuatro jugadores agrupados | Shared. |
| CAM-003 | Extensión del grupo supera el umbral de entrada de forma sostenida | Cambio a Split. |
| CAM-004 | Jugadores vuelven a agruparse por debajo del umbral de retorno | Cambio a Shared. |
| CAM-005 | Oscilación alrededor del umbral | Sin alternancia rápida gracias a histéresis y confirmación temporal. |
| CAM-006 | Tres jugadores agrupados y uno separado | Se aplica la política de agrupamiento definida; sin pérdida de identidad. |
| CAM-007 | Dos grupos separados | Se evalúa la distribución en dos vistas. |
| CAM-008 | Cuatro jugadores muy separados | Se evalúa la hipótesis de cuatro cuadrantes. |
| CAM-009 | Un jugador sin posición válida | El evaluador informa el caso; no lee memoria inválida ni inventa coordenadas. |
| CAM-010 | Jugador Out o Disconnected | Se aplica una política explícita y reproducible. |
| CAM-011 | Cambio de nivel o reinicio de posiciones | La cámara se reinicializa sin conservar objetivos obsoletos. |
| CAM-012 | Límite del mapa | Cada vista respeta los límites válidos del escenario. |

Las pruebas sintéticas validan la lógica de decisión, no el renderizado real ni el rendimiento.

## 10. Parámetros que requieren medición

No deben establecerse valores arbitrarios para:

- Escala mínima y máxima de cámara compartida.
- Margen de seguridad alrededor de los jugadores.
- Umbral de entrada en Split.
- Umbral de retorno a Shared.
- Número de frames de confirmación.
- Velocidad de interpolación de posición y zoom.
- Resolución mínima útil por viewport.
- Coste de renderizar dos o cuatro vistas.

Estos valores deben medirse con el juego ejecutándose en la PC y documentarse junto con la resolución, escala y hardware utilizados.

## 11. Dependencias y bloqueos

- **Player Manager:** proporciona identidades estables P1–P4; su implementación independiente está en PR #7.
- **Player State:** conserva puntuación y vidas individuales; implementación independiente en PR #11, todavía sin integrar con gameplay.
- **Input Manager:** su diseño preliminar está en PR #10; aún no existe un módulo de entrada implementado.
- **Renderizador:** falta comprobar soporte para múltiples viewports y render targets.
- **Actores:** el port auditado presupone dos jugadores en varias rutinas; la cámara no puede demostrar por sí sola la existencia de cuatro actores.
- **Autorización upstream:** el usuario informó que el mantenedor autorizó modificar, publicar y distribuir el código fuente modificado y las compilaciones. La autorización no cubre automáticamente ROM, assets, música, gráficos, marcas ni otros derechos del videojuego original; no distribuir esos materiales. La integración técnica sigue pendiente.
- **Validación física:** la legibilidad, transiciones y rendimiento requieren pruebas en una PC.

## 12. Criterios de aceptación del diseño

- La cámara compartida considera el conjunto de jugadores incluidos, no solo una pareja fija.
- La entrada en Split y el retorno a Shared usan umbrales diferentes.
- Las transiciones requieren una condición sostenida para evitar oscilación.
- La decisión de modo está separada de la distribución de paneles.
- Las políticas pendientes se identifican sin presentarlas como decisiones confirmadas.
- El sistema puede probarse con posiciones sintéticas.
- No se afirma compatibilidad con el renderizador ni con el port original hasta comprobarla.

---

**Estado:** diseño preliminar documentado. No se ha implementado el Camera Manager, no se han probado viewports reales y no se ha modificado el port original.
