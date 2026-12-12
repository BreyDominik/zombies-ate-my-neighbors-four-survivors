# Zombies Ate My Neighbors: Four Survivors — estrategia de pruebas del Player Manager

**Versión:** 0.1  
**Estado:** Estrategia parcialmente materializada. El Player Manager core v0.1 cuenta con 21 casos unitarios aprobados por CI y siete mutaciones deliberadas detectadas por una suite automatizada en el PR #7.  
**Relacionado con:** [Diseño Player Manager v0.1](player-manager-design.md), [Plan de implementación v0.1](player-manager-implementation-plan.md), [Línea base Fase 0](player-manager-phase0-baseline.md).

## 1. Propósito

Definir cómo demostrar, mediante pruebas repetibles, que el Player Manager puede representar cuatro jugadores lógicos sin depender de las estructuras heredadas de dos jugadores del port.

La primera suite debe validar el módulo aislado. No debe requerir ROM, SDL, ventanas, mandos físicos, WRAM ni hilos del motor.

La implementación aislada del Player Manager core v0.1 está propuesta en el PR #7. Sus 21 casos unitarios pasaron en GitHub Actions (ejecución 48989014950). Esto no valida integración con el motor ni gameplay de cuatro jugadores. La suite de mutación también pasó en GitHub Actions (ejecución 48997011303): los siete fallos deliberados fueron detectados. Esto valida únicamente las propiedades cubiertas por esas mutaciones.

## 2. Principios

1. **Aislamiento:** la primera suite prueba el módulo de gestión, no el juego completo.
2. **Determinismo:** cada prueba parte de un estado conocido y produce el mismo resultado.
3. **Identidad estable:** P1–P4 son IDs lógicos; no se derivan del orden de enumeración de mandos.
4. **Sin estado global oculto:** cada test crea, inicializa y destruye su propio PlayerManager.
5. **Aserciones observables:** las pruebas consultan el estado mediante la API pública, no leyendo campos privados.
6. **Fallos explícitos:** entradas inválidas, IDs duplicados y transiciones no permitidas deben tener resultados definidos.
7. **Sin acoplamiento prematuro:** no escribir WRAM ni llamar rutinas originales A/B en esta etapa.
8. **Regresión demostrable:** para cada invariante crítica se incluye una mutación deliberada que la prueba debe detectar.

## 3. Contrato mínimo que debe probarse

El diseño conceptual propone las operaciones siguientes. La firma C exacta, propiedad de memoria y política de errores se deben fijar al implementar el módulo:

- Inicializar y destruir un PlayerManager.
- Registrar y dar de baja un PlayerId.
- Consultar un jugador por ID.
- Enumerar jugadores registrados y activos.
- Cambiar el estado del ciclo de vida.
- Asociar y desasociar una fuente de entrada lógica.
- Consultar la posición conocida, si el proveedor de posición está disponible.
- Conceder o retirar puntuación.
- Modificar vidas y aplicar daño.

La API de la primera entrega debe mantenerse pequeña. Las operaciones de posición, puntuación, vidas y daño pueden quedar como contratos o pruebas de interfaz hasta que se defina qué módulo posee esos datos; no deben forzarse dentro del Player Manager si eso mezcla responsabilidades.

### 3.1. Estados

Estados conceptuales propuestos:

- `Unregistered`: el ID no tiene registro.
- `Ready`: registrado y preparado, pero no participa activamente.
- `Active`: participa en la sesión y puede recibir acciones.
- `Out`: temporalmente fuera de juego según reglas aún por definir.
- `Disconnected`: perdió su fuente de entrada o conexión lógica.

La implementación debe definir una tabla explícita de transiciones válidas. No asumir que `Out` y `Disconnected` son equivalentes: el primero describe una condición de gameplay; el segundo, una condición de entrada/sesión.

## 4. Matriz de pruebas unitarias

