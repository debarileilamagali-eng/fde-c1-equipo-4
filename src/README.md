# src

# Backend del POC

Backend de Energía del Litoral desarrollado en Python con FastAPI.

Su responsabilidad es consultar los datos de muestra de SIGEC y proporcionar información estructurada al agente conversacional de Faro AI.

## Estructura prevista

- `__init__.py`: inicialización del paquete Python.
- `main.py`: aplicación FastAPI y endpoints.
- `schemas.py`: modelos de entrada y salida, validaciones y estados de respuesta.
- `repository.py`: carga y consulta de los CSV.
- `service.py`: lógica de negocio para identificar suministros, zonas, cortes y estimaciones.
- `config.py`: configuración del backend y selección del escenario de datos.

## Flujo de consulta
1. Recibir la dirección del suministro.
2. Normalizar y validar los datos de entrada.
3. Identificar el suministro y su zona eléctrica.
4. Consultar los cortes activos de la zona.
5. Verificar la disponibilidad y vigencia de la estimación de restitución.
6. Devolver la respuesta según el contrato definido.

## Consideraciones
- Los CSV se consultan en modo de solo lectura.
- No se modifican los datos originales.
- No se inventa información faltante.
- No se incorporan credenciales ni secretos al código.
- La configuración se obtiene de variables de entorno.
- Las pruebas automatizadas se ubican en `tests/`.

## Documentación de referencia
- `docs/contrato.md`: contrato de la API.
- `docs/decisiones.md`: decisiones técnicas.
- `data/README.md`: estructura y reglas de los datos.
- `CLAUDE.md`: instrucciones de desarrollo y pruebas.