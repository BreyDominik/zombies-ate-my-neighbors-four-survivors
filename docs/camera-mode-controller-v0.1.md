# Camera Mode Controller v0.1

**Estado:** implementación aislada propuesta en PR #15; pendiente de CI y revisión.  
**Alcance:** máquina de estados Shared/Split con histéresis y confirmación temporal.

## Contrato

El módulo recibe una métrica `fit_metric` que deberá producir un futuro Camera Fit Solver. Un valor mayor representa un encuadre compartido menos viable. El controlador no calcula distancias ni posiciones y no conoce resolución, mapa o renderizador.

La configuración la aporta el integrador:
- umbral de entrada en Split;
- umbral de retorno a Shared, estrictamente menor;
- cantidad de frames consecutivos para confirmar cada transición.

No hay distancias, umbrales ni duraciones fijados en el módulo. Así se evita inventar parámetros antes de medir el juego real.

## Comportamiento

- En Shared, la métrica debe superar el umbral de entrada durante la cantidad configurada de frames consecutivos.
- En Split, debe caer por debajo del umbral de retorno durante la cantidad configurada de frames consecutivos.
- Si la condición deja de cumplirse, el contador se reinicia.
- Los valores exactamente iguales a los umbrales no provocan transición.
- Configuración, métricas y argumentos inválidos se rechazan.

## Pruebas

Seis pruebas cubren confirmación de entrada/salida, histéresis, interrupción de la condición, validación de configuración, métricas no finitas/negativas y estabilidad en los límites.

## No implementado

No calcula el rectángulo de jugadores, no agrupa jugadores, no decide entre dos o cuatro viewports, no calcula objetivos/zoom, no renderiza y no integra con el port. Es únicamente el controlador de modo.

La selección de distribución, los valores de configuración y el tratamiento de jugadores Out/Disconnected siguen pendientes de decisiones y pruebas en el renderizador real.
