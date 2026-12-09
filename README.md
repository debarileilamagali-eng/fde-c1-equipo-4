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

El servidor se ejecuta en local sin autenticación. La disponibilidad de los datos
se comprueba con `GET /health`.

Para verificar ambas modalidades con el escenario normal, iniciar el servidor con:

```bash
DATA_SCENARIO=normal python -m uvicorn src.main:app --reload
```

En otra terminal:

```bash
curl -fsS http://localhost:8000/health

curl -fsS http://localhost:8000/api/v1/cortes/consulta \
  -H 'Content-Type: application/json' \
  -d '{"calle":"Las Acacias","numero":"4626","localidad":"Isla Morena"}'

curl -fsS http://localhost:8000/api/v1/cortes/consulta \
  -H 'Content-Type: application/json' \
  -d '{"nro_suministro":"1009897"}'
```

Ambas consultas devuelven `corte_con_eta` para `Z-028`, corte `N-0002`, con
ETA `2026-11-15T20:00:00-03:00`.

## Dónde va cada documento

- `AGENTS.md` y `CLAUDE.md`: objetivo, comandos, reglas del cliente y criterios de finalización.
- `docs/contrato.md`: contrato del backend que consume la tool del agente.
- `docs/plan-sprint.md`: slice, tareas y riesgos.
- `docs/decisiones.md`: decisiones del equipo.
- `docs/backlog.md`: funcionalidades fuera del alcance.
- `data/`: datos de muestra de SIGEC.
- `src/`: backend y lógica del POC.
- `tests/`: pruebas automatizadas del backend.
- `evals/`: simulaciones conversacionales y resultados.

## Cómo se despliega

Durante HO2 se incorporará autenticación mediante API Key configurada por variable de entorno antes de publicar el backend en Railway.

Una vez desplegado, se configurará la tool del agente conversacional de Faro AI para consumir la API.

Se validarán tanto el camino principal como el camino donde falta el dato.

Pendiente: documentar el procedimiento definitivo de despliegue y configuración.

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
- Railway para el despliegue.
- Faro AI para la capa conversacional.

Flujo previsto:

```mermaid
flowchart TD
    A[Agente conversacional Faro AI] --> B[Tool]
    B --> C[API FastAPI]
    C --> D[Reglas de negocio]
    D --> E[Datos de muestra SIGEC]
```

HO1 incluye el backend local, las reglas de negocio, el acceso a datos y la comprobación técnica de disponibilidad.

La capa conversacional se incorporará durante HO2.

## Pruebas del backend

Desde la raíz del repositorio, con el entorno virtual activo:

```bash
python -m pytest -q
```

Las 78 pruebas automatizadas pasan correctamente. Cubren la carga y validación
de los CSV, el aislamiento de escenarios, la identificación por dirección y
número de suministro, la resolución de ambigüedades, la vigencia de las
estimaciones, la configuración, la disponibilidad y los errores HTTP.

## Colección de Postman

1. En Postman, elegí **Import** y seleccioná la [colección Energía del Litoral](postman/Energia-del-Litoral.postman_collection.json).
2. En **Variables**, dejá `base_url` en `http://localhost:8000` o ajustala a la URL del backend.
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
- API Key antes del despliegue de HO2 y validación de la autorización para el entorno real.
- Pruebas de rendimiento y concurrencia.
- Monitoreo, auditoría y gestión de incidentes.
- Integración con la operación del call center.
- Validación de los mecanismos de derivación a operadores.
- Validación de los criterios regulatorios.
- Medición del impacto sobre los indicadores de negocio durante un piloto con usuarios reales.

## Video de la demo

Pendiente de grabación.

Duración máxima: 3 minutos.
