# Zombies Ate My Neighbors: Four Survivors — Fase 0: línea base técnica

**Versión:** 0.1  
**Estado:** Configuración headless y seis pruebas sin ROM verificadas en GitHub Actions; validación con ROM, películas y frontend interactivo pendiente.  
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
cmake --build build --target zamn_test_video zamn_test_registers zamn_test_scale zamn_test_smooth zamn_test_twinstick zamn_test_cheats --parallel 2
```

Esta configuración, combinada con los objetivos indicados, permite compilar la biblioteca del port y los ejecutables de prueba seleccionados sin construir el frontend SDL ni la biblioteca de referencia de sonido que no forma parte del juego. No representa una validación completa del juego interactivo.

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

Se ejecutó una validación headless automatizada en GitHub Actions sobre el commit upstream `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb`, con Ubuntu 24.04, GCC 13.3.0, CMake y Ninja. La configuración CMake terminó correctamente y se compilaron los objetivos seleccionados. La ejecución [48988293991](https://github.com/BreyDominik/zombies-ate-my-neighbors-four-survivors/actions/runs/48988293991) finalizó correctamente.

Resultados:

| Prueba | Resultado | Evidencia / límite |
| --- | --- | --- |
| `zamn_test_video` | PASS | 400 frames sintéticos; cero diferencias en las comprobaciones reportadas frente al PPU. |
| `zamn_test_registers` | PASS | 2.000.000 de pasos aleatorios; cero diferencias reportadas frente al PPU. |
| `zamn_test_scale` | PASS | Todas las comprobaciones pasaron. |
| `zamn_test_smooth` | PASS | Todas las comprobaciones pasaron. |
| `zamn_test_twinstick` | PASS parcial | Pasaron las comprobaciones sintéticas; la sección que requiere una ROM real no se ejecutó. |
| `zamn_test_cheats` | PASS parcial | Pasaron las comprobaciones sintéticas; la sección que requiere una ROM real no se ejecutó. |

También se intentó compilar todos los objetivos del proyecto. Esa compilación completa falló en `src/sound/driver.c:1584` porque `NULL` no está declarado y falta incluir `<stddef.h>`. El `CMakeLists.txt` indica que `zamn_sound_driver` es una biblioteca de referencia usada solo por pruebas de sonido y que el juego no la enlaza. Por eso el flujo automatizado compila objetivos concretos y evita ese objetivo opcional; no se modificó el upstream.

La línea base queda **verificada para los seis objetivos sin ROM enumerados**, no para la totalidad del port. Las pruebas que requieren ROM, películas, SDL o dispositivos físicos siguen pendientes.

## 6. Datos que deben registrarse al ejecutar

Completar esta tabla en el primer entorno de compilación:

| Dato | Resultado |
| --- | --- |
| Commit exacto | `d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb` |
| Sistema operativo y versión | Ubuntu 24.04 (GitHub-hosted runner) |
| Arquitectura | x86_64 (runner `ubuntu-24.04`) |
| Compilador y versión | GCC 13.3.0 |
| CMake y versión | Configuración correcta; versión del runner no consignada en el resumen de ejecución |
| Generador | Ninja |
| Configuración CMake | `Debug`, `ZAMN_BUILD_SDL=OFF` |
| Resultado de compilación | PASS para los seis objetivos seleccionados; compilación de todos los objetivos bloqueada por `src/sound/driver.c` |
| Pruebas ejecutadas | `zamn_test_video`, `zamn_test_registers`, `zamn_test_scale`, `zamn_test_smooth`, `zamn_test_twinstick`, `zamn_test_cheats` |
| Pruebas PASS / FAIL / BLOCKED | 6 PASS (dos solo en modo sintético); pruebas con ROM/películas: BLOCKED / NOT RUN |
| ROM y películas disponibles localmente | No disponibles en el runner; no se subieron al repositorio |

## 7. Consecuencia para Zombies Ate My Neighbors: Four Survivors

Hasta que la línea base esté ejecutada y registrada:

- No se debe atribuir al futuro Player Manager el fallo del objetivo opcional `zamn_sound_driver`.
- No se debe modificar el código del port original; además de la cautela técnica, su repositorio no publica una licencia general para el port.
- El nuevo módulo Player Manager debe permanecer desacoplado de WRAM, SDL y scheduler en su primera iteración.
- Antes de integrar código derivado del port, se deben aclarar los permisos de uso y distribución.
- La siguiente validación pendiente es ejecutar pruebas que requieren ROM y películas en un entorno privado del usuario, sin subir esos recursos al repositorio.

## 8. Referencias

- [README del port original](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/README.md)
- [CMakeLists.txt del port original](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb/CMakeLists.txt)
- [Plan de implementación del Player Manager](player-manager-implementation-plan.md)
