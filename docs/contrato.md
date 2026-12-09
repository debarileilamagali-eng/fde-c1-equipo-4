# Contrato del backend

Contrato del backend que consume la tool del agente
conversacional de Faro AI.

Endpoint: POST /api/v1/cortes/consulta

Formato: application/json

La consulta es de solo lectura y utiliza exclusivamente
los datos de muestra proporcionados en el repositorio.

## Entrada

La API recibe la dirección del suministro eléctrico.

```json
{
  "calle": "San Martín",
  "numero": "1250",
  "localidad": "Santa Fe"
}
```

| Campo | Tipo | Obligatorio |
| --- | --- | --- |
| calle | string | Sí |
| numero | string | Sí |
| localidad | string | Sí |

Reglas:

- Los tres campos deben contener valores no vacíos.
- Normalizar mayúsculas, minúsculas, acentos y espacios.
- No seleccionar arbitrariamente una dirección cuando
  exista más de una coincidencia.
- No solicitar nombre, DNI ni teléfono del cliente.
- No modificar los datos originales.

## Salida

La API devuelve el resultado de la consulta y, cuando
corresponda, la información del corte activo.

Ejemplo ilustrativo de un corte con horario estimado:

```json
{
  "resultado": "corte_con_eta",
  "zona_id": "Z-014",
  "corte": {
    "corte_id": "M-001",
    "estado": "en_reparacion",
    "eta_restitucion": "2026-11-15T19:30:00-03:00",
    "actualizado_en": "2026-11-15T16:45:00-03:00"
  },
  "mensaje": "Existe un corte activo con horario estimado de restitución."
}
```

| Campo | Tipo | Descripción |
| --- | --- | --- |
| resultado | string | Resultado de la consulta. |
| zona_id | string o null | Zona eléctrica identificada. |
| corte | objeto o null | Información del corte activo identificado. |
| corte.corte_id | string | Identificador del corte. |
| corte.estado | string | Estado registrado en la fuente. |
| corte.eta_restitucion | string o null | Horario estimado vigente en formato ISO 8601. |
| corte.actualizado_en | string | Última actualización del registro. |
| mensaje | string | Descripción del resultado. |

La API no devuelve nombres, teléfonos ni otros datos
personales del titular del suministro.

## Estados

Los resultados funcionales se devuelven con HTTP 200.

| Resultado | Condición | Comportamiento |
| --- | --- | --- |
| corte_con_eta | Corte activo con estimación vigente. | Devuelve el horario registrado. |
| corte_sin_eta | Corte activo sin estimación. | Devuelve eta_restitucion en null. |
| eta_vencida | La estimación es anterior o igual al instante de referencia. | Devuelve eta_restitucion en null e informa que no existe una estimación vigente. |
| sin_corte_activo | Dirección identificada sin cortes activos en su zona. | Devuelve corte en null. |
| direccion_no_encontrada | No existe coincidencia en el padrón. | Informa que no pudo identificar el suministro. |
| direccion_ambigua | Existe más de un suministro coincidente. | Solicita mayor precisión sin seleccionar uno arbitrariamente. |
| corte_ambiguo | Existe más de un corte activo para la zona. | No selecciona un corte arbitrariamente. |

Ejemplo ilustrativo del camino donde falta el dato:

```json
{
  "resultado": "corte_sin_eta",
  "zona_id": "Z-015",
  "corte": {
    "corte_id": "M-002",
    "estado": "en_evaluacion",
    "eta_restitucion": null,
    "actualizado_en": "2026-11-15T16:30:00-03:00"
  },
  "mensaje": "Existe un corte activo, pero todavía no hay un horario estimado de restitución."
}
```

Reglas de negocio:

- Los cortes en_evaluacion y en_reparacion se consideran
  activos.
- Los cortes restituidos no se consideran activos.
- Una dirección desconocida no implica ausencia de corte.
- Nunca inventar ni calcular horarios de restitución.
- El horario estimado no constituye una garantía.
- Para evaluar la vigencia de las estimaciones se utiliza
  el instante de referencia de los datos:
  2026-11-15T17:00:00-03:00.
- No utilizar el reloj actual de la máquina.
- Los escenarios de día normal y corte masivo se consultan
  por separado. No se mezclan sus registros.
- Si no se identifica una zona, zona_id y corte son null.
- Si no se identifica un corte único, corte es null.

## Errores

Los errores técnicos se diferencian de los resultados
funcionales de la consulta.

| Código HTTP | Condición |
| --- | --- |
| 422 | Campos obligatorios faltantes o inválidos. |
| 500 | Error interno inesperado. |
| 503 | Fuente de datos no disponible o inválida. |

Ejemplo de error:

```json
{
  "error": "fuente_no_disponible",
  "mensaje": "No fue posible consultar la información."
}
```

Ante un error técnico, el agente no debe asumir que
el suministro funciona correctamente ni proporcionar
un horario estimado de restitución.

Los errores no deben exponer credenciales, rutas internas,
trazas de ejecución ni datos personales.