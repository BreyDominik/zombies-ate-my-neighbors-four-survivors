# Auditoría de licencias, derechos y atribuciones

**Proyecto:** Zombies Ate My Neighbors: Four Survivors  
**Fecha de revisión:** 12 de diciembre de 2026  
**Alcance:** repositorios del port de PC de moshferatu, Co-op Anything y Zombies Ate My Neighbors: Four Survivors.  
**Naturaleza del documento:** evaluación preliminar de cumplimiento y gestión de riesgos; no constituye asesoramiento jurídico ni determina definitivamente la titularidad de derechos.

## 1. Resumen ejecutivo

La revisión identifica tres situaciones distintas:

1. **Port de PC de moshferatu:** no se encontró una licencia general en el repositorio. Sin embargo, el mantenedor concedió posteriormente una autorización expresa, comunicada por el titular del proyecto a este equipo, para modificar, publicar y distribuir el código fuente modificado y las compilaciones. La licencia MIT incluida en LakeSnes sigue limitada a ese componente; los demás componentes de terceros conservan sus propias condiciones.
2. **Co-op Anything:** el repositorio declara la licencia MIT. Esta permite reutilizar y modificar el material cubierto, siempre que se conserven el aviso de copyright y el texto de licencia en las copias o partes sustanciales. El trabajo auditado hasta la fecha utiliza metodologías como referencia; no incorpora su código ni su runtime.
3. **Zombies Ate My Neighbors: Four Survivors:** el repositorio principal no declara una licencia propia. El código Player Manager aparece en un pull request de borrador y se presenta como código independiente, sin integración ni copia del port. No debe suponerse que otras personas tienen permiso para reutilizarlo.

**Conclusión operativa:** la autorización expresa reportada del mantenedor levanta el bloqueo de permiso para modificar, publicar y distribuir el código fuente modificado y las compilaciones del port. La integración puede avanzar dentro de ese alcance, manteniendo el registro de la evidencia y respetando las licencias independientes de terceros. Esta autorización no resuelve los derechos sobre el videojuego original, su ROM, recursos audiovisuales o marcas. La licencia MIT de Co-op Anything tampoco concede derechos sobre el port ni sobre el videojuego original.

## 2. Método y límites

Se revisaron los metadatos de GitHub, los árboles de archivos de las ramas principales, los README, los archivos de licencia identificables y los cambios de los pull requests relevantes del repositorio propio.

La revisión es una fotografía de los repositorios públicos disponibles el 12 de diciembre de 2026. No incluye:
- búsqueda registral exhaustiva de marcas ante el INPI;
- contratos privados, permisos por correo o acuerdos no publicados;
- verificación de titularidad actual de todos los derechos del videojuego;
- comparación forense de cada línea de código con todos los proyectos mencionados;
- dictamen sobre excepciones legales aplicables a ingeniería inversa, interoperabilidad o modificaciones de videojuegos en cada jurisdicción.

La falta de un archivo de licencia en GitHub no prueba por sí sola quién es titular de cada archivo ni descarta que exista un permiso privado. Sí significa que no se encontró una licencia pública general que permita asumir reutilización.

## 3. Port de PC de moshferatu

Repositorio: https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port

### 3.1. Estado de licencia

- La API de GitHub devuelve `license: null`.
- La raíz de la rama `main` no contiene `LICENSE`, `COPYING` ni `NOTICE` general.
- El README describe un port no oficial, explica que requiere una ROM aportada por el usuario y declara que el código se generó con herramientas de IA. Ninguna de esas declaraciones concede por sí misma una licencia de reutilización.
- GitHub explica que, si un repositorio no incluye licencia, se aplican los derechos de autor por defecto: la publicación permite consultar el código en GitHub, pero no concede automáticamente permisos generales para reproducirlo, distribuirlo o crear obras derivadas fuera de los permisos de la plataforma.

Referencias:
- Repositorio: https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port
- README: https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/main/README.md
- GitHub, licenciar un repositorio: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository

### 3.2. Componentes de terceros identificados

El árbol `third_party` de la revisión contiene:

