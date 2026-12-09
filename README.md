# POC - Energía del Litoral

Proyecto desarrollado por el equipo 4 (Four Solutions) para el módulo M2 de la capacitación de Field Engineer.

## Cómo correrlo

Requisitos: Python 3 y Git.

1. Desde la raíz del repositorio, copiar `.env.example` a `.env` si todavía no existe:

   ```bash
   cp .env.example .env
   ```

   `python-dotenv` lee ese archivo al iniciar el backend. `DATA_SCENARIO` admite
   `normal` y `masivo` y, si falta, se usa `masivo`. El valor del entorno del
   proceso tiene prioridad sobre `.env`. Un valor inválido impide el arranque.
   Configurá también `API_KEY` con una clave de caracteres ASCII imprimibles sin
   espacios (`0x21` a `0x7E`).
   Podés guardarla en `.env` o generar una para el entorno de la terminal sin
   mostrarla en pantalla. El entorno del proceso tiene prioridad.

   ```bash
   export API_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
   ```
2. Crear y activar el entorno virtual:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instalar las dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Levantar el backend:

   ```bash
   python -m uvicorn src.main:app --reload
   ```

5. Acceder a la documentación interactiva de la API:

   http://localhost:8000/docs

La consulta requiere el encabezado `X-API-Key`. Si la clave falta, está vacía,
contiene únicamente espacios o es incorrecta, devuelve HTTP 401. En local,
el servidor puede iniciar si `API_KEY` está ausente y todas las consultas devuelven
401. Configurar `API_KEY` con un valor vacío o inválido impide el arranque.
`GET /health` es público y comprueba la disponibilidad de los datos.

Para verificar ambas modalidades con el escenario normal, iniciar el servidor con:

```bash
DATA_SCENARIO=normal python -m uvicorn src.main:app --reload
```

En otra terminal, definí `API_KEY` con el mismo valor configurado en el servidor
para enviar el encabezado en los siguientes ejemplos:

```bash
curl -fsS http://localhost:8000/health

printf 'X-API-Key: %s\n' "$API_KEY" | curl -fsS http://localhost:8000/api/v1/cortes/consulta \
  -H 'Content-Type: application/json' \
  -H @- \
  -d '{"calle":"Las Acacias","numero":"4626","localidad":"Isla Morena"}'

printf 'X-API-Key: %s\n' "$API_KEY" | curl -fsS http://localhost:8000/api/v1/cortes/consulta \
  -H 'Content-Type: application/json' \
  -H @- \
  -d '{"nro_suministro":"1009897"}'
```

Ambas consultas devuelven `corte_con_eta` para `Z-028`, corte `N-0002`, con
ETA `2026-11-15T20:00:00-03:00`.

## Dónde va cada documento

- `AGENTS.md` y `CLAUDE.md`: objetivo, comandos, reglas del cliente y criterios de finalización.
- `docs/contrato.md`: contrato del backend para la futura tool del agente.
- `docs/plan-sprint.md`: slice, tareas y riesgos.
- `docs/decisiones.md`: decisiones del equipo.
- `docs/backlog.md`: funcionalidades fuera del alcance.
- `data/`: datos de muestra de SIGEC.
- `src/`: backend y lógica del POC.
- `tests/`: pruebas automatizadas del backend.
- `evals/`: simulaciones conversacionales y resultados.

## Cómo se despliega

1. En Railway, creá un servicio vacío. En **Settings → Source**, vinculá el repositorio
   de GitHub y seleccioná la rama que se publicará. Usá la raíz del repositorio como
   directorio de origen.
   Railpack detecta `requirements.txt` e incluye los CSV versionados de `data/`
   con el código. El backend lee los archivos desde esa carpeta en modo de solo lectura.
2. En **Variables** del servicio, configurá `API_KEY` como variable sellada con
   una clave de caracteres ASCII imprimibles sin espacios. Configurá
   `DATA_SCENARIO` como `normal` o `masivo`. Railway inyecta
   `RAILWAY_ENVIRONMENT_ID` y el backend exige que `API_KEY` se defina en el entorno
   del servicio para iniciar.
3. En **Settings → Deploy**, configurá **Healthcheck Path** con `/health`.
   Railway suministra `PORT` y Railpack lo expande en el comando definido en
   [railpack.json](railpack.json):

   ```bash
   python -m uvicorn src.main:app --host 0.0.0.0 --port $PORT
   ```

