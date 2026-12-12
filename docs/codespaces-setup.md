# Entorno de desarrollo remoto — GitHub Codespaces

**Proyecto:** Zombies Ate My Neighbors: Four Survivors  
**Estado:** Configuración inicial preparada; pendiente de creación y validación por el usuario.  
**Rama:** `docs/codespaces-environment`

## 1. Objetivo

Proporcionar un entorno Linux remoto para trabajar desde el navegador de un iPhone, editar C, utilizar Git y CMake, compilar el port original y ejecutar pruebas que no requieran una ROM ni dispositivos físicos.

Este entorno no sustituye las pruebas gráficas y de mandos que deberán realizarse en una PC.

## 2. Configuración incluida

La carpeta `.devcontainer/` define una imagen basada en Ubuntu 24.04 con:

- GCC y herramientas de construcción de C/C++ (`build-essential`).
- CMake.
- Ninja.
- GDB.
- Git.
- Extensiones de Visual Studio Code para C/C++ y CMake.

La configuración no instala SDL2 porque la primera compilación se realizará con el frontend SDL desactivado. Esto evita descargar y compilar SDL2 durante la primera preparación.

## 3. Crear el Codespace desde iPhone

1. Abrir este repositorio en Safari: https://github.com/BreyDominik/zombies-ate-my-neighbors-four-survivors
2. Cambiar a la rama `docs/codespaces-environment`.
3. Abrir el menú **Code**.
4. Seleccionar la pestaña **Codespaces**.
5. Elegir **Create codespace on docs/codespaces-environment**.
6. Esperar a que termine la creación del entorno y se abra Visual Studio Code en el navegador.

Los nombres y la disposición de los controles pueden variar ligeramente según la versión de GitHub y el tamaño de pantalla.

Antes de crear el entorno, revisar la cuota y las condiciones de facturación de Codespaces de la cuenta de GitHub. El uso de cómputo y almacenamiento puede estar sujeto a límites o cargos. Detener el Codespace cuando no se esté utilizando.

## 4. Clonar el port original

Una vez abierto el Codespace, abrir una terminal integrada y ejecutar:

```sh
git clone https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port.git upstream-port
cd upstream-port
git checkout d4f2adc70ab1d773e5a8f5c68c7fcb8fb900eecb
```

Se fija el commit auditado para que la línea base sea reproducible. Esta operación clona el repositorio original en el Codespace; no modifica el repositorio de moshferatu ni el repositorio Zombies Ate My Neighbors: Four Survivors.

## 5. Primera configuración y compilación

Desde la carpeta `upstream-port`, ejecutar:

```sh
cmake -S . -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=Debug \
  -DZAMN_BUILD_SDL=OFF
cmake --build build --target zamn_test_video zamn_test_registers zamn_test_scale zamn_test_smooth zamn_test_twinstick zamn_test_cheats --parallel 2
```

La opción `ZAMN_BUILD_SDL=OFF` desactiva el frontend interactivo SDL. El objetivo es comprobar los componentes headless y los ejecutables de prueba que no dependen de SDL.

La compilación puede tardar varios minutos. El parámetro `--parallel 2` limita el trabajo simultáneo inicial. Se recomienda construir los seis objetivos indicados y no todos los objetivos de CMake: la compilación completa del commit auditado se detiene en la biblioteca opcional `zamn_sound_driver`, usada solo por pruebas de sonido, debido a un `NULL` sin incluir `<stddef.h>` en `src/sound/driver.c`. El juego no enlaza esa biblioteca. No se ha modificado el código upstream.

## 6. Pruebas iniciales sin ROM

Después de una compilación satisfactoria, ejecutar individualmente los binarios que se hayan generado:

```sh
./build/zamn_test_video
./build/zamn_test_registers
./build/zamn_test_scale
./build/zamn_test_smooth
./build/zamn_test_twinstick
./build/zamn_test_cheats
```

Estos ejecutables contienen pruebas que pueden ejecutarse con datos sintéticos o sin cargar una ROM. La lista no representa toda la batería del port.

No se debe ejecutar ni clasificar como fallida una prueba que requiera ROM, películas de entrada u otros archivos que no estén disponibles. Registrar esos casos como **BLOCKED**.

## 7. Registro de resultados

Registrar en la línea base:

- Commit exacto del port.
- Versión de Ubuntu, GCC, CMake y Ninja.
- Comando de configuración utilizado.
- Resultado de compilación.
- Resultado individual de cada prueba ejecutada.

Usar estos estados:

- **PASS:** la prueba terminó y reportó éxito.
- **FAIL:** la prueba se ejecutó y reportó una discrepancia.
- **BLOCKED:** faltan recursos necesarios, como ROM o películas.
- **NOT RUN:** no se ejecutó.

No declarar que la línea base está completada hasta disponer de resultados reales de compilación y pruebas.

## 8. Límites del entorno remoto

Codespaces permite editar, compilar, depurar código y ejecutar pruebas automatizadas. No proporciona por sí solo:

- Acceso a los mandos USB conectados físicamente al iPhone.
- Una validación fiable de la experiencia gráfica del juego en una pantalla de escritorio.
- Pruebas de latencia, rendimiento o comportamiento de cuatro mandos físicos.
- Una sustitución completa de la notebook para validar el frontend interactivo.

La notebook con Windows 10 se reservará para las pruebas locales de interfaz, mandos y rendimiento cuando sean necesarias.

## 9. Seguridad y archivos del juego

No subir ROM, BIOS, archivos de partidas, películas privadas ni otros recursos protegidos al repositorio Zombies Ate My Neighbors: Four Survivors. Si una prueba requiere un archivo legítimo que el usuario ya posee, debe mantenerse fuera del control de versiones y gestionarse localmente conforme a sus derechos de uso.

## 10. Estado

- [x] Definir imagen de desarrollo Ubuntu 24.04.
- [x] Incluir GCC, CMake, Ninja, GDB y Git.
- [x] Desactivar SDL en la primera compilación de referencia.
- [x] Documentar la creación del Codespace desde navegador móvil.
- [ ] Crear el Codespace en la cuenta de GitHub.
- [ ] Clonar el port original en el entorno remoto.
- [ ] Ejecutar configuración y compilación.
- [ ] Ejecutar pruebas sin ROM.
- [ ] Registrar resultados reales de la línea base.

## Validación automatizada de la línea base

Esta propuesta incluye el flujo `.github/workflows/upstream-baseline.yml`. Una vez que el PR que lo contiene se integre en `main`, GitHub Actions podrá ejecutarlo en cambios posteriores del propio flujo y mediante ejecución manual. El trabajo obtiene el commit upstream auditado, configura una compilación headless, compila el port y ejecuta las pruebas identificadas como independientes de ROM y películas.

Este flujo no sustituye las pruebas interactivas ni valida cuatro jugadores. Tampoco ejecuta objetivos que necesitan una ROM o películas. Su función es obtener una primera evidencia reproducible de compilación y regresión sin distribuir datos del juego.

El primer flujo de validación headless ya finalizó correctamente: [ejecución 48988293991](https://github.com/BreyDominik/zombies-ate-my-neighbors-four-survivors/actions/runs/48988293991). Compiló los seis objetivos seleccionados y ejecutó sus pruebas. `zamn_test_twinstick` y `zamn_test_cheats` pasaron solo sus comprobaciones sintéticas, porque no había ROM. Esta evidencia no valida las pruebas que requieren ROM, películas, SDL o mandos físicos.
