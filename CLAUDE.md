# CLAUDE.md

## Objetivo del POC y alcance

El POC de Energía del Litoral busca validar la consulta del estado de un corte de energía y su horario estimado de restitución a partir de la dirección completa o del número de suministro.

El backend está implementado en Python con FastAPI y utiliza exclusivamente los CSV de la carpeta `data/`.

En HO1 se implementó y validó el backend local. En HO2 se incorporó la autenticación y se preparó la configuración para Railway. El despliegue, la validación remota y la integración con Faro AI están pendientes.

Documentación de referencia:

- docs/plan-sprint.md: alcance y planificación.
- docs/contrato.md: contrato de la API.
- docs/decisiones.md: decisiones técnicas.
- docs/backlog.md: funcionalidades fuera del alcance.
- data/README.md: estructura y reglas de los datos.

No implementar funcionalidades fuera del alcance sin aprobación explícita.

## Comandos para correr y probar

Stack: Python, FastAPI, Pydantic y Pytest.

Crear el entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instalar dependencias:

```bash
python -m pip install -r requirements.txt
```

Levantar el backend:

```bash
python -m uvicorn src.main:app --reload
```

Para probar consultas, configurá `API_KEY` en el entorno del proceso o en `.env` y enviá su valor en `X-API-Key`. El entorno del proceso tiene prioridad.

Ejecutar pruebas:

```bash
python -m pytest -v
```

Documentación interactiva de la API:

http://localhost:8000/docs

`GET /health` es público e informa si se cargó correctamente la fuente de datos.

La configuración de Railway usa `railpack.json` para el arranque con Uvicorn en `0.0.0.0` y el puerto `PORT`. Configurá `/health` como healthcheck del servicio siguiendo el [README](README.md#cómo-se-despliega).

## Reglas del cliente y límites

- Utilizar los CSV originales como fuente de solo lectura.
- No modificar ni completar los datos proporcionados.
- Nunca inventar ni inferir horarios de restitución.
- No presentar una estimación como una garantía.
- No comunicar estimaciones vencidas como vigentes.
- Utilizar como referencia temporal el instante 2026-11-15T17:00:00-03:00.
- No utilizar el reloj actual para evaluar los CSV.
- Seleccionar el escenario en el servidor con `DATA_SCENARIO`: `normal` o `masivo` (predeterminado si está ausente). Las variables del proceso tienen prioridad sobre `.env`. Un valor inválido impide el arranque. Consultar un solo escenario por vez.
- Identificar la zona mediante una dirección completa o el número de suministro. Si se envían ambos, verificar que correspondan al mismo suministro.
- Comparar todas las coincidencias de dirección normalizada sin alias ni prioridad literal. Si coinciden en zona, continuar la consulta. Si abarcan distintas zonas, devolver `direccion_ambigua`. Si la zona tiene varios cortes activos, devolver `corte_ambiguo`.
- Una dirección desconocida no implica ausencia de corte.
- Respetar el contrato definido en docs/contrato.md.
- Devolver HTTP 503 ante una fuente ausente, ilegible o inválida, incluso si falla la carga inicial. `GET /health` responde HTTP 200 cuando los datos están listos y HTTP 503 cuando la fuente no está disponible. Los errores públicos usan únicamente `error` y `mensaje`.
- Mantener fuera de la respuesta las listas de candidatos, titulares, teléfonos y otros datos personales.
- No utilizar datos reales del cliente en el POC.
- No almacenar credenciales ni secretos en el código.
- Utilizar variables de entorno para la configuración.
- No implementar telefonía, call center, frontend, facturación, avisos automáticos ni integración real con SIGEC.
- Exigir `X-API-Key` para todas las consultas. Una `API_KEY` configurada debe contener al menos un carácter ASCII imprimible sin espacios. Un formato inválido impide el arranque. Si la variable falta, las consultas locales devuelven HTTP 401 y Railway impide el arranque.
- Mantener la implementación simple, sin incorporar infraestructura o dependencias innecesarias.

## Cuándo una tarea está lista

Una tarea se considera terminada cuando:

- Cumple el alcance y el contrato acordados.
- El camino principal funciona correctamente.
- El camino donde falta el dato funciona correctamente.
- Los casos de error y ambigüedad están contemplados.
- Las pruebas automatizadas pasan.
- Las respuestas pueden verificarse contra los CSV.
- No se modificaron los datos originales.
- No se incorporaron secretos ni datos personales reales.
- La documentación refleja el comportamiento implementado.

Flujo de trabajo con el agente de código:

1. Explorar el contexto sin modificar archivos.
2. Proponer un plan y esperar aprobación.
3. Implementar mediante cambios pequeños y verificables.
4. Ejecutar pruebas y revisar los resultados.
5. Registrar las decisiones y actualizar la documentación.

No realizar commits ni push sin aprobación explícita.