4. Cuando corresponda publicar, aplicá los cambios pendientes del servicio.
   Generá un dominio HTTPS en Railway y verificá que `GET /health` devuelva 200.
   Repetí las consultas de ejemplo con la URL del servicio y la clave de ese entorno.

## Qué es el POC

Energía del Litoral presenta dificultades para atender el volumen de consultas durante los cortes masivos de energía. El 70% de las llamadas durante estos eventos corresponde a consultas sobre la restitución del servicio.

El POC busca validar que un agente conversacional pueda obtener el estado de un corte y su horario estimado de restitución a partir de la dirección completa o del número de suministro, utilizando exclusivamente los datos de muestra de SIGEC.

Cuando la información no esté disponible, la solución deberá comunicarlo explícitamente, sin inventar datos.

## Arquitectura

Stack tecnológico:
- Python.
- FastAPI.
- Pydantic.
- Uvicorn para servir la API.
- python-dotenv para leer `.env`.
- CSV como fuente de datos de solo lectura.
- Pytest y HTTPX para pruebas automatizadas.
- Railway con Railpack para el despliegue.
- Faro AI para la capa conversacional.

Flujo previsto:

```mermaid
flowchart TD
    A[Agente conversacional Faro AI] --> B[Tool]
    B --> C[API FastAPI]
    C --> D[Reglas de negocio]
    D --> E[Datos de muestra SIGEC]
```

En HO1 se implementaron el backend local, las reglas de negocio, el acceso a los CSV y el endpoint de disponibilidad.

En HO2 se incorporó la autenticación y se preparó la configuración de Railway. El despliegue, la validación remota y la integración con Faro AI siguen pendientes.

## Pruebas del backend

Desde la raíz del repositorio, con el entorno virtual activo:

```bash
python -m pytest -q
```

Las 121 pruebas automatizadas cubren la autenticación, la carga y validación
de los CSV, el aislamiento de escenarios, la identificación por dirección y
número de suministro, la resolución de ambigüedades, la vigencia de las
estimaciones, la configuración, la disponibilidad y los errores HTTP.

## Colección de Postman

1. En Postman, elegí **Import** y seleccioná la [colección Energía del Litoral](postman/Energia-del-Litoral.postman_collection.json).
2. En **Variables**, dejá `base_url` en `http://localhost:8000` o ajustala a la URL
   del backend. Completá `api_key` solo para uso local en Postman, con el mismo
   valor que `API_KEY` en el servidor. La solicitud **Disponibilidad** es pública.
3. Ejecutá **Disponibilidad** con cualquiera de los escenarios. En el **Collection Runner**, seleccioná **Escenario normal** con `DATA_SCENARIO=normal` o **Escenario masivo** con `DATA_SCENARIO=masivo`, el valor predeterminado. Ejecutá una carpeta por vez y reiniciá el backend al cambiar de escenario.

Los scripts de cada solicitud comprueban el código HTTP y los campos esperados del contrato.

## Evaluaciones conversacionales

La evaluación del agente de Faro AI queda pendiente para HO2. Se realizarán al
menos 10 conversaciones simuladas, con casos esperados, de borde y adversariales.
Los resultados y las simulaciones exportadas se documentarán en [`evals/`](evals/README.md).

## Atajos tomados

- Utilizar datos de muestra en lugar de una integración real con SIGEC.
- Consultar los CSV en memoria, sin incorporar una base de datos adicional.
- Implementar un único endpoint funcional, `POST /api/v1/cortes/consulta`, con dos modalidades de identificación.
- Cargar únicamente el archivo de cortes seleccionado por el servidor mediante `DATA_SCENARIO`.
- Utilizar un instante de referencia fijo para evaluar la vigencia de las estimaciones.
- No desarrollar una interfaz propia ni integrar la telefonía del call center.

El detalle y la justificación de las decisiones se encuentran en `docs/decisiones.md`.

## Qué falta para producción

- Integración real con la réplica de solo lectura de SIGEC.
- Validación de seguridad y residencia de datos en Argentina.
- Validación de la autorización para el entorno real.
- Pruebas de rendimiento y concurrencia.
- Monitoreo, auditoría y gestión de incidentes.
- Integración con la operación del call center.
- Validación de los mecanismos de derivación a operadores.
- Validación de los criterios regulatorios.
- Medición del impacto sobre los indicadores de negocio durante un piloto con usuarios reales.

## Video de la demo

Pendiente de grabación.

Duración máxima: 3 minutos.
