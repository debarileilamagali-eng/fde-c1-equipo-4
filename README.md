# POC

Plantilla de la clase 1 de M2. Reemplaza cada indicación con lo de tu equipo. No dejes este texto en la entrega.

## Qué es el POC

En un párrafo: el caso de uso de tu cliente y qué resuelve el flujo principal, de punta a punta, sobre los datos de muestra.

Di también que la capa conversacional está en Faro AI, con sus guardrails, y que llama a una tool de tu backend. Si falta un dato, la respuesta lo dice. El POC no inventa datos del cliente.

## Setup y uso

Qué hace falta para correr el POC en otra máquina: dependencias, nombres de las variables de entorno (sin valores; están en `.env.example`) y los comandos para levantar el flujo. El stack lo elige el equipo.

## Arquitectura

Cómo se conectan las piezas de tu POC: datos de muestra (`data/`), backend y lógica (`src/`), capa conversacional en Faro AI y la tool hacia tu backend. Alcanza un diagrama breve o una lista de piezas y cómo se hablan.

## Resultados de la suite de evals

Resume la suite: al menos 10 conversaciones simuladas, cuántas cumplieron el criterio y cuántas no. Enlaza la tabla completa y las simulaciones exportadas en `evals/`.

## Atajos tomados

Qué simplificaste a propósito y por qué. Atajos aceptables: datos de muestra, interfaz mínima, infraestructura simple. Nunca aceptables: credenciales en el código y datos del cliente en servicios no aprobados. El detalle de cada decisión va en `decisiones.md`.

## Qué falta para producción

Qué habría que construir, endurecer o validar antes de usar esto con datos y usuarios reales.

## Video de la demo

Enlace al video de la demo. Duración máxima: 3 minutos.

[Enlace al video](https://)
