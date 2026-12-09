# AGENTS.md

## Objetivo del POC y alcance

El POC de Energía del Litoral busca validar la consulta del estado de un corte de energía y su horario estimado de restitución a partir de la dirección de un suministro.

El backend se implementará en Python con FastAPI y utilizará exclusivamente los CSV de la carpeta data/.

En HO1 se implementará el backend y se validará el camino principal y el camino donde falta el dato.

En etapas posteriores, la API será consumida por el agente conversacional de Faro AI.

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

Ejecutar pruebas:

```bash
python -m pytest -v
```

Documentación interactiva de la API:

http://localhost:8000/docs

Los comandos corresponden a la estructura prevista y deberán verificarse durante la implementación.

## Reglas del cliente y límites

- Utilizar los CSV originales como fuente de solo lectura.
- No modificar ni completar los datos proporcionados.
- Nunca inventar ni inferir horarios de restitución.
- No presentar una estimación como una garantía.
- No comunicar estimaciones vencidas como vigentes.
- Utilizar como referencia temporal el instante 2026-11-15T17:00:00-03:00.
- No utilizar el reloj actual para evaluar los CSV.
- No mezclar los escenarios de día normal y corte masivo.
- No seleccionar arbitrariamente suministros o cortes cuando existan coincidencias ambiguas.
- Una dirección desconocida no implica ausencia de corte.
- Respetar el contrato definido en docs/contrato.md.
- No devolver nombres, teléfonos ni datos personales innecesarios.
- No utilizar datos reales del cliente en el POC.
- No almacenar credenciales ni secretos en el código.
- Utilizar variables de entorno para la configuración.
- No implementar telefonía, call center, frontend, facturación, avisos automáticos ni integración real con SIGEC.
- No implementar la capa conversacional durante HO1.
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