| Componente | Aviso/licencia identificada | Alcance |
|---|---|---|
| LakeSnes | Archivo `third_party/lakesnes/LICENSE.txt`, licencia MIT | Se aplica a LakeSnes, no al port completo. |
| stb_image_write | El encabezado declara dominio público | El aviso corresponde a ese componente. |
| stb_truetype | El encabezado declara dominio público | El aviso corresponde a ese componente. |

La presencia de estos componentes con licencias o declaraciones propias no concede derechos sobre el resto del código del port. Si se reutiliza alguno de ellos, deben conservarse sus avisos y comprobarse las condiciones exactas de la versión utilizada.

El README también reconoce proyectos como zelda3, LakeSnes, Necrofy y modificaciones de Zombies Ate My Neighbors como referencias o inspiraciones. Esos agradecimientos no equivalen a una licencia general ni prueban que el código de esos proyectos esté incorporado.

### 3.3. Autorización expresa del mantenedor

El titular del proyecto comunicó que moshferatu respondió lo siguiente:

> You can modity, publish and distribute the modified source code and builds.

Se conserva la redacción exactamente como fue transmitida, incluida la errata tipográfica «modity». La interpretación operativa es que el mantenedor autoriza modificar, publicar y distribuir el código fuente modificado y las compilaciones derivadas.

**Estado de evidencia:** el texto fue proporcionado por el responsable de Four Survivors en esta conversación. A la fecha de esta actualización no se adjuntó enlace, captura ni exportación del mensaje original; por ello, este documento registra una comunicación reportada por el responsable del proyecto, no una verificación independiente del mensaje o de la identidad de su emisor. Se recomienda conservar el mensaje original y añadir su enlace o captura a este registro cuando esté disponible.

### 3.4. Alcance y límites de la autorización

La autorización cubre expresamente modificación, publicación y distribución del código fuente modificado y de las compilaciones. No especifica por sí sola condiciones de atribución, obligación de publicar modificaciones, uso comercial, sublicencia, duración, revocación ni alcance territorial. No se deben inventar condiciones ni asumir que la autorización modifica las licencias independientes de componentes de terceros.

La autorización del mantenedor del port tampoco concede derechos sobre la ROM, código, gráficos, música, marcas u otros elementos del videojuego original que pertenezcan a terceros. Four Survivors no distribuirá la ROM original ni recursos protegidos del juego.

**Conclusión operativa:** queda levantado el bloqueo de permiso del mantenedor para modificar, publicar y distribuir el código fuente modificado y las compilaciones del port, sobre la base de la comunicación reportada. Antes de una release se debe mantener el inventario de terceros, conservar avisos aplicables y revisar por separado los derechos del videojuego original.

## 4. Co-op Anything

Repositorio: https://github.com/cranebeaker/coop-anything

### 4.1. Licencia

GitHub identifica la licencia MIT y el repositorio contiene un archivo `LICENSE` con copyright de cranebeaker y colaboradores (2026).

La licencia MIT permite usar, copiar, modificar, fusionar, publicar, distribuir, sublicenciar y vender copias del software cubierto. Exige incluir el aviso de copyright y el texto de permiso en todas las copias o partes sustanciales. También contiene una exclusión amplia de garantías y responsabilidad.

Referencia:
- Licencia: https://github.com/cranebeaker/coop-anything/blob/main/LICENSE
- README: https://github.com/cranebeaker/coop-anything

### 4.2. Uso realizado en este proyecto

La auditoría de herramientas y la estrategia de pruebas de Four Survivors consultan Co-op Anything como referencia metodológica: pruebas en entornos aislados, escenarios deterministas, secuencias controladas por bots y pruebas de mutación.

Los cambios revisados en Four Survivors describen esa relación como referencia metodológica. No se identificó incorporación de código fuente, runtime, MCP server ni herramientas ejecutables de Co-op Anything en el Player Manager o en el repositorio principal.

La licencia MIT no es necesaria para aplicar una idea o metodología de forma independiente. Sí debe cumplirse si en el futuro se copia código, documentación sustancial, scripts u otros materiales cubiertos por esa licencia. En tal caso, se debe:
- conservar el aviso de copyright y el texto MIT;
- registrar el archivo o componente reutilizado y su versión;
- revisar avisos de terceros dentro de ese componente;
- evitar presentar Co-op Anything como autor o licenciante del código original del juego.

