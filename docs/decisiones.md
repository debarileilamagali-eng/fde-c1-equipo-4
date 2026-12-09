# Decisiones

## 2026-12-09: Alcance del primer slice

- Decisión: implementar únicamente la consulta del estado de un corte y su horario estimado de restitución a partir de una dirección.
- Alternativas descartadas: implementar múltiples casos de uso, gestión de reclamos, facturación y notificaciones proactivas.
- Por qué: permite validar el problema principal del cliente mediante un flujo acotado y funcional, siguiendo la regla del uno.
- Quién: Leila De Bari.

## 2026-12-09: Stack tecnológico

- Decisión: utilizar Python y FastAPI para el backend, con Pytest para las pruebas automatizadas.
- Alternativas descartadas: Java con Spring Boot y JavaScript con Node.js.
- Por qué: permite desarrollar una API con poca configuración, validación de contratos y documentación automática mediante OpenAPI.
- Quién: Leila De Bari.

## 2026-12-09: Fuente de datos y persistencia

- Decisión: utilizar los CSV proporcionados como fuente de solo lectura, cargándolos en memoria.
- Alternativas descartadas: incorporar una base de datos relacional o simular una integración real con SIGEC.
- Por qué: el volumen de datos es reducido y el POC no requiere persistir ni modificar información. Se evita incorporar infraestructura innecesaria.
- Quién: Leila De Bari.

## 2026-12-09: Identificación del suministro

- Decisión: consultar mediante calle, número y localidad.
- Alternativas descartadas: identificar al cliente mediante nombre, teléfono, DNI o una búsqueda de texto libre.
- Por qué: la dirección permite relacionar el suministro con su zona eléctrica y consultar los cortes registrados sin solicitar información personal adicional.
- Quién: Leila De Bari.

## 2026-12-09: Tratamiento de información faltante

- Decisión: devolver estados explícitos cuando no exista una estimación de restitución vigente, la dirección sea desconocida o existan coincidencias ambiguas.
- Alternativas descartadas: inferir horarios, seleccionar coincidencias arbitrariamente o devolver respuestas genéricas.
- Por qué: el cliente requiere información confiable. El agente debe reconocer cuándo no dispone de información suficiente.
- Quién: Leila De Bari.

## 2026-12-09: Contrato de comunicación

- Decisión: utilizar un endpoint REST con método POST, entrada y salida JSON y estados funcionales
  explícitos.
- Alternativas descartadas: utilizar GET con la dirección en la URL o devolver únicamente respuestas en lenguaje natural.
- Por qué: facilita la integración con la tool del agente y evita incluir la dirección en la URL. Los estados estructurados permiten definir comportamientos conversacionales específicos para cada resultado.
- Quién: Leila De Bari.

## 2026-12-09: Referencia temporal de los datos

- Decisión: utilizar el instante de referencia documentado en data/README.md para evaluar la vigencia de los horarios de restitución.
- Alternativas descartadas: utilizar la fecha y hora actual de ejecución.
- Por qué: los CSV representan una fotografía histórica de la operación. Utilizar el reloj actual produciría resultados incorrectos y pruebas no reproducibles.
- Quién: Leila De Bari.