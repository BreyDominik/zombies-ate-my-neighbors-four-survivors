# Zombies Ate My Neighbors: Four Survivors — Player Manager core v0.1

**Estado:** Implementación aislada en el [PR #7](https://github.com/BreyDominik/zombies-ate-my-neighbors-four-survivors/pull/7); CI satisfactoria; no integrada con el port.  
**Lenguaje:** C11.  
**Dependencias:** Ninguna.  
**Pruebas:** 17 casos unitarios en un ejecutable CMake independiente; CTest y GitHub Actions pasaron en Ubuntu 24.04 con GCC 13.3.0. [Ejecución CI más reciente](https://github.com/BreyDominik/zombies-ate-my-neighbors-four-survivors/actions/runs/48988874948).

## Alcance de esta entrega

Esta primera implementación materializa el registro lógico P1–P4 definido en el diseño del Player Manager.

Incluye:
- Identidades estables P1–P4, independientes del orden de detección de mandos.
- Registro y baja de jugadores.
- Estados implementados UNREGISTERED, READY y ACTIVE.
- Transiciones controladas READY → ACTIVE → READY.
- Consultas y enumeración estable P1–P4 de jugadores registrados y activos.
- Conteos de jugadores registrados y activos.
- Rechazo de IDs inválidos, registros duplicados y transiciones no válidas.
- Aislamiento entre instancias de PlayerManager.
- Pruebas unitarias sin ROM, SDL ni WRAM.

## Decisiones explícitas de alcance

- Un jugador activo debe desactivarse antes de poder darse de baja.
- Registrar dos veces el mismo ID se rechaza.
- La identidad lógica no depende del número de mando ni de su orden de conexión.
- El módulo no administra dispositivos, teclados, mandos ni asociaciones de entrada.
- No incluye sincronización interna; el código que lo utilice debe serializar el acceso desde un único hilo o aplicar sincronización externa.
- OUT y DISCONNECTED quedan fuera de la API inicial: su semántica requiere decisiones de gameplay y de entrada.
- Puntuación, vidas, salud e inventario no se incluyen todavía. Su propiedad y persistencia se definirán en módulos posteriores.
- No se asignan direcciones WRAM ni se llaman rutinas del port original.
- El módulo no modifica ni incorpora código del port de moshferatu.

## Compilación y pruebas

Desde la raíz del repositorio, ejecutar:

    cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
    cmake --build build --parallel 2
    ctest --test-dir build --output-on-failure

## Criterios de aceptación

- Los cuatro IDs pueden registrarse simultáneamente.
- Un quinto ID o un ID fuera de rango se rechaza.
- Los registros duplicados se rechazan sin alterar el estado.
- Las transiciones de ciclo de vida se validan.
- Dar de baja un jugador no modifica los demás.
- Re-registrar un ID comienza en estado limpio.
- La enumeración mantiene el orden lógico P1–P4 y respeta la capacidad del buffer de salida.
- No se requieren ROM, SDL, mandos ni recursos externos.

## Limitaciones conocidas

Esta entrega no demuestra que el port original pueda crear cuatro actores. Tampoco resuelve páginas de jugador, scheduler, IDs de colisión, OAM, radar, IA, cámara, HUD, score slots, rescates, vidas ni inventarios. Es un componente autónomo que deberá integrarse únicamente después de completar la revisión técnica y legal del port de origen.
