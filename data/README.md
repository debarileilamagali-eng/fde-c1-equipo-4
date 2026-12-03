# Datos de muestra de Energía del Litoral

Exportación ficticia para construir el POC. Zonas y suministros son el padrón, y no cambian entre escenarios. Los cortes sí: uno es un día normal y el otro es un día de corte masivo. La exportación corresponde a las 17:00 del 15 de noviembre de 2026 (UTC-3). Para leer las horas estimadas, ese es el instante de referencia, no el reloj de la máquina.

## zonas.csv

30 zonas en 6 localidades.

| Campo | Descripción |
| --- | --- |
| `zona_id` | Identificador, por ejemplo `Z-014` |
| `nombre` | Nombre de la zona |
| `localidad` | Localidad a la que pertenece |

## suministros.csv

3.000 suministros. El 90% es residencial y el resto, comercial. El número de suministro no es una secuencia 1, 2, 3.

| Campo | Descripción |
| --- | --- |
| `nro_suministro` | Identificador numérico |
| `calle`, `numero`, `localidad` | Dirección, tal como figura en la exportación |
| `zona_id` | Zona eléctrica |
| `tipo` | `residencial` o `comercial` |
| `titular`, `telefono` | Datos personales ficticios |

La misma calle puede aparecer con otra escritura, incluso sin acentos o en mayúsculas. Hay números vacíos, números que no parecen una puerta, y suministros que repiten la misma puerta con otra escritura de la calle. Titular y teléfono usan un padrón inventado. El teléfono empieza con `+54 9 000`.

## cortes_dia_normal.csv y cortes_dia_corte_masivo.csv

El día normal tiene pocos cortes. El día de corte masivo tiene muchas zonas afectadas a la vez. El identificador empieza con `N-` en el día normal y con `M-` en el masivo, y es único dentro de cada archivo.

| Campo | Descripción |
| --- | --- |
| `corte_id` | Identificador |
| `zona_id` | Zona afectada |
| `estado` | `en_evaluacion`, `en_reparacion` o `restituido` |
| `inicio` | Fecha y hora de inicio |
| `eta_restitucion` | Hora estimada de restitución. Vacía mientras el corte está `en_evaluacion` |
| `causa` | Texto libre corto |
| `actualizado_en` | Última actualización del registro |

Un corte `restituido` ya no está activo. Hay zonas sin corte activo: para esas, la respuesta es que no hay corte registrado. Algunas horas estimadas son anteriores al instante de la exportación y el registro no se volvió a actualizar.

## perfil_carga_tormenta.csv

Llamadas por hora de un día de corte masivo. `hora` va de 0 a 23. La suma de `llamadas` es el volumen de ese día. Una hora concentra el pico.
