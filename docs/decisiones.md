# Decisiones

## 2026-12-09: Alcance del primer slice

- Decisión: implementar únicamente la consulta del estado de un corte y su horario estimado de restitución a partir de una dirección o de un número de suministro.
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

- Decisión: identificar la zona mediante dirección completa o número de suministro, conforme a D02–D04.
- Alternativas descartadas: identificar al cliente mediante nombre, teléfono, DNI o una búsqueda de texto libre.
- Por qué: ambas modalidades permiten relacionar la consulta con la zona eléctrica usando el padrón de muestra.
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

## D01 — Selección del escenario

- Decisión: leer `DATA_SCENARIO` del entorno del proceso, con prioridad sobre el archivo `.env` de la raíz. Admitir `normal` y `masivo`, usar `masivo` si falta en ambos orígenes e impedir el arranque ante cualquier otro valor.
- Alternativas descartadas: elegir el escenario desde la API o combinar los archivos de cortes.
- Por qué: cada archivo representa una fotografía operativa independiente.
- Quién: Leila De Bari.

## D02 — Normalización de direcciones

- Decisión: ignorar mayúsculas, minúsculas y acentos, quitar espacios sobrantes y colapsar espacios consecutivos. Conservar puntuación y orden de palabras y evaluar todas las coincidencias normalizadas.
- Alternativas descartadas: prioridad literal, alias, equivalencias de abreviaturas, correcciones automáticas y búsquedas aproximadas.
- Por qué: aplicar una comparación reproducible que preserve las diferencias del padrón.
- Quién: Leila De Bari.

## D03 — Modalidades de identificación

- Decisión: mantener un único `POST /api/v1/cortes/consulta` con dirección completa, número de suministro o ambas modalidades completas. Todos los campos son cadenas. El número de puerta acepta solo dígitos de cualquier longitud y conserva los ceros iniciales. El número de suministro se compara exactamente tras quitar espacios exteriores. Si ambas modalidades se contradicen, devolver `identificacion_inconsistente`.
- Alternativas descartadas: modalidades parciales, coerción de números JSON y un endpoint adicional.
- Por qué: el identificador permite consultar suministros que no se pueden localizar de manera inequívoca por dirección, incluidos los registros sin número de puerta.
- Quién: Leila De Bari.

## D04 — Resolución de ambigüedades

- Decisión: consultar una zona cuando todos los suministros coincidentes por dirección pertenecen a ella. Si abarcan zonas distintas, devolver `direccion_ambigua`. Distinguir `direccion_no_encontrada` de `suministro_no_encontrado`. Un suministro existente permite consultar directamente su zona. Excluir listas de candidatos y datos personales de la salida.
- Alternativas descartadas: elegir un suministro arbitrariamente, rechazar duplicados de una sola zona o implementar una derivación real en HO1.
- Por qué: la consulta se resuelve por zona. En una etapa posterior, el agente podrá pedir el número de suministro o, si no logra identificar la zona, ofrecer una derivación a un operador.
- Quién: Leila De Bari.

## D05 — Cortes y estimaciones

- Decisión: excluir los restituidos y aplicar `sin_corte_activo` o `corte_ambiguo` cuando haya cero o varios activos. Para un activo único, devolver `corte_con_eta` si la ETA es posterior a `2026-11-15T17:00:00-03:00`, `corte_sin_eta` si falta aunque el corte esté en reparación, y `eta_vencida` con ETA nula si es anterior o igual.
- Alternativas descartadas: seleccionar un corte arbitrariamente, usar el reloj del servidor, exponer ETA vencidas como vigentes o inferir horarios.
- Por qué: el resultado debe corresponder a la fotografía de los datos.
- Quién: Leila De Bari.

## D06 — Errores técnicos

- Decisión: usar el formato `error` y `mensaje`. Devolver HTTP 422 `entrada_invalida`, HTTP 500 `error_interno` o HTTP 503 `fuente_no_disponible`. Si la carga inicial de la fuente falla, mantener la capacidad de responder 503 sin datos parciales. Exponer `GET /health` con HTTP 200 si la fuente está lista y HTTP 503 si la carga falló. Usar mensajes públicos que excluyan entradas, trazas, rutas internas e información personal.
- Alternativas descartadas: servir una carga incompleta, devolver ausencia de corte ante un fallo de fuente o exponer errores internos.
- Por qué: el consumidor necesita distinguir un fallo técnico de un resultado funcional.
- Quién: Leila De Bari.

## D07 — Autenticación

- Decisión: ejecutar HO1 localmente sin autenticación. Antes de publicar en Railway en HO2, incorporar una API Key configurada por variable de entorno.
- Alternativas descartadas: incorporar autenticación en HO1 o publicar el backend sin API Key.
- Por qué: validar el contrato localmente y proteger el servicio al publicarlo.
- Quién: Leila De Bari.

## D08 — Autenticación mediante API Key

- Decisión: exigir el encabezado `X-API-Key` en `POST /api/v1/cortes/consulta`, tanto en local como en Railway. Comparar la clave con `secrets.compare_digest` antes de leer el cuerpo y devolver el mismo HTTP 401 cuando el encabezado falta o la clave no es válida.
- Alternativas descartadas: permitir consultas sin autenticación, enviar la clave como parámetro de URL o incorporar OAuth al POC.
- Por qué: protege la consulta con un mecanismo que la futura tool de Faro AI puede usar mediante un encabezado HTTP.
- Quién: Leila De Bari.

## D09 — Despliegue en Railway mediante Railpack

- Decisión: preparar un único servicio en Railway con origen en la raíz del repositorio de GitHub. Definir en `railpack.json` el arranque con Uvicorn en `0.0.0.0` y el puerto indicado por `PORT`. Incluir los CSV versionados de `data/` como fuente de solo lectura.
- Alternativas descartadas: mantener un Dockerfile propio, incorporar una base de datos o añadir servicios auxiliares.
- Por qué: Railpack usa las dependencias declaradas en `requirements.txt` y permite ejecutar el backend con los CSV del repositorio en un solo servicio.
- Quién: Leila De Bari.

## D10 — Configuración por entorno y gestión de credenciales

- Decisión: configurar `DATA_SCENARIO` y `API_KEY` mediante variables de entorno. En local, el entorno del proceso tiene prioridad sobre `.env`. En Railway, definir `API_KEY` como variable sellada del servicio. La clave configurada debe contener caracteres ASCII imprimibles sin espacios, con al menos un carácter. Un valor inválido impide el arranque en cualquier entorno. Railway también exige que la clave esté presente.
- Alternativas descartadas: guardar la clave en el código, versionar archivos con credenciales o fijar el escenario en la aplicación.
- Por qué: permite configurar cada entorno sin cambiar el código y mantiene la credencial fuera del repositorio.
- Quién: Leila De Bari.

## D11 — Endpoint público para healthchecks

- Decisión: mantener `GET /health` sin autenticación y usarlo como healthcheck de Railway. Responde HTTP 200 cuando los datos están listos y HTTP 503 si la fuente no está disponible. La respuesta usa mensajes públicos genéricos ante fallos.
- Alternativas descartadas: usar la consulta autenticada de cortes como healthcheck o comprobar únicamente que el proceso escucha en el puerto.
- Por qué: Railway puede comprobar la disponibilidad de la fuente sin enviar credenciales ni ejecutar una consulta de cortes.
- Quién: Leila De Bari.
