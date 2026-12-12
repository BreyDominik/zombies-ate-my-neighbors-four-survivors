<div align="center">

# Zombies Ate My Neighbors: Four Survivors

**Proyecto independiente que explora la incorporación de cooperativo local para cuatro jugadores al port de PC de _Zombies Ate My Neighbors_.**

[![Estado del proyecto](https://img.shields.io/badge/estado_pre--implementaci%C3%B3n-6b7280)](#estado-del-proyecto)
[![Objetivo](https://img.shields.io/badge/objetivo-PC-2563eb)](#alcance-del-proyecto)
[![Jugadores](https://img.shields.io/badge/jugadores_locales-4_previstos-7c3aed)](#objetivos-de-dise%C3%B1o)

[English](README.md) · [Español](README.es.md) · [Créditos](CREDITS.es.md)

</div>

---

## Descripción

**Zombies Ate My Neighbors: Four Survivors** es un proyecto independiente de aficionados cuyo propósito es ampliar el [port no oficial para PC desarrollado por moshferatu](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port) para incorporar **hasta cuatro jugadores en cooperativo local**.

El proyecto busca aprovechar la implementación existente para dos jugadores, conservar el comportamiento original del juego y desarrollar los sistemas adicionales necesarios para ofrecer una experiencia fiable de cuatro jugadores.

Este repositorio reúne la investigación, las especificaciones técnicas, las decisiones de arquitectura, la planificación de implementación y, cuando corresponda, los cambios de código propios del proyecto.

## Estado del proyecto

<sub>Fase actual: investigación, diseño técnico y preparación de la implementación.</sub>

El modo para cuatro jugadores **todavía no está implementado ni disponible como versión jugable**. En este momento, el repositorio contiene documentación de planificación y diseño técnico. La compilación, la validación en ejecución y las pruebas de juego deberán completarse antes de considerar verificados los hitos de implementación.

El progreso se comunicará según la evidencia disponible: documentado, implementado, compilado, probado o publicado. Una función planificada no debe interpretarse como una función ya disponible.

## Objetivos de diseño

El diseño actual establece los siguientes objetivos fundamentales:

- **Cuatro jugadores locales:** ampliar el port existente de dos jugadores para admitir hasta cuatro personajes simultáneos.
- **Cámara híbrida:** mantener una vista compartida mientras los jugadores permanezcan suficientemente cerca, pasar a pantalla dividida cuando se separen y recuperar la vista compartida cuando vuelvan a reunirse.
- **Puntuación individual:** cada jugador tendrá su propia puntuación.
- **Vidas individuales:** cada jugador tendrá su propio contador de vidas.

Los umbrales de distancia de la cámara, la distribución de la pantalla dividida, la asignación de controles y otros detalles de implementación siguen sujetos a validación técnica.

## Alcance del proyecto

### Objetivo principal

Desarrollar una ampliación técnicamente sólida del port existente para ofrecer cooperativo local de cuatro jugadores.

### Posibilidades futuras

En el futuro podrían explorarse una adaptación para dispositivos móviles y una modalidad multijugador en línea. **No forman parte de los entregables actuales** ni son requisitos previos para completar el objetivo de cooperativo local.

## Enfoque técnico

El desarrollo seguirá un proceso incremental:

1. Auditar el port existente e identificar las limitaciones y suposiciones propias de su diseño para dos jugadores.
2. Establecer un modelo nativo de gestión de cuatro jugadores sin modificar prematuramente el estado heredado del juego.
3. Validar la entrada, la creación de personajes, la capacidad del planificador de tareas, la cámara, la interfaz y el estado individual de cada jugador.
4. Integrar los cambios en etapas pequeñas y verificables.
5. Comprobar el comportamiento mediante pruebas reproducibles antes de declarar completado cada hito.

El port existente constituye la base técnica. Conectar más mandos, por sí solo, no basta para crear nuevos personajes dentro del juego.

## Proyecto de origen

El trabajo toma como base técnica:

**[moshferatu/zombies-ate-my-neighbors-pc-port](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port)**

Se trata de un port no oficial para PC del juego original de 1993. Proporciona la implementación para PC y la funcionalidad existente para dos jugadores que Zombies Ate My Neighbors: Four Survivors pretende ampliar. Sus autores, reconocimientos y condiciones de licencia son independientes de este proyecto; véase [Créditos y reconocimientos](CREDITS.md).

## Contenido del repositorio

La documentación del proyecto se organiza en torno a:

- Auditorías técnicas del port de origen.
- Diseño y planificación de implementación del sistema de gestión de jugadores.
- Estrategia de pruebas y criterios de verificación.
- Preparación del entorno de desarrollo.
- Investigación de metodologías de desarrollo cooperativo y pruebas.

A medida que se incorpore código, su estado se indicará expresamente. La documentación de un diseño propuesto no demuestra que la función correspondiente ya exista en el juego.

## Requisitos y datos del juego

Este repositorio no contiene la ROM original, datos del juego, recursos protegidos por derechos de autor ni una versión jugable. Para compilar o ejecutar el port de PC podría ser necesaria una copia obtenida legalmente del juego original; consulta la documentación del proyecto de origen para conocer sus propios requisitos.

No se deben subir archivos ROM ni otros recursos protegidos por derechos de autor a este repositorio.

## Créditos

Zombies Ate My Neighbors: Four Survivors se apoya en el trabajo de los desarrolladores del juego original y de los responsables del port para PC. También consulta investigaciones y metodologías externas de desarrollo y pruebas.

Consulta **[CREDITS.md](CREDITS.md)** para conocer las atribuciones del proyecto, los reconocimientos heredados y las referencias de terceros.

## Licencia y código del proyecto de origen

El repositorio del port de PC utilizado como base no publica actualmente un archivo de licencia general y GitHub no informa una licencia para el repositorio completo. El componente LakeSnes incluido en ese repositorio tiene una licencia MIT independiente; dicha licencia no cubre el port en su totalidad.

No debe inferirse que la disponibilidad pública del port autoriza a reutilizar, modificar o redistribuir su código. Antes de incorporar código de origen o distribuir una versión derivada, el proyecto debe aclarar los derechos aplicables y obtener las autorizaciones necesarias. Este repositorio contiene actualmente solo documentación y planificación; no incluye código del juego copiado del port.

## Aviso legal

_Zombies Ate My Neighbors_ y todos los nombres, personajes, ilustraciones, música, datos del juego y marcas relacionados pertenecen a sus respectivos titulares de derechos. Zombies Ate My Neighbors: Four Survivors es un proyecto independiente, no oficial y desarrollado por aficionados. No está afiliado, respaldado ni patrocinado por LucasArts, Konami ni por los responsables del port de PC utilizado como base.

No se reclama titularidad alguna sobre el juego original ni sobre su propiedad intelectual.

## Contribuciones

Son bienvenidas las propuestas técnicas, los hallazgos reproducibles y las mejoras acotadas. Antes de contribuir con código, revisa los documentos de diseño e implementación pertinentes y procura que los cambios sean independientes y verificables.

Mientras el proyecto no incorpore una licencia propia, no debe suponerse que este repositorio concede permiso para reutilizar, redistribuir o sublicenciar sus materiales originales. Los componentes de terceros continúan sujetos a sus respectivas licencias.

---

<div align="center">

**Proyecto independiente de aficionados · Basado en el trabajo de los creadores originales y de los responsables del port de PC**

</div>