| ID | Caso | Acción | Resultado esperado |
|---|---|---|---|
| PM-001 | Inicialización | Crear e inicializar el manager | Estado vacío, sin jugadores activos |
| PM-002 | Registro P1 | Registrar ID 0 | Un registro válido |
| PM-003 | Capacidad completa | Registrar P1, P2, P3 y P4 | Cuatro IDs distintos registrados |
| PM-004 | Capacidad excedida | Intentar registrar un quinto ID | Rechazo sin corromper los cuatro registros |
| PM-005 | ID inválido | Registrar ID fuera de 0–3 | Rechazo |
| PM-006 | Duplicado | Registrar dos veces el mismo ID | Rechazo o resultado idempotente, según contrato; nunca duplicación |
| PM-007 | Consulta | Consultar cada ID registrado | Se obtiene el registro correcto |
| PM-008 | Consulta ausente | Consultar ID no registrado | Resultado ausente definido; sin acceso inválido |
| PM-009 | Baja individual | Dar de baja P3 | P1, P2 y P4 permanecen intactos |
| PM-010 | Re-registro | Dar de baja y volver a registrar P3 | Registro nuevo limpio; no hereda estado obsoleto |
| PM-011 | Enumeración | Registrar IDs en orden P4, P2, P1 | Enumeración e identidad siguen contrato; no reasignación implícita |
| PM-012 | Estados | Recorrer transiciones válidas | Estado final correcto |
| PM-013 | Transición inválida | Intentar salto no permitido | Rechazo sin cambiar estado |
| PM-014 | Entrada asociada | Vincular una fuente a cada jugador | Asociaciones independientes |
| PM-015 | Entrada duplicada | Vincular la misma fuente a dos jugadores | Política explícita: rechazo o clonación permitida solo si se define; nunca accidental |
| PM-016 | Desconexión | Desconectar P2 | P1, P3 y P4 no cambian |
| PM-017 | Limpieza | Destruir manager y recrearlo | No sobreviven registros ni referencias |
| PM-018 | Repetición | Ejecutar secuencia de registro/baja varias veces | Sin fuga lógica, duplicación ni estado residual |

Los casos PM-015 y PM-016 requieren definir si el sistema permitirá que un mismo dispositivo controle más de un jugador y qué significa exactamente desconectar un mando. La prueba debe reflejar una decisión de diseño explícita, no inventarla.

## 5. Invariantes

Estas propiedades deben mantenerse después de cada operación pública válida:

### 5.1. Identidad y capacidad

- El conjunto de IDs permitidos es exactamente P1–P4.
- Cada ID aparece como máximo una vez.
- El número de registros nunca supera cuatro.
- Registrar o retirar un jugador no cambia los IDs de los demás.
- El orden de enumeración no se utiliza como identidad.

### 5.2. Ciclo de vida

- Solo un jugador registrado puede abandonar `Unregistered`.
- Un jugador no registrado no puede figurar como `Active`.
- Una transición rechazada no modifica el estado.
- Una baja libera los recursos asociados sin invalidar registros ajenos.
- La desconexión de una fuente no debe borrar automáticamente vidas, puntuación o inventario.

### 5.3. Aislamiento de datos

Cuando los módulos de estado individual estén implementados:

- Una operación sobre Pn no altera los datos de Pm, para n distinto de m.
- La puntuación se acumula en el jugador correcto.
- La pérdida o concesión de vidas se aplica al jugador correcto y una sola vez.
- El daño y el inventario se atribuyen al jugador correcto.
- Reutilizar un slot después de una baja no recupera valores del ocupante anterior.

### 5.4. Robustez

- IDs inválidos y punteros nulos se manejan según contrato.
- La inicialización parcial puede limpiarse de forma segura.
- La destrucción repetida se prohíbe o se define como segura.
- No se conserva una referencia a un registro después de su baja si la API no garantiza su estabilidad.

## 6. Pruebas de mutación

Una prueba que pasa no demuestra que detecte el error que pretende evitar. Se deben introducir temporalmente mutaciones locales, comprobar que la suite falla y no conservar esas mutaciones en la rama de producción.

