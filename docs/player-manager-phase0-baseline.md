# Zombies Ate My Neighbors: Four Survivors — Fase 0: línea base técnica

**Versión:** 0.1  
**Estado:** Auditoría documental completada; ejecución de compilación y pruebas pendiente de un entorno de desarrollo.  
**Port de referencia:** `moshferatu/zombies-ate-my-neighbors-pc-port`  
**Commit auditado:** `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`

## 1. Resultado de la auditoría

Se revisaron el README y el `CMakeLists.txt` del commit de referencia.

- El proyecto usa CMake 3.20 o posterior.
- El lenguaje del proyecto es C11.
- Si no se especifica, `CMAKE_BUILD_TYPE` se establece en `Release`.
- La configuración SDL interactiva está habilitada por defecto mediante `ZAMN_BUILD_SDL=ON`.
- En Linux, SDL2 se compila desde código fuente por defecto cuando no se encuentra una instalación compatible, salvo que se configure `ZAMN_BUNDLE_SDL=OFF`.
- La opción `ZAMN_BUILD_SDL=OFF` desactiva el frontend interactivo y sus objetivos dependientes de SDL; el objetivo headless continúa disponible.
- No se encontró una declaración de `enable_testing()` ni de `add_test()` en el `CMakeLists.txt` auditado. La batería se compone principalmente de ejecutables de prueba independientes; no se debe dar por hecho que `ctest` los ejecutará.
- El README indica que el port requiere que el usuario proporcione una ROM original compatible. No se debe incluir ni distribuir esa ROM en el repositorio del proyecto Zombies Ate My Neighbors: Four Survivors.

## 2. Objetivos de prueba identificados

El CMake auditado define, entre otros, estos ejecutables de prueba:

| Objetivo | Área |
| --- | --- |
| `zamn_test_video` | Comparación del renderizado de vídeo |
| `zamn_test_registers` | Lectura y escritura de registros de vídeo |
| `zamn_test_scale` | Aritmética de escalado |
| `zamn_test_smooth` | Interpolación y cadencia de movimiento |
| `zamn_test_layers` | Capas y sprites mediante reproducción de una película |
| `zamn_test_twinstick` | Parches y lógica twin-stick |
| `zamn_test_cheats` | Banderas y parches de trucos |
| `zamn_test_player` | Seguimiento y audio del jugador |
| `zamn_test_bank_sfx` | Bancos de efectos de sonido |
| `zamn_test_dsp` | Comparación del DSP |
| `zamn_test_sound` | Comparación del sistema de sonido |
| `zamn_test_radar` | Renderizado del radar |
| `zamn_test_present` | Presentación SDL |
| `zamn_test_pad` | Lógica de controles |
| `zamn_test_config` | Lectura y escritura de configuración |

La disponibilidad de algunos objetivos depende de `ZAMN_BUILD_SDL`. En particular, `zamn_test_present`, `zamn_test_pad` y `zamn_test_config` se declaran dentro del bloque del frontend SDL.

Varios programas de prueba que comparan ejecución del juego, audio o películas necesitan una ROM y, en algunos casos, archivos de entrada adicionales. En particular, `zamn_test_radar`, `zamn_test_layers` y `zamn_test_player` reciben una ROM y una película; no deben clasificarse como pruebas sin ROM. La documentación de cada ejecutable y sus argumentos debe revisarse antes de interpretar una ejecución sin esos recursos como un fallo del código.

## 3. Configuración reproducible propuesta

Para una primera compilación de referencia en Linux, sin frontend SDL ni descarga automática de SDL2:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DZAMN_BUILD_SDL=OFF
cmake --build build --parallel
```

Esta configuración permite comprobar la compilación de los componentes headless y de los objetivos que no dependen del frontend SDL. No representa una validación completa del juego interactivo.

Para incluir el frontend y los objetivos de prueba SDL, se debe disponer de un entorno SDL2 compatible o permitir que CMake obtenga y compile SDL2. En Linux, la opción de empaquetado SDL está habilitada por defecto. La configuración exacta debe anotarse junto con la versión de compilador, CMake, sistema operativo y dependencias.

## 4. Ejecución de pruebas

Después de compilar, ejecutar individualmente los programas de prueba aplicables desde el directorio de compilación. Ejemplo de pruebas headless que no requieren una ROM:

```sh
./build/zamn_test_video
./build/zamn_test_registers
./build/zamn_test_scale
./build/zamn_test_smooth
./build/zamn_test_twinstick
./build/zamn_test_cheats
```

Los nombres y rutas exactos de los binarios pueden variar según el generador y el sistema operativo. Antes de ejecutar, comprobar que cada objetivo se haya construido. `zamn_test_radar` queda excluido de esta lista porque requiere una ROM y una película de entrada.

No ejecutar pruebas que requieren ROM o películas sin los recursos correspondientes. Registrar por separado:
- PASS: el ejecutable terminó y reportó éxito.
- FAIL: el ejecutable ejecutó una comprobación y reportó una discrepancia.
- BLOCKED: faltan ROM, película, SDL u otro recurso necesario.
- NOT RUN: el ejecutable no se construyó o no se ejecutó.

## 5. Estado real de la línea base

**No se ha ejecutado una compilación ni una prueba en este trabajo.** La auditoría se realizó leyendo los archivos del repositorio en GitHub. No hay un entorno de compilación conectado a esta sesión que permita clonar el port, configurar CMake y ejecutar los binarios.

Por tanto, no se registran resultados PASS/FAIL ficticios. La ejecución queda pendiente de un entorno Linux o Windows con el repositorio clonado.

## 6. Datos que deben registrarse al ejecutar

Completar esta tabla en el primer entorno de compilación:

| Dato | Resultado |
| --- | --- |
| Commit exacto | `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb` |
| Sistema operativo y versión | Pendiente |
| Arquitectura | Pendiente |
| Compilador y versión | Pendiente |
| CMake y versión | Pendiente |
| Configuración CMake | Pendiente |
| Resultado de compilación | Pendiente |
| Pruebas ejecutadas | Pendiente |
| Pruebas PASS / FAIL / BLOCKED | Pendiente |
| ROM y películas disponibles localmente | Pendiente; no subirlas al repositorio |

## 7. Consecuencia para Zombies Ate My Neighbors: Four Survivors

Hasta que la línea base esté ejecutada y registrada:

- No se debe atribuir al futuro Player Manager ningún fallo de compilación o prueba.
- No se debe modificar el código del port original.
- El nuevo módulo Player Manager debe permanecer desacoplado de WRAM, SDL y scheduler en su primera iteración.
- La siguiente tarea de ingeniería será preparar un entorno reproducible y ejecutar esta línea base antes de introducir código nuevo.

## 8. Referencias

- [README del port original](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/README.md)
- [CMakeLists.txt del port original](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/CMakeLists.txt)
- [Plan de implementación del Player Manager](player-manager-implementation-plan.md)
