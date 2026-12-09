from .config import REFERENCE_TIME
from .repository import Repository
from .schemas import AddressQuery, Consultation, ConsultationResponse, CutResponse, SupplyQuery

MESSAGES = {
    "direccion_ambigua": "La dirección coincide con suministros de distintas zonas.",
    "direccion_no_encontrada": "No se encontró la dirección.",
    "suministro_no_encontrado": "No se encontró el número de suministro.",
    "identificacion_inconsistente": "La dirección no corresponde al suministro.",
    "sin_corte_activo": "No hay cortes activos registrados para la zona.",
    "corte_ambiguo": "Hay más de un corte activo registrado para la zona.",
    "corte_sin_eta": "Existe un corte activo, pero todavía no hay un horario estimado de restitución.",
    "eta_vencida": "Existe un corte activo, pero la estimación de restitución está vencida.",
    "corte_con_eta": "Existe un corte activo con horario estimado de restitución.",
}


def result(
    status: str, zone: str | None = None, cut: CutResponse | None = None
) -> ConsultationResponse:
    return ConsultationResponse(
        resultado=status, zona_id=zone, corte=cut, mensaje=MESSAGES[status]
    )


def consult(query: Consultation, repository: Repository) -> ConsultationResponse:
    address = query.address if isinstance(query, AddressQuery) else None
    if isinstance(query, SupplyQuery):
        supply = repository.supplies.get(query.nro_suministro)
        if supply is None:
            return result("suministro_no_encontrado")
        if address is not None and address != supply.address:
            return result("identificacion_inconsistente")
        zone = supply.zone
    else:
        zones = repository.zones_by_address.get(address) if address is not None else None
        if not zones:
            return result("direccion_no_encontrada")
        if len(zones) > 1:
            return result("direccion_ambigua")
        zone = next(iter(zones))

    cuts = repository.active_cuts.get(zone, ())
    if not cuts:
        return result("sin_corte_activo", zone)
    if len(cuts) > 1:
        return result("corte_ambiguo", zone)

    cut = cuts[0]
    eta = None
    if cut.eta is None:
        status = "corte_sin_eta"
    elif cut.eta <= REFERENCE_TIME:
        status = "eta_vencida"
    else:
        status = "corte_con_eta"
        eta = cut.eta.isoformat()
    return result(
        status,
        zone,
        CutResponse(
            corte_id=cut.identifier,
            estado=cut.state,
            eta_restitucion=eta,
            actualizado_en=cut.updated_at.isoformat(),
        ),
    )
