# Auditoría de Co-op Anything aplicada a Zombies Ate My Neighbors: Four Survivors

**Fecha de consulta:** 2026-12-12  
**Repositorio evaluado:** https://github.com/cranebeaker/coop-anything  
**Rama consultada:** `main`  
**Alcance:** evaluación documental y selección de técnicas. No se modificó el port original ni se incorporaron dependencias al código del proyecto.

## 1. Dictamen

Co-op Anything es útil como **playbook de ingeniería y banco de herramientas de pruebas**, pero no es una biblioteca que convierta automáticamente el port en cooperativo local para cuatro jugadores.

Zombies Ate My Neighbors: Four Survivors parte de una situación distinta a la de muchos proyectos del playbook: el port nativo ya implementa dos jugadores locales dentro de una misma instancia. El objetivo inmediato es ampliar esa arquitectura interna a cuatro participantes, preservar las mecánicas existentes y validar los cambios. No necesitamos introducir una capa de red para conseguir el cooperativo local.

Por tanto, se recomienda adoptar selectivamente sus patrones y herramientas, no instalar ni integrar todo el repositorio.

## 2. Contexto técnico de Zombies Ate My Neighbors: Four Survivors

La auditoría previa del port identificó, entre otros puntos:

- Entrada y creación de jugadores dimensionadas explícitamente para dos participantes.
- Referencias heredadas A/B en lógica de movimiento, proximidad, aparición de enemigos y cámara.
- Estructuras de HUD organizadas para dos lados.
- Estado de puntuación, inventario, salud y vidas con organización heredada de dos jugadores.
- Scheduler con límites de hilos y carga que deben medirse antes de añadir actores.
- Mapa WRAM parcial; no es seguro ampliar sus estructuras por suposición.

La arquitectura objetivo ya documentada separa Player Manager, Input Manager, estado individual, lógica cooperativa, cámara híbrida, HUD y una capa de compatibilidad con las rutinas A/B.

Estas condiciones hacen que el trabajo inicial sea principalmente **ampliación de jugadores dentro de un proceso**, no sincronización de varios clientes por red.

## 3. Evaluación de las herramientas

| Recurso de Co-op Anything | Aplicación en Zombies Ate My Neighbors: Four Survivors | Decisión |
|---|---|---|
| `fakeworld` | Usar su patrón de mundo simulado y reloj virtual para probar reglas independientes del motor: altas/bajas, vidas, puntuación, inventarios, proximidad, selección de objetivos y transiciones de estado. El ejemplo upstream es un modelo para adaptar, no una biblioteca plug-and-play. | **Prioridad alta, adaptación posterior** |
| `scenarios` | Definir estados iniciales reproducibles: cuatro jugadores activos, un jugador fuera, reaparición, separación/reunión para cámara híbrida, muerte y rescate. | **Prioridad alta, adaptar** |
| `bots` | Inspirar pruebas por secuencias de acciones y comprobaciones después de cada paso. El adaptador debe invocar las interfaces de prueba del port; no simular pulsaciones sin verificar el estado resultante. | **Prioridad alta, adaptar** |
| `mutants` | Introducir fallos deliberados en pruebas del nuevo Player Manager (por ejemplo, duplicar una concesión de vida o ignorar P4) para demostrar que las pruebas detectan regresiones. | **Prioridad alta cuando exista código** |
| `buildlock` | Útil si varios agentes o procesos comparten el mismo árbol de compilación. En la primera etapa con un único Codespace y una sola compilación, no es imprescindible. | **Condicional** |
| `bridge` y `inspect` | Un puente de pruebas dentro del juego podría exponer estado, eventos, carga de escenarios y capturas. Requiere diseñar una interfaz segura y de solo pruebas para el port. | **Fase de integración/QA** |
| `flight` | Su grabación y comparación de divergencias está orientada a 2–4 máquinas sincronizadas. No es necesaria para el cooperativo local sin red. Puede servir como referencia futura si aparece una capa online. | **Reservar para online** |
| `fuzz` | El fuzzer upstream prueba núcleos de sincronización entre copias y redes con pérdida. No corresponde conectarlo ahora a un Player Manager local. Sí podemos adoptar sus ideas de semillas reproducibles, invariantes y reducción de casos para pruebas de lógica local. | **Adoptar patrón; no integrar ahora** |
| `chaos` | Emula latencia, pérdida, reordenamiento y cortes UDP entre clientes. No aporta valor a cuatro mandos locales sin transporte de red. | **Reservar para online** |
| `ownership` | La biblioteca administra autoridad distribuida de actores con épocas y transferencias. En una sola instancia local no hay autoridad entre máquinas que transferir. La regla de selección de objetivo de enemigos sí es relevante, pero no requiere esta biblioteca. | **No integrar ahora** |
| `animcheck` | Compara animaciones entre máquinas. No es central para cuatro jugadores locales; podría ser útil si posteriormente se replican personajes en red. | **Reservar para online** |
| `gameslot` y `gamepool` | Administran varias copias aisladas del juego. No son necesarios para el modelo de cuatro personajes dentro de una sola instancia; podrían ayudar en QA automatizada de varias ejecuciones independientes. | **Secundario** |
| `hotreload` | Permite recargar el núcleo de un mod en caliente. No encaja de forma inmediata con la arquitectura del port nativo C existente y añade complejidad al ciclo de vida. | **No adoptar por ahora** |

