# Contrato del backend

Contrato del backend que consume la tool del agente conversacional de Faro AI.

**Endpoint** `POST /api/v1/cortes/consulta`

**Formato** `application/json`

La consulta es de solo lectura. Utiliza el padrón común de zonas y suministros y el
archivo de cortes del escenario configurado en el servidor mediante `DATA_SCENARIO`.
El valor se lee primero del entorno del proceso y luego de `.env` en la raíz del
repositorio. Los valores admitidos son `normal` y `masivo`. Si falta en ambos
orígenes, se usa `masivo`. Cualquier otro valor impide el arranque por un error
de configuración.
El consumidor no puede seleccionar el escenario y los archivos de cortes se consultan
por separado.

## Autenticación

La consulta requiere el encabezado `X-API-Key`, tanto en local como en Railway.
La clave se configura mediante `API_KEY` y debe contener uno o más caracteres
ASCII imprimibles sin espacios (`0x21` a `0x7E`). Una clave configurada vacía o
con otro formato impide el arranque en cualquier entorno. En local, el entorno
del proceso tiene prioridad sobre `.env`. Si la variable está ausente, el backend
local puede iniciar y todas las consultas devuelven HTTP 401. En Railway,
`API_KEY` debe estar definida en el entorno del servicio para iniciar.

La autenticación se verifica antes de leer y validar el cuerpo. Una clave ausente,
vacía, compuesta solo por espacios o incorrecta devuelve HTTP 401 con esta respuesta.

```json
{
  "error": "no_autorizado",
  "mensaje": "Credenciales no válidas."
}
```

## Disponibilidad

`GET /health` es público y devuelve HTTP 200 con `{"status":"ok"}` cuando la aplicación está
operativa y los datos del escenario se cargaron y validaron por completo. Si la
fuente está ausente, es ilegible o inválida, devuelve HTTP 503 con
`error: fuente_no_disponible` y el mismo mensaje genérico de las consultas.
La respuesta omite rutas internas, información personal, credenciales y detalles
de excepciones.

## Entrada

La consulta admite la dirección completa, el número de suministro o ambas
modalidades completas.

Por dirección:

```json
{
  "calle": "Las Acacias",
  "numero": "4626",
  "localidad": "Isla Morena"
}
```

Por número de suministro:

```json
{
  "nro_suministro": "1009897"
}
```

Las dos modalidades juntas:

```json
{
  "calle": "Las Acacias",
  "numero": "4626",
  "localidad": "Isla Morena",
  "nro_suministro": "1009897"
}
```

| Campo | Tipo | Obligatorio |
| --- | --- | --- |
| `calle` | string | Si se envía algún campo de dirección |
| `numero` | string | Si se envía algún campo de dirección |
| `localidad` | string | Si se envía algún campo de dirección |
| `nro_suministro` | string | Si se omite la dirección |

- Se requiere al menos una modalidad completa. Los campos presentes deben ser
  cadenas no vacías después de quitar espacios exteriores. Un valor JSON numérico
  o `null`, una dirección parcial incluso si se envía el suministro, y los campos
  fuera del esquema se consideran entrada inválida.
- Al comparar direcciones se ignoran mayúsculas, minúsculas y acentos, se quitan
  espacios exteriores y se colapsan espacios consecutivos. Se conserva la
  puntuación y el orden de las palabras. Se consideran todas las coincidencias
  normalizadas, sin priorizar grafías literales ni utilizar alias, equivalencias
  de abreviaturas, correcciones automáticas o búsquedas aproximadas.
- `numero` debe contener solo dígitos del 0 al 9, sin límite específico de
  longitud. Se conservan los ceros iniciales.
- `nro_suministro` se compara como cadena exacta, quitando únicamente espacios
  exteriores. Se conservan los ceros iniciales y los espacios interiores.
- Si llegan ambas modalidades, se busca el identificador y se comprueba que la
  dirección normalizada coincida con la del suministro encontrado. La coincidencia
  se verifica a nivel de suministro, incluso cuando dos direcciones distintas
  pertenecen a la misma zona. Si la dirección coincide, el identificador resuelve
  la zona aunque la dirección sola sea ambigua.

## Salida

La respuesta informa el resultado y, cuando corresponde, los datos del corte activo.

