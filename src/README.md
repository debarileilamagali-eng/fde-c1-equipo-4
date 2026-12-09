# src

# Backend del POC

Backend de Energía del Litoral implementado en Python con FastAPI.

Consulta los datos de muestra de SIGEC y devuelve información estructurada para la futura integración con el agente conversacional de Faro AI.

## Estructura

- `__init__.py`: inicialización del paquete Python.
- `main.py`: aplicación FastAPI, carga inicial, autenticación de la consulta, disponibilidad mediante `GET /health` y errores públicos.
- `schemas.py`: modelos de entrada y salida, validaciones y estados de respuesta.
- `repository.py`: lectura y validación de los CSV e índices en memoria por dirección, número de suministro y zona.
- `service.py`: resolución de la zona y clasificación de los cortes y las estimaciones.
- `config.py`: configuración del backend y selección del escenario de datos.

## Flujo de consulta
1. Verificar `X-API-Key` antes de procesar el cuerpo.
2. Validar la dirección completa, el número de suministro o ambas modalidades completas.
3. Normalizar la dirección y buscar todas sus coincidencias, o buscar el número de suministro exacto sin espacios exteriores.
4. Identificar una zona inequívoca. Si llegan ambas modalidades, comprobar que la dirección corresponda al suministro encontrado.
5. Consultar los cortes activos de esa zona en el escenario configurado.
6. Clasificar la ETA del único corte activo con la referencia fija.
7. Devolver la respuesta según el contrato definido.

## Consideraciones
- Los CSV se consultan en modo de solo lectura.
- No se modifican los datos originales.
- No se inventa información faltante.
- No se incorporan credenciales ni secretos al código.
- `DATA_SCENARIO` se lee del entorno del proceso o de `.env` en la raíz mediante `python-dotenv`. El proceso tiene prioridad. Admite `normal` y `masivo` y, si está ausente en ambos orígenes, se usa `masivo`. Un valor inválido impide el arranque.
- Si falla la carga inicial de la fuente, las consultas autenticadas con una entrada válida y `GET /health` reciben HTTP 503 y se descarta cualquier carga parcial. Con la fuente lista, `GET /health` devuelve HTTP 200. Es público y es el endpoint previsto para el healthcheck de Railway. Los errores públicos se devuelven como `error` y `mensaje`.
- `POST /api/v1/cortes/consulta` requiere `X-API-Key`. La variable `API_KEY` admite uno o más caracteres ASCII imprimibles sin espacios. Un valor configurado vacío o inválido impide el arranque. Si la variable falta, el backend local puede iniciar con todas las consultas bloqueadas por HTTP 401. En Railway, la variable debe estar definida en el entorno del servicio.
- Las pruebas automatizadas se ubican en `tests/`.

## Documentación de referencia
- `docs/contrato.md`: contrato de la API.
- `docs/decisiones.md`: decisiones técnicas.
- `data/README.md`: estructura y reglas de los datos.
- `AGENTS.md` y `CLAUDE.md`: instrucciones de desarrollo y pruebas.