**Riesgo actual: bajo**, limitado a atribución y a evitar copias sustanciales no documentadas. La licencia MIT de Co-op Anything no concede derechos sobre Zombies Ate My Neighbors, el port de moshferatu ni sus recursos.

## 5. Zombies Ate My Neighbors: Four Survivors

Repositorio: https://github.com/BreyDominik/zombies-ate-my-neighbors-four-survivors

### 5.1. Estado de licencia

- La rama principal no contiene un archivo `LICENSE`; GitHub devuelve `license: null`.
- La rama principal revisada contiene únicamente un README mínimo.
- Los documentos de presentación, créditos, auditorías y el código Player Manager están en pull requests abiertos de borrador y no fusionados en la rama principal.
- El pull request del Player Manager declara expresamente que el módulo es código original e independiente, sin copiar ni modificar el port, sin ROM ni recursos protegidos y sin integración con el motor upstream.

Sin una licencia propia, el código y la documentación originales del repositorio permanecen sujetos al régimen de derechos de autor por defecto. La visibilidad pública no equivale a una autorización general para que terceros los reutilicen.

### 5.2. Recomendación para licenciar nuestro trabajo

No añadir todavía una licencia general que parezca cubrir indistintamente todo el contenido. Antes hay que separar:
- código original escrito para Four Survivors;
- documentación y especificaciones originales;
- componentes de terceros y sus avisos;
- nombres, marcas, personajes y recursos del videojuego original;
- código del port upstream, si en algún momento se obtiene autorización para incorporarlo.

Cuando se decida publicar el código original, puede añadirse una licencia de software para ese código con un alcance explícito. La licencia elegida no debe pretender licenciar la ROM, los recursos del juego, las marcas ni el código upstream no autorizado. Las contribuciones de terceros también deben tener una procedencia y permiso de licencia claros.

No se recomienda copiar un archivo MIT al repositorio completo sin definir antes su alcance y sin comprobar que todas las contribuciones que se pretende cubrir pueden publicarse bajo esos términos.

## 6. Derechos sobre el videojuego original

El videojuego original constituye una capa de derechos independiente de la licencia del port.

La Ley argentina 11.723 incluye los programas de computación fuente y objeto entre las obras protegidas. Su artículo 2 reconoce facultades de reproducción y adaptación, mientras que el artículo 1 distingue la expresión protegida de las ideas, procedimientos y métodos en sí. Por ello, desarrollar una mecánica técnica propia no equivale automáticamente a tener permiso para copiar código, gráficos, música, personajes, mapas, diálogos o datos protegidos.

La ausencia de una ROM en nuestro repositorio es una medida prudente, pero no resuelve por sí sola todos los derechos que podrían estar implicados en una modificación o adaptación del videojuego.

Reglas de trabajo:
- No subir ni distribuir ROM, dumps, archivos de juego, música, gráficos, sprites, mapas, fuentes extraídas ni otros recursos originales.
- No incluir archivos de juego en releases, paquetes, instaladores, demos o arte promocional.
- No extraer y volver a empaquetar recursos originales para crear el logotipo o la identidad visual del proyecto.
- Mantener el requisito de que el usuario aporte su propia copia del juego cuando corresponda, sin enlazar a copias no autorizadas ni dar instrucciones para obtenerlas ilegalmente.
- Crear desde cero los recursos gráficos, sonoros y de interfaz que sean necesarios para Four Survivors.
- Revisar por separado cualquier función que altere la presentación, el contenido o el comportamiento del juego original antes de distribuirla.

Referencia normativa:
- Ley 11.723, texto actualizado: https://www.argentina.gob.ar/normativa/nacional/ley-11723-42755/actualizacion

## 7. Nombre, marcas e identidad visual

El uso del título Zombies Ate My Neighbors en el nombre del proyecto permite identificar el juego al que se refiere el trabajo, pero no debe presentarse como una autorización de marca ni como prueba de afiliación.

La Ley argentina 22.362 regula el registro y la exclusividad de uso de marcas. Esta auditoría no verificó en la base del INPI la situación registral actual de las marcas relevantes ni determina si el uso concreto del nombre está permitido en todos los territorios.

