# Decisiones

Registro de decisiones del POC: qué eligieron, qué descartaron y por qué. Cada atajo aceptable (datos de muestra, interfaz mínima, infraestructura simple) entra aquí. Una credencial en el código o datos del cliente en un servicio no aprobado no son un atajo: no se hacen.

Cada integrante necesita al menos una entrada propia, con su nombre en «Quién», para el informe individual.

Formato de cada entrada:

```
## AAAA-MM-DD: título corto de la decisión

- Decisión: qué elegiste.
- Alternativas descartadas: qué otras opciones consideraste.
- Por qué: el motivo, en una o dos frases.
- Quién: tu nombre.
```

Ejemplo de formato. Bórralo y reemplázalo por decisiones reales del equipo. No es un caso de uso.

```
## 2026-03-01: Leer la configuración desde variables de entorno

- Decisión: los secretos se leen de variables de entorno. El repositorio solo guarda .env.example, sin valores.
- Alternativas descartadas: dejar una clave de prueba escrita en el código para ir más rápido en la demo.
- Por qué: una credencial en el código se copia con el repositorio.
- Quién: reemplaza este ejemplo por tu nombre y tu decisión.
```