| Mutación | Fallo simulado | Pruebas que deben detectarlo |
|---|---|---|
| MUT-01 | Capacidad máxima reducida a dos | PM-003 |
| MUT-02 | ID P4 rechazado por error de límite | PM-003, PM-005 |
| MUT-03 | Registro duplicado permitido | PM-006, invariantes |
| MUT-04 | Baja de un jugador limpia todo el array | PM-009 |
| MUT-05 | Registro nuevo conserva datos previos | PM-010, PM-018 |
| MUT-06 | Enumeración reasigna IDs por orden | PM-011 |
| MUT-07 | Transición inválida modifica el estado | PM-013 |
| MUT-08 | Una entrada se asigna a dos jugadores sin autorización | PM-015 |
| MUT-09 | Desconectar P2 cambia el estado de P1 | PM-016 |
| MUT-10 | Operación de puntuación modifica siempre P1 | Invariantes de estado individual |
| MUT-11 | Perder una vida afecta a todos los jugadores | Invariantes de vidas |
| MUT-12 | Baja de P3 borra el inventario de P4 | Invariantes de inventario |

Las mutaciones 10–12 pertenecen a fases posteriores, cuando esos subsistemas existan.

### 6.1. Estado de ejecución de las mutaciones

El primer núcleo independiente dispone de siete mutaciones ejecutables para defectos que ya pertenecen a su alcance:

- MUT-01: reducir la capacidad a dos.
- MUT-02: rechazar P4 por un límite incorrecto.
- MUT-03: aceptar registros duplicados.
- MUT-04: borrar todos los registros al dar de baja a uno.
- MUT-06: invertir el orden de enumeración.
- MUT-07: aceptar una activación inválida.
- MUT-13: contar jugadores READY como activos.

El ejecutor compila cada variante en un directorio temporal. Un error de compilación no cuenta como mutación detectada: solo se considera eliminada si la compilación tiene éxito y la suite unitaria falla por una aserción. Las mutaciones de entrada, puntuación, vidas e inventario siguen pendientes hasta que existan esos subsistemas.

### 6.2. Estado individual de puntuación y vidas

El PR #11 incorpora un Player State Store independiente, indexado por P1–P4, para mantener puntuación y vidas individuales. La implementación no fija valores iniciales ni un límite de vidas: el llamador proporciona esos valores, ya que las reglas de sesión y las políticas heredadas todavía requieren validación.

La suite contiene 15 casos unitarios. En GitHub Actions, la ejecución 48997381810 compiló con warnings como errores y pasó ambas suites CTest (Player Manager y Player State), además de los siete tests de mutación del Player Manager.

Quedan fuera de esta entrega salud, inventario, atribución de puntos por eventos, recompensas, game over y compatibilidad con WRAM o con el sistema original de continues. El módulo no está integrado con el motor del juego.

## 7. Pruebas basadas en secuencias y escenarios

Tras completar las pruebas unitarias, añadir escenarios deterministas inspirados en el patrón de `scenarios` y `fakeworld` de Co-op Anything.

### Escenario A — sesión completa

1. Inicializar el manager.
2. Registrar P1–P4.
3. Activar los cuatro.
4. Consultar estado y enumeración.
5. Dar de baja P2.
6. Confirmar que P1, P3 y P4 siguen activos.
7. Volver a registrar P2.
8. Confirmar que no hereda estado anterior.

### Escenario B — altas y bajas intercaladas

1. Registrar P4 y P2.
2. Registrar P1 y P3.
3. Dar de baja P2 y P4.
4. Volver a registrar P4.
5. Confirmar que los IDs de P1 y P3 no cambiaron.

### Escenario C — transiciones de ciclo de vida

Ejecutar todas las transiciones válidas definidas por la tabla de estados y probar cada transición inválida. Guardar la secuencia exacta para reproducción.

### Escenario D — aislamiento del estado

Cuando existan los subsistemas correspondientes, aplicar puntuación, daño, cambios de vidas e inventario a un único jugador y comparar snapshots de los cuatro. Solo el jugador objetivo debe cambiar.

### Escenario E — cámara híbrida

No pertenece a la suite inicial de Player Manager. Se añadirá cuando haya actores y proveedor de posiciones reales. Debe cubrir:
- Cuatro jugadores agrupados: cámara compartida.
- Separación por encima del umbral de división: cámara dividida.
- Reunión por debajo del umbral de retorno: cámara compartida.
- Oscilación cerca del umbral: sin alternancia rápida gracias a histéresis.
- Jugador Out/Disconnected: política de cámara definida y reproducible.