Con el ejemplo de entrada anterior y `DATA_SCENARIO=normal`, el suministro
`1009897` pertenece a `Z-028` y el corte activo es `N-0002`.
[Véase el suministro](../data/suministros.csv#L4) y [el corte](../data/cortes_dia_normal.csv#L3).

```json
{
  "resultado": "corte_con_eta",
  "zona_id": "Z-028",
  "corte": {
    "corte_id": "N-0002",
    "estado": "en_reparacion",
    "eta_restitucion": "2026-11-15T20:00:00-03:00",
    "actualizado_en": "2026-11-15T16:09:00-03:00"
  },
  "mensaje": "Existe un corte activo con horario estimado de restitución."
}
```

| Campo | Tipo | Descripción |
| --- | --- | --- |
| `resultado` | string | Resultado funcional de la consulta. |
| `zona_id` | string o null | Zona eléctrica identificada. |
| `corte` | objeto o null | Corte activo único de la zona. |
| `corte.corte_id` | string | Identificador del corte. |
| `corte.estado` | string | Estado activo registrado en la fuente. |
| `corte.eta_restitucion` | string o null | ETA vigente en ISO 8601 con desplazamiento horario, o `null`. |
| `corte.actualizado_en` | string | Última actualización del registro en ISO 8601 con desplazamiento horario. |
| `mensaje` | string | Descripción del resultado. |

Todas las respuestas funcionales incluyen los cuatro campos de primer nivel.
La API no devuelve números de suministro, direcciones, listas de candidatos,
titulares, teléfonos ni otros datos personales.

## Estados

Los resultados funcionales se devuelven con HTTP 200.

| Resultado | Condición | Zona y corte |
| --- | --- | --- |
| `corte_con_eta` | Hay un corte activo único con ETA posterior a la referencia. | Zona y corte informados, con la ETA registrada. |
| `corte_sin_eta` | Hay un corte activo único sin ETA, en evaluación o en reparación. | Zona y corte informados, con ETA `null`. |
| `eta_vencida` | La ETA del único corte activo es anterior o igual a la referencia. | Zona y corte informados, con ETA `null`. |
| `sin_corte_activo` | La zona identificada carece de cortes activos. | Zona informada y corte `null`. |
| `direccion_no_encontrada` | La consulta por dirección sola no coincide con el padrón. | Zona y corte `null`. |
| `direccion_ambigua` | La dirección sola coincide con suministros de distintas zonas. | Zona y corte `null`. |
| `suministro_no_encontrado` | El número de suministro informado no existe, incluso si se envió junto con una dirección válida. | Zona y corte `null`. |
| `identificacion_inconsistente` | Se envían ambas modalidades y la dirección no coincide con la del suministro encontrado. | Zona y corte `null`. |
| `corte_ambiguo` | Hay más de un corte activo en la zona identificada. | Zona informada y corte `null`. |

Con `{"nro_suministro":"1000605"}` y `DATA_SCENARIO=normal`, el suministro
pertenece a `Z-018`. [Véase el suministro](../data/suministros.csv#L2) y
[el corte](../data/cortes_dia_normal.csv#L2).

```json
{
  "resultado": "corte_sin_eta",
  "zona_id": "Z-018",
  "corte": {
    "corte_id": "N-0001",
    "estado": "en_evaluacion",
    "eta_restitucion": null,
    "actualizado_en": "2026-11-15T16:25:00-03:00"
  },
  "mensaje": "Existe un corte activo, pero todavía no hay un horario estimado de restitución."
}
```

Reglas de negocio:

- Una dirección con uno o más suministros en una misma zona permite consultar esa
  zona. Un número de suministro existente permite consultar directamente su zona,
  incluso si su registro carece de número de puerta.
- El futuro agente conversacional podrá solicitar el número de suministro como
  alternativa ante una dirección ambigua, desconocida o sin número de puerta.
  Si sigue sin identificar la zona, podrá ofrecer una derivación a un operador.
  La conversación y la derivación real están fuera de HO1.
- Son activos los cortes en `en_evaluacion` y `en_reparacion`. Se excluyen los
  cortes `restituido` antes de contar los activos o evaluar su ETA.
- La referencia para clasificar ETA es `2026-11-15T17:00:00-03:00`. La
  estimación se consulta en el CSV, no se calcula y no constituye una garantía.
- La falta de identificación de una zona o la imposibilidad de consultar una
  fuente no permite concluir que el suministro esté funcionando.

### Casos verificables por número de suministro

Las direcciones en la columna de entrada se expresan como `calle / numero / localidad`.
Los identificadores de suministro son referencias de prueba del padrón, no campos
de respuesta.

| Entrada | Escenario | Referencia en el padrón | Resultado esperado |
| --- | --- | --- | --- |
| `nro_suministro: " 1009897 "` | Normal / masivo | [1009897, Z-028](../data/suministros.csv#L4) | Normal `corte_con_eta` con `N-0002`; masivo `sin_corte_activo`. |
| `nro_suministro: "1000605"` | Normal / masivo | [1000605, Z-018](../data/suministros.csv#L2) | Normal `corte_sin_eta` con `N-0001`; masivo `sin_corte_activo`, porque `M-0022` está restituido. |
| `nro_suministro: "1547560"` | Normal / masivo | [1547560, Z-013, puerta vacía](../data/suministros.csv#L185) | `eta_vencida` con ETA `null`, corte `N-0004` en normal y `M-0017` en masivo. |
| `nro_suministro: "01009897"` | Ambos | El ID exacto no existe; [1009897 sí existe](../data/suministros.csv#L4). | `suministro_no_encontrado`. |
| `nro_suministro: "1009897"` y `"  LAS  ACACIAS " / "4626" / "isla morena"` | Normal | [1009897, Z-028](../data/suministros.csv#L4) | `corte_con_eta` con `N-0002`. Ambas modalidades coinciden. |
| `nro_suministro: "1180262"` y `"Las Acacias" / "4626" / "Isla Morena"` | Normal | [1180262, puerta 538, Z-028](../data/suministros.csv#L62) y [1009897, puerta 4626, Z-028](../data/suministros.csv#L4) | `identificacion_inconsistente` aunque ambos suministros pertenezcan a la misma zona. |
| `nro_suministro: "01009897"` y `"Las Acacias" / "4626" / "Isla Morena"` | Normal | [La dirección existe para 1009897](../data/suministros.csv#L4). | `suministro_no_encontrado`. |
| `nro_suministro: "8239259"` y `"Las Acacias" / "1370" / "Isla Morena"` | Normal | [8239259, Z-028](../data/suministros.csv#L2420) y [6362381, Z-030](../data/suministros.csv#L1810) | `corte_con_eta` con `N-0002` en `Z-028`. La misma dirección sola da `direccion_ambigua`. |
| `"Rivadavia" / "751" / "Villa Cumbrera"` | Masivo | [2582267, Z-007](../data/suministros.csv#L548) y [4622316, Z-007](../data/suministros.csv#L1198) | `corte_con_eta` con `M-0015`. Los dos suministros coinciden en zona. |
| `nro_suministro: 1009897` | Ambos | [1009897 existe como cadena](../data/suministros.csv#L4). | HTTP 422 `entrada_invalida`. |
| `nro_suministro: "1009897"` y solo `calle: "Las Acacias"` | Ambos | [1009897 existe](../data/suministros.csv#L4). | HTTP 422 `entrada_invalida` por dirección incompleta. |

## Errores

Todos los errores técnicos de consulta comparten los campos `error` y `mensaje`.

| Código HTTP | `error` | Condición |
| --- | --- | --- |
| 401 | `no_autorizado` | Clave ausente o inválida. Se evalúa antes de validar el cuerpo. |
| 422 | `entrada_invalida` | JSON inválido o entrada que incumple el esquema. |
| 500 | `error_interno` | Error interno inesperado. |
| 503 | `fuente_no_disponible` | Fuente ausente, ilegible o inválida. |

```json
{
  "error": "fuente_no_disponible",
  "mensaje": "No fue posible consultar la información."
}
```

Si falla la carga inicial de la fuente, la API queda disponible para responder
HTTP 503 a consultas válidas sin utilizar datos parciales. Un padrón de zonas
o de suministros sin registros se considera inválido. Un archivo de cortes con
cabecera válida y sin filas representa un escenario sin cortes. Los errores
públicos usan mensajes genéricos y no incluyen cuerpos de entrada, trazas, rutas
internas, credenciales ni datos personales.
