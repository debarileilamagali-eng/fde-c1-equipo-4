# POC - Energía del Litoral

Proyecto desarrollado por el equipo 4 (Four Solutions) para el módulo M2 de la capacitación de Field Engineer.

## Cómo correrlo

Requisitos: Python 3 y Git.

1. Copiar `.env.example` a `.env`.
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

6. Ejecutar las pruebas automatizadas:

   ```bash
   python -m pytest -v
   ```

Los comandos están sujetos a validación durante HO1.

## Dónde va cada documento

- `CLAUDE.md`: objetivo, comandos, reglas del cliente y criterios de finalización.
- `docs/contrato.md`: contrato del backend que consume la tool del agente.
- `docs/plan-sprint.md`: slice, tareas y riesgos.
- `docs/decisiones.md`: decisiones del equipo.
- `docs/backlog.md`: funcionalidades fuera del alcance.
- `data/`: datos de muestra de SIGEC.
- `src/`: backend y lógica del POC.
- `tests/`: pruebas automatizadas del backend.
- `evals/`: simulaciones conversacionales y resultados.

## Cómo se despliega

El backend se publicará en Railway durante HO2.

Una vez desplegado, se configurará la tool del agente conversacional de Faro AI para consumir la API.

Se validarán tanto el camino principal como el camino donde falta el dato.

Pendiente: documentar el procedimiento definitivo de despliegue y configuración.

## Qué es el POC

Energía del Litoral presenta dificultades para atender el volumen de consultas durante los cortes masivos de energía. El 70% de las llamadas durante estos eventos corresponde a consultas sobre la restitución del servicio.

El POC busca validar que un agente conversacional pueda obtener el estado de un corte y su horario estimado de restitución a partir de la dirección de un suministro, utilizando exclusivamente los datos de muestra de SIGEC.

Cuando la información no esté disponible, la solución deberá comunicarlo explícitamente, sin inventar datos.

## Arquitectura

Stack tecnológico:
- Python.
- FastAPI.
- Pydantic.
- CSV como fuente de datos de solo lectura.
- Pytest para pruebas automatizadas.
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

Durante HO1 se implementarán únicamente el backend, las reglas de negocio y el acceso a los datos.

La capa conversacional se incorporará durante HO2.

## Resultados de la suite de evals

Pendiente de ejecución.

Se realizarán al menos 10 conversaciones simuladas, incluyendo escenarios felices, de borde y adversariales.

Los resultados y las simulaciones exportadas se documentarán en `evals/`.

## Atajos tomados

- Utilizar datos de muestra en lugar de una integración real con SIGEC.
- Consultar los CSV en memoria, sin incorporar una base de datos adicional.
- Implementar un único endpoint funcional de consulta.
- Utilizar un instante de referencia fijo para evaluar la vigencia de las estimaciones.
- No desarrollar una interfaz propia ni integrar la telefonía del call center.

El detalle y la justificación de las decisiones se encuentran en `docs/decisiones.md`.

## Qué falta para producción

- Integración real con la réplica de solo lectura de SIGEC.
- Validación de seguridad y residencia de datos en Argentina.
- Autenticación y autorización adecuadas al entorno real.
- Pruebas de rendimiento y concurrencia.
- Monitoreo, auditoría y gestión de incidentes.
- Integración con la operación del call center.
- Validación de los mecanismos de derivación a operadores.
- Validación de los criterios regulatorios.
- Medición del impacto sobre los indicadores de negocio durante un piloto con usuarios reales.

## Video de la demo

Pendiente de grabación.

Duración máxima: 3 minutos.