### 7.1. Familias de pruebas de integración posteriores

Estas pruebas no pertenecen al primer ejecutable aislado del Player Manager. Se incorporarán después de validar la línea base y de adaptar cada subsistema del port. Se derivan de la matriz ampliada de dependencias y evitan que la suite unitaria se confunda con una validación completa de cuatro jugadores.

| ID | Subsistema | Escenario de integración | Criterio principal |
|---|---|---|---|
| INT-001 | Entrada y películas | Asignar cuatro mandos y grabar/reproducir cuatro pistas | Cada acción llega al jugador lógico correcto; el formato y las rutas de dos jugadores conservan compatibilidad. |
| INT-002 | Creación de actores | Iniciar sesiones de uno, dos, tres y cuatro jugadores | Cada participante obtiene una identidad y un actor distintos, sin duplicación ni pérdida. |
| INT-003 | Scheduler y páginas | Crear y destruir cuatro actores bajo carga representativa | No se exceden límites de slots, carga ponderada ni páginas; se registra el consumo real. |
| INT-004 | IDs de colisión | Probar P1–P4 contra enemigos, objetos, armas y vecinos | Ningún ID se confunde con otro tipo de actor; cada pareja de colisión se procesa una sola vez. |
| INT-005 | Rescates | Cada jugador rescata vecinos en distintas combinaciones | El rescate se atribuye al jugador correcto y no altera el estado de otros participantes. |
| INT-006 | IA de enemigos | Probar selección de objetivo con uno a cuatro jugadores | Se respeta la regla definida para cada enemigo, incluidos empates y jugadores fuera de juego. |
| INT-007 | Radar | Activar y actualizar radar para cada jugador | El radar sigue la identidad y posición correctas, sin cruces de índices ni solapamiento ilegible. |
| INT-008 | Puertas y fin de nivel | Mezclar jugadores activos, fuera de juego y en salida | El nivel termina y las salidas se habilitan según una política explícita para cuatro participantes. |
| INT-009 | Estado individual | Aplicar daño, curación, cambios de arma y objeto a un jugador | Salud y selecciones solo cambian en el jugador objetivo. |
| INT-010 | Inventarios | Recoger, consumir y cambiar armas/objetos con cuatro jugadores | Las 14 ranuras de armas y 12 de objetos quedan aisladas por jugador y dentro de límites. |
| INT-011 | Puntuación | Otorgar puntos por acciones de cada participante | Se mantiene una puntuación independiente por jugador y cada recompensa tiene atribución determinista. |
| INT-012 | Cámara híbrida | Agrupar, separar y reunir a los cuatro jugadores | Se cumplen los umbrales y la histéresis; no hay alternancia rápida ni pérdida de jugadores. |
| INT-013 | HUD | Mostrar cuatro estados individuales en diferentes modos de cámara | Salud, vidas, puntuación e inventario son correctos y legibles en las resoluciones admitidas. |
| INT-014 | Regresión | Ejecutar las rutas originales de uno y dos jugadores | No se alteran el comportamiento, la entrada ni las reglas de las partidas existentes. |

Los escenarios INT-001 a INT-014 requieren primero definir políticas que el port original no resuelve para cuatro jugadores: asignación de controles, prioridad de objetivos, condición de final de nivel, atribución de rescates y puntuación, desconexión y disposición del HUD. No se deben marcar como PASS hasta que exista una implementación ejecutable y una evidencia reproducible.

## 8. Arquitectura de la suite

### 8.1. Primera etapa: ejecutable aislado

Crear un objetivo de pruebas independiente que enlace solo el módulo Player Manager y su pequeño harness. Debe poder compilar y ejecutarse sin SDL, ROM ni recursos del juego.

El port auditado utiliza ejecutables de prueba individuales en CMake; no se encontró una configuración CTest completa en la línea base revisada. Por ello:

