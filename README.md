# POC

Plantilla del POC de M2. Completa lo que pide cada sección. El stack lo elige tu equipo.

## Cómo correrlo

1. Copia `.env.example` a `.env` y completa los valores en tu máquina. No subas `.env`.
2. Instala las dependencias con el comando que dejen en `CLAUDE.md`.
3. Levanta el proyecto con ese mismo archivo y carga los datos de `data/`.
4. Prueba el camino principal y el camino donde falta el dato.

## Dónde va cada documento

- `CLAUDE.md`: objetivo, comandos, reglas del cliente y cuándo una tarea está lista.
- `docs/contrato.md`: contrato del backend que consume la tool del agente.
- `docs/plan-sprint.md`: el slice, las tareas de HO1 a HO5 y los riesgos.
- `docs/decisiones.md`: decisiones del equipo. Cada integrante firma al menos una.
- `docs/backlog.md`: lo que quedó fuera del scope, quién lo pidió y por qué.
- `data/`: datos de muestra. Cada respuesta del POC sale de aquí.
- `src/`: backend y lógica del POC.
- `evals/`: simulaciones exportadas y la tabla de resultados.

## Cómo se despliega

1. Publica el backend en el entorno que eligió el equipo.
2. Configura la tool del agente para que apunte a ese backend.
3. Comprueba en el entorno desplegado el camino principal y el camino donde falta el dato.
4. No pongas secretos en el repositorio ni en los comandos que documentes.

## Qué es el POC

En un párrafo: el caso de uso de tu cliente y qué resuelve el flujo principal, de punta a punta, sobre los datos de muestra. La capa conversacional llama a una tool de tu backend. Si falta un dato, la respuesta lo dice. El POC no inventa datos del cliente.

## Arquitectura

Cómo se conectan los datos de muestra (`data/`), el backend (`src/`) y la tool del agente. Alcanza un diagrama breve o una lista de piezas y cómo se hablan.

## Resultados de la suite de evals

Resume la suite: al menos 10 conversaciones simuladas, cuántas cumplieron el criterio y cuántas no. Enlaza la tabla y las simulaciones en `evals/`.

## Atajos tomados

Qué simplificaste a propósito y por qué. Atajos aceptables: datos de muestra, interfaz mínima, infraestructura simple. Nunca aceptables: credenciales en el código y datos del cliente en servicios no aprobados. El detalle va en `docs/decisiones.md`.

## Qué falta para producción

Qué habría que construir, endurecer o validar antes de usar esto con datos y usuarios reales.

## Video de la demo

Enlace al video de la demo. Duración máxima: 3 minutos.

[Enlace al video](https://)
