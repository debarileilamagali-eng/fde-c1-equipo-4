# Plan del sprint

## Slice, la regla del uno

- **Usuario:** cliente de Energía del Litoral.
- **Intención:** saber cuándo se restablecerá el suministro eléctrico en su domicilio.
- **Camino principal:** identificar el suministro a partir de la dirección, consultar el estado del corte asociado a su zona eléctrica y obtener el horario estimado de restitución.
- **Camino donde falta el dato:** identificar un corte activo que no cuenta con una estimación de restitución e informar que el dato no está disponible.
- **Fuente:** datos de muestra de SIGEC proporcionados en la carpeta data/ del repositorio.
- **Resultado observable:** obtener una respuesta consistente con los datos de origen, sin inventar información, mediante una API que pueda ser consumida por el agente conversacional.

## Tareas por sesión

- **HO1. Tarea:** definir el contrato e implementar el backend en Python con FastAPI, utilizando los CSV proporcionados. Validar el camino principal y el camino donde falta el dato - **Responsable:** Leila De Bari.

- **HO2. Tarea:** desplegar el backend en Railway, conectar la API al agente conversacional de Faro AI y configurar los guardrails - **Responsable:** a definir por el equipo.

- **HO3. Tarea:** pendiente de definición - **Responsable:** pendiente.

- **HO4. Tarea:** pendiente de definición - **Responsable:** pendiente.

- **HO5. Tarea:** pendiente de definición - **Responsable:** pendiente.

## Riesgos y atajos previstos

| Riesgo | Atajo o mitigación prevista |
| --- | --- |
| No disponer de acceso a SIGEC real. | Utilizar los CSV proporcionados como fuente de datos de solo lectura. |
| Direcciones ambiguas o inconsistentes. | Normalizar los datos y solicitar mayor precisión cuando no se pueda identificar el suministro. |
| Horarios de restitución faltantes o vencidos. | Informar que no existe una estimación vigente, sin generar horarios alternativos. |
| Complejidad innecesaria en la implementación. | Utilizar FastAPI y consultar los CSV en memoria, sin incorporar una base de datos adicional. |
| Problemas de despliegue o conectividad. | Validar primero el backend en local antes de publicarlo en Railway. |
| Ampliación del alcance del POC. | Mantener el foco en la consulta del estado del corte y su estimación de restitución. |