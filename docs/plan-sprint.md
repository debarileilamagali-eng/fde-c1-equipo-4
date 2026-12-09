# Plan del sprint

## Slice, la regla del uno

- **Usuario:** cliente de Energía del Litoral.
- **Intención:** saber cuándo se restablecerá el suministro eléctrico en su domicilio.
- **Camino principal:** identificar la zona eléctrica por dirección completa o número de suministro, consultar el corte activo y obtener la estimación de restitución vigente.
- **Camino donde falta el dato:** identificar un corte activo que no cuenta con una estimación de restitución e informar que el dato no está disponible.
- **Fuente:** datos de muestra de SIGEC proporcionados en la carpeta data/ del repositorio.
- **Resultado observable:** obtener una respuesta consistente con los datos de origen, sin inventar información, mediante una API que pueda ser consumida por el agente conversacional.

## Tareas por sesión

- **HO1.** Backend local implementado y validado. **Responsable:** Leila De Bari.

- **HO2. En curso.** **Responsable:** a definir por el equipo.
  - [x] Implementar la autenticación mediante `X-API-Key` con configuración por variable de entorno.
  - [x] Preparar la configuración de Railway mediante Railpack y documentar el healthcheck público.
  - [x] Actualizar la colección de Postman con la variable `api_key`.
  - [x] Validar localmente el backend autenticado con 121 pruebas automatizadas.
  - [ ] Desplegar el backend en Railway.
  - [ ] Validar el backend desplegado, incluidos el healthcheck y las consultas autenticadas.
  - [ ] Configurar la tool y el agente de Faro AI, incluidos los guardrails.
  - [ ] Validar la integración y registrar las evaluaciones conversacionales en [`evals/`](../evals/README.md).

- **HO3. Tarea:** pendiente de definición - **Responsable:** pendiente.

- **HO4. Tarea:** pendiente de definición - **Responsable:** pendiente.

- **HO5. Tarea:** pendiente de definición - **Responsable:** pendiente.

## Riesgos y atajos previstos

| Riesgo | Atajo o mitigación prevista |
| --- | --- |
| No disponer de acceso a SIGEC real. | Utilizar los CSV proporcionados como fuente de datos de solo lectura. |
| Direcciones ambiguas o inconsistentes. | Normalizar la dirección y resolver por zona. El futuro agente podrá solicitar el número de suministro si la dirección es ambigua, desconocida o carece de número de puerta. |
| Horarios de restitución faltantes o vencidos. | Informar que no existe una estimación vigente, sin generar horarios alternativos. |
| Complejidad innecesaria en la implementación. | Utilizar FastAPI y consultar los CSV en memoria, sin incorporar una base de datos adicional. |
| Carga inicial incompleta o inválida. | Validar el padrón y el escenario juntos. Responder HTTP 503 ante una fuente inválida sin servir datos parciales. |
| Problemas de despliegue o conectividad. | Validar primero el backend en local antes de publicarlo en Railway. |
| Ampliación del alcance del POC. | Mantener el foco en la consulta del estado del corte y su estimación de restitución. |
