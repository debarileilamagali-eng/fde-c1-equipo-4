from datetime import datetime, timedelta, timezone

import pytest

from src.config import REFERENCE_TIME
from src.repository import Cut, Repository, Supply, normalize_address
from src.schemas import AddressQuery, CombinedQuery, SupplyQuery
from src.service import consult


@pytest.fixture
def repository():
    common = normalize_address("Los Tilos", "005", "Timbó")
    other = normalize_address("Mirtos", "234", "Timbó")
    empty = normalize_address("Mirtos", "", "Timbó")
    return Repository(
        supplies={
            "001": Supply("Z-A", common),
            "002": Supply("Z-B", common),
            "003": Supply("Z-A", other),
            "004": Supply("Z-A", empty),
            "00 5": Supply("Z-A", other),
        },
        zones_by_address={common: {"Z-A", "Z-B"}, other: {"Z-A"}},
        active_cuts={},
    )


@pytest.mark.parametrize(
    ("fields", "status", "zone"),
    [
        (SupplyQuery(nro_suministro="001"), "sin_corte_activo", "Z-A"),
        (SupplyQuery(nro_suministro="004"), "sin_corte_activo", "Z-A"),
        (SupplyQuery(nro_suministro="00 5"), "sin_corte_activo", "Z-A"),
        (SupplyQuery(nro_suministro="005"), "suministro_no_encontrado", None),
        (SupplyQuery(nro_suministro="1"), "suministro_no_encontrado", None),
        (AddressQuery(calle="Los  TÍLOS", numero="005", localidad="Timbo"), "direccion_ambigua", None),
        (AddressQuery(calle="Los Tilos", numero="5", localidad="Timbó"), "direccion_no_encontrada", None),
        (AddressQuery(calle="Mirtos", numero="234", localidad="Timbo"), "sin_corte_activo", "Z-A"),
        (CombinedQuery(calle=" Los Tilos ", numero="005", localidad="Timbo", nro_suministro="002"), "sin_corte_activo", "Z-B"),
        (CombinedQuery(calle=" Mirtos ", numero="234", localidad="Timbo", nro_suministro="001"), "identificacion_inconsistente", None),
        (CombinedQuery(calle=" Mirtos ", numero="234", localidad="Timbo", nro_suministro="1"), "suministro_no_encontrado", None),
    ],
)
def test_identifies_zones(fields, status, zone, repository):
    response = consult(fields, repository)
    assert response.resultado == status
    assert response.zona_id == zone
    assert response.corte is None


@pytest.mark.parametrize(
    ("eta", "state", "status"),
    [
        (None, "en_evaluacion", "corte_sin_eta"),
        (None, "en_reparacion", "corte_sin_eta"),
        (REFERENCE_TIME - timedelta(seconds=1), "en_reparacion", "eta_vencida"),
        (REFERENCE_TIME, "en_reparacion", "eta_vencida"),
        (REFERENCE_TIME.astimezone(timezone.utc), "en_evaluacion", "eta_vencida"),
        (REFERENCE_TIME + timedelta(seconds=1), "en_reparacion", "corte_con_eta"),
    ],
)
def test_classifies_eta_by_fixed_instant(eta, state, status, repository):
    updated = datetime.fromisoformat("2026-11-15T16:00:00-03:00")
    repository.active_cuts["Z-A"] = [Cut("T-1", state, eta, updated)]
    response = consult(SupplyQuery(nro_suministro="001"), repository)
    assert response.resultado == status
    assert response.zona_id == "Z-A"
    assert response.corte is not None
    assert response.corte.corte_id == "T-1"
    assert response.corte.estado == state
    assert response.corte.actualizado_en == updated.isoformat()
    assert response.corte.eta_restitucion == (eta.isoformat() if status == "corte_con_eta" else None)


def test_multiple_active_cuts_resolve_as_ambiguous(repository):
    repository.active_cuts["Z-A"] = [
        Cut("T-1", "en_reparacion", None, REFERENCE_TIME),
        Cut("T-2", "en_evaluacion", None, REFERENCE_TIME),
    ]
    response = consult(SupplyQuery(nro_suministro="001"), repository)
    assert response.resultado == "corte_ambiguo"
    assert response.zona_id == "Z-A"
    assert response.corte is None