- Seguir la convención real del repositorio al añadir un nuevo ejecutable.
- No afirmar que `ctest` ejecuta las pruebas hasta añadir y verificar explícitamente `enable_testing()` y `add_test()`.
- Si se adopta CTest, hacerlo como cambio explícito y probar que el descubrimiento y los códigos de salida son correctos.
- Mantener el ejecutable invocable directamente desde la terminal.

### 8.2. Requisitos de salida

La suite debe:
- Escribir nombre o ID de cada prueba.
- Devolver código 0 solo si todas las aserciones pasan.
- Devolver código distinto de cero si una prueba falla.
- Mostrar el primer fallo con valor esperado y obtenido.
- Ejecutar la misma secuencia con resultados deterministas.
- No depender del orden accidental de tests.

### 8.3. Automatización futura

Cuando el repositorio tenga CI configurada, compilar y ejecutar la suite aislada en cada Pull Request. La ejecución de pruebas que requieran ROM, películas, SDL o mandos físicos debe etiquetarse por requisito; ausencia de recurso significa `BLOCKED`, no `FAIL`.

## 9. Relación con Co-op Anything

Patrones recomendados:

- `fakeworld`: separar un modelo pequeño del mundo del motor y usar reloj virtual si luego se necesita simular temporización.
- `scenarios`: expresar estado inicial, acciones y aserciones de forma reproducible.
- `bots`: ejecutar secuencias a través de una interfaz de prueba del juego cuando exista.
- `mutants`: demostrar que las pruebas detectan regresiones introducidas deliberadamente.

No copiar herramientas de sincronización de red (`fuzz`, `flight`, `chaos`, `ownership`) a la primera suite local. Sus invariantes de varias máquinas, transporte y propiedad distribuida no representan el problema inmediato del Player Manager.

## 10. Secuencia de implementación recomendada

1. Confirmar las convenciones de nombres, memoria y errores del código C existente.
2. Crear el módulo Player Manager aislado y su API mínima.
3. Crear el ejecutable de pruebas independiente.
4. Implementar PM-001 a PM-018, dejando explícitos los casos cuya política requiere decisión.
5. Ejecutar pruebas y registrar salida real.
6. Introducir MUT-01 a MUT-09 y demostrar que fallan las pruebas correspondientes.
7. Revisar límites, sanitizadores y gestión de memoria disponibles en la toolchain.
8. Solo después de aprobar esta suite, integrar el contrato de entrada.
9. Mantener estado individual, WRAM, HUD, cámara y creación de actores fuera de esta primera entrega.

## 11. Criterios de aceptación de la primera suite

- [ ] El módulo aislado representa P1–P4.
- [ ] Las pruebas no requieren ROM ni SDL.
- [ ] Todas las pruebas unitarias tienen resultado determinista.
- [ ] Las políticas ambiguas (entrada compartida, desconexión y transiciones) están resueltas antes de marcar casos relacionados como aprobados.
- [ ] Los tests comprueban que la baja de un jugador no altera a los demás.
- [ ] Las mutaciones críticas se detectan.
- [ ] Se registran comandos, toolchain, commit probado y resultados reales.
- [ ] No se modifican WRAM ni rutinas originales A/B en esta etapa.

## 12. Estado actual

- [x] Matriz de pruebas diseñada.
- [x] Invariantes iniciales definidos.
- [x] Mutaciones propuestas.
- [x] Escenarios deterministas propuestos.
- [x] Prototipo aislado de registro P1–P4 implementado en el PR #7.
- [x] CI compila el módulo con C11 y ejecuta 21 casos unitarios del prototipo: PASS.
- [ ] Correspondencia completa entre PM-001–PM-018 y casos ejecutables: pendiente.
- [ ] Mutaciones ejecutadas: pendiente.
- [ ] Pruebas de integración INT-001–INT-014: pendientes.
- [ ] Integración con el port: pendiente y sujeta a revisión técnica y legal.

**Conclusión:** esta estrategia convierte el Player Manager en una primera entrega verificable, aislada del motor y de sus límites heredados. La validación dinámica debe ocurrir en Codespaces antes de avanzar a cambios en el port.