### Selección inicial

La selección que aporta valor real al proyecto es:

1. Patrón de mundo simulado de `fakeworld`.
2. Escenarios reproducibles de `scenarios`.
3. Secuencias de acciones y verificaciones de `bots`.
4. Pruebas de mutación de `mutants`.
5. Más adelante, un puente de inspección y control de pruebas inspirado en `bridge`/`inspect`.

No se recomienda copiar todo el directorio `tools/` al repositorio del juego. Primero debemos definir interfaces de prueba propias y justificar cada dependencia.

## 4. Metodologías que sí debemos adoptar

### 4.1 Separar modelo y motor

Construir pruebas de lógica aisladas para el Player Manager. El modelo debe poder verificar cuatro identidades lógicas P1–P4 sin iniciar el juego ni depender de WRAM.

Invariantes iniciales:

- Los IDs válidos son P1–P4 y no se duplican.
- Un jugador no registrado no puede actuar como activo.
- Un jugador desconectado o fuera no recibe entradas de gameplay.
- Las vidas y puntuaciones individuales no se modifican al actuar sobre otro jugador.
- Una concesión o pérdida de vida se aplica exactamente una vez.
- El inventario de un jugador no modifica el de otro.
- El orden de registro no cambia la identidad lógica.

### 4.2 Escenarios deterministas

Cada prueba debe declarar el estado inicial, las acciones, las condiciones esperadas y un límite temporal. Las semillas aleatorias deben guardarse para reproducir cualquier fallo.

Escenarios iniciales propuestos:

- Registro de P1, P2, P3 y P4 y posterior baja individual.
- Cuatro entradas distintas sin contaminación entre jugadores.
- Daño, muerte, pérdida y concesión de vidas individuales.
- Puntuación e inventario independientes.
- Un jugador fuera mientras los demás continúan.
- Reunión y separación de jugadores para comprobar los umbrales de la cámara híbrida.
- Selección del jugador objetivo por enemigos y sistemas de proximidad.
- Transición de nivel con cuatro participantes.

### 4.3 Pruebas negativas

Cada requisito crítico debe tener una prueba que falle si se elimina la protección correspondiente. Ejemplos: ignorar P4, compartir por error el inventario de P1/P2, duplicar una vida o cambiar repetidamente entre cámara compartida y dividida al oscilar cerca del umbral.

### 4.4 Automatizar antes de ampliar

No debemos añadir P3/P4 a todas las rutinas del port de una sola vez. Primero se valida el registro lógico independiente; luego se mide la viabilidad de scheduler, páginas, creación de actores, OAM, radar, HUD, cámara y referencias A/B. Solo después se autoriza ampliar esas rutas.

## 5. Lo que no debemos trasladar a Zombies Ate My Neighbors: Four Survivors

- **Couchlink:** ejecuta una instancia del juego por participante y compone sus ventanas. No crea cuatro personajes dentro de una misma instancia y no satisface el requisito central.
- **Transporte de red:** no se necesita para cooperativo local con cuatro mandos conectados al mismo equipo.
- **Autoridad distribuida y propiedad de NPC por máquina:** no tiene sentido inmediato en una única simulación local.
- **Reescritura genérica de sincronización:** añadir una capa de sincronización sin necesidad real aumentaría superficie de errores y dificultaría la compatibilidad con el port.

La cámara dividida que buscamos es una función de renderizado/cámara dentro del mismo proceso, no el montaje de cuatro ventanas de juego independientes.

## 6. Compatibilidad con el entorno de desarrollo

La documentación upstream indica que las herramientas de sincronización incluyen código Python y C++17. Los ejecutables de prueba de C++ se construyen con CMake y requieren un compilador C++17; el proyecto declara pruebas realizadas con Visual Studio 2022 en Windows. La suite completa se ejecuta con:

```bash
python -I tools/test_all.py
```

La documentación también aclara que esas pruebas usan dobles y procesos de prueba; no lanzan un juego real. Por tanto, que las pruebas internas de Co-op Anything pasen no demuestra que una adaptación funcione con el port.

Para nuestro entorno Codespaces, el patrón C++17/Python/CMake es compatible en principio con la toolchain Linux prevista. Sin embargo, no se ejecutó la suite upstream en esta auditoría y no se declara compatibilidad verificada ni resultados de compilación.