Medidas recomendadas:
- Mantener el nombre completo del proyecto acompañado de expresiones como “proyecto independiente” y “no oficial”.
- Conservar el aviso de ausencia de afiliación, patrocinio o respaldo.
- No utilizar logotipos corporativos de LucasArts o Konami como identidad propia.
- No diseñar una presentación que sugiera que se trata de una edición oficial.
- Crear un logotipo y subtítulo originales. Si el juego muestra recursos de la ROM que aporta el usuario, no extraerlos ni redistribuirlos como archivos del proyecto.
- No solicitar ni registrar marcas que incorporen signos de terceros sin revisión jurídica previa.

Referencia normativa:
- Ley 22.362, texto actualizado: https://www.argentina.gob.ar/normativa/nacional/ley-22362-18803/actualizacion

## 8. Matriz de riesgos y decisiones

| Área | Nivel preliminar | Decisión |
|---|---|---|
| Código propio del port | Autorizado por el mantenedor, según comunicación reportada | Se permite modificar, publicar y distribuir código fuente modificado y compilaciones; conservar evidencia y revisar condiciones no especificadas. |
| LakeSnes | Condicionado | Respetar MIT solo para ese componente; no extenderla al port. |
| stb_image_write / stb_truetype | Condicionado | Mantener avisos y verificar la declaración de dominio público antes de reutilizar. |
| Co-op Anything, metodologías | Bajo | Continuar con implementación independiente y atribución. |
| Código o documentación copiados de Co-op Anything | Condicionado | Aplicar MIT y revisar avisos de terceros si se copian materiales. |
| Código original de Four Survivors | Medio / pendiente de decisión | Mantener sin licencia general hasta definir alcance y política de contribuciones. |
| ROM y recursos originales del juego | Alto | No incluir ni distribuir. |
| Modificación de presentación o comportamiento del juego | No resuelto | Requiere análisis de derechos antes de distribución. |
| Nombre del juego y marcas | No resuelto | Mantener identificación referencial y descargo; verificar marcas antes de comercializar. |

## 9. Puertas de aprobación antes de publicar una versión jugable

No publicar un binario, instalador, paquete de código fuente integrado ni release derivada hasta completar estos puntos:

- [x] Obtener autorización del mantenedor para modificar, publicar y distribuir el código fuente modificado y las compilaciones (comunicación reportada; archivar el mensaje original y su enlace/captura cuando estén disponibles).
- [ ] Inventariar los componentes de terceros que entren en el build y conservar sus licencias y avisos.
- [ ] Definir una licencia que cubra únicamente las contribuciones originales de Four Survivors que se puedan licenciar.
- [ ] Revisar los derechos de los recursos audiovisuales, datos y marcas utilizados en el juego y en la distribución.
- [ ] Confirmar que ningún paquete contiene ROM ni archivos de juego protegidos.
- [ ] Revisar los textos de atribución, independencia y ausencia de respaldo oficial.
- [ ] Obtener revisión jurídica profesional para el alcance de distribución previsto, especialmente si se publicará internacionalmente o con fines comerciales.

## 10. Fuentes primarias y referencias

- Port de PC: https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port
- README del port: https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/main/README.md
- Licencia LakeSnes: https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/main/third_party/lakesnes/LICENSE.txt
- stb_image_write: https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/main/third_party/stb/stb_image_write.h
- stb_truetype: https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port/blob/main/third_party/stb/stb_truetype.h
- Co-op Anything: https://github.com/cranebeaker/coop-anything
- Licencia MIT de Co-op Anything: https://github.com/cranebeaker/coop-anything/blob/main/LICENSE
- Four Survivors: https://github.com/BreyDominik/zombies-ate-my-neighbors-four-survivors
- GitHub, licenciamiento de repositorios: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository
- Argentina, Ley 11.723: https://www.argentina.gob.ar/normativa/nacional/ley-11723-42755/actualizacion
- Argentina, Ley 22.362: https://www.argentina.gob.ar/normativa/nacional/ley-22362-18803/actualizacion

---

**Estado de la auditoría:** revisión documental actualizada tras la autorización reportada del mantenedor del port. La autorización no sustituye la revisión de licencias de terceros ni los derechos sobre el videojuego original. Ningún pull request se fusiona como parte de esta auditoría.