## 7. Plan de adopción por etapas

| Etapa Zombies Ate My Neighbors: Four Survivors | Uso de Co-op Anything | Criterio de salida |
|---|---|---|
| Player Manager aislado | Patrón `fakeworld`, invariantes y pruebas de mutación | Registro P1–P4 y estados probados sin WRAM |
| Contrato de entrada | Escenarios y secuencias automatizadas | Entradas independientes y ciclo de vida reproducible |
| Viabilidad de cuatro actores | Playbook de investigación inversa y pruebas sistemáticas | Límites reales de scheduler, páginas, spawn y estructuras A/B documentados |
| Adaptación del motor | Bots/escenarios adaptados y pruebas de regresión | Cuatro actores estables en una misma instancia |
| Estado individual, HUD y cámara | Escenarios y oráculos de estado | Puntuación, vidas, inventarios y cámara cumplen requisitos |
| QA de cooperativo local | Puente de inspección, bots y mutación | Pruebas repetibles con resultados PASS/FAIL |
| Multijugador online futuro | `fuzz`, `flight`, `chaos`, `ownership` y `coop-networking` | Modelo de autoridad y transporte definidos y validados antes de implementar red |

## 8. Reglas de seguridad y procedencia

Se adoptan las reglas upstream que son pertinentes:

- Trabajar sobre copias aisladas y no sobre instalaciones o partidas del usuario.
- No instalar herramientas ni descargar archivos grandes sin autorización.
- Fijar versiones y verificar hashes de herramientas externas antes de ejecutarlas.
- Mantener volcados, ROM, activos del juego, partidas y datos privados fuera del repositorio.
- No publicar código o recursos del juego que no tengamos derecho a redistribuir.
- Registrar por separado hechos observados, inferencias, hipótesis y aspectos desconocidos.
- No afirmar que una prueba pasó si no se ejecutó.

La licencia MIT del repositorio Co-op Anything no convierte automáticamente todos los juegos, herramientas de terceros o activos asociados en software MIT. Cada componente reutilizado debe conservar sus avisos y respetar su licencia propia.

## 9. Fuentes upstream consultadas

Repositorio y documentación consultados en la rama `main` de Co-op Anything:

- [Repositorio principal y visión general](https://github.com/cranebeaker/coop-anything)
- [AGENTS.md: fases, límites y reglas para agentes](https://github.com/cranebeaker/coop-anything/blob/main/AGENTS.md)
- [Catálogo de herramientas](https://github.com/cranebeaker/coop-anything/blob/main/tools/README.md)
- [Skill de ingeniería inversa](https://github.com/cranebeaker/coop-anything/blob/main/.agents/skills/coop-reverse-engineer/SKILL.md)
- [Skill de construcción desde cero](https://github.com/cranebeaker/coop-anything/blob/main/.agents/skills/coop-build-from-zero/SKILL.md)
- [Skill de pruebas de sincronización](https://github.com/cranebeaker/coop-anything/blob/main/.agents/skills/coop-sync-testing/SKILL.md)
- [Skill de QA cooperativa](https://github.com/cranebeaker/coop-anything/blob/main/.agents/skills/coop-qa/SKILL.md)
- [Ejemplo fakeworld](https://github.com/cranebeaker/coop-anything/blob/main/tools/fakeworld/README.md)
- [Fuzzer de sincronización](https://github.com/cranebeaker/coop-anything/blob/main/tools/fuzz/README.md)
- [Playbook de QA automatizada](https://github.com/cranebeaker/coop-anything/blob/main/playbook/automated-qa.md)
- [Playbook de pantalla dividida](https://github.com/cranebeaker/coop-anything/blob/main/playbook/split-screen.md)

## 10. Estado de verificación

- [x] README y reglas generales consultados.
- [x] Skills de ingeniería inversa, construcción desde cero, sincronización y QA consultadas.
- [x] Catálogo de herramientas y documentación de fakeworld/fuzz consultados.
- [x] Clasificación de herramientas respecto a la arquitectura local de Zombies Ate My Neighbors: Four Survivors realizada.
- [x] Recomendación de adopción por etapas documentada.
- [ ] Suite de pruebas de Co-op Anything ejecutada: **no ejecutada**.
- [ ] Herramientas copiadas o integradas en Zombies Ate My Neighbors: Four Survivors: **no integradas**.
- [ ] Compatibilidad de cada herramienta con el port demostrada: **pendiente de adaptación y pruebas**.
- [ ] Cooperativo de cuatro jugadores implementado: **no implementado**.

**Conclusión:** Co-op Anything debe permanecer como referencia técnica y banco de patrones. La primera aplicación concreta será diseñar pruebas aisladas del Player Manager y escenarios reproducibles; las herramientas de red se reservarán para una futura fase online.
