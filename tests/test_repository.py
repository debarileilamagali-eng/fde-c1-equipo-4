from pathlib import Path
from shutil import copyfile

import pytest

from src.config import PROJECT_ROOT, SCENARIO_FILES
from src.repository import SourceUnavailable, load_repository, normalize_address

NORMAL_CUTS = SCENARIO_FILES["normal"]


@pytest.fixture
def source_dir(tmp_path):
    for name in ("zonas.csv", "suministros.csv", NORMAL_CUTS):
        copyfile(PROJECT_ROOT / "data" / name, tmp_path / name)
    return tmp_path


def test_normalization_retains_punctuation_order_and_leading_zeros():
    address = normalize_address("   San   MARTÍN Av. ", " 0042 ", "   CÓRDOBA ")
    assert address == ("san martin av.", "0042", "cordoba")
    assert address != normalize_address("Av. San Martín", "0042", "Córdoba")
    assert address != normalize_address("San Martín Av", "0042", "Córdoba")
    assert address != normalize_address("San Martín Av.", "42", "Córdoba")


@pytest.mark.parametrize(
    ("scenario", "in_range", "missing_zones"),
    [
        ("normal", "N-", {"Z-001", "Z-002"}),
        ("masivo", "M-", {"Z-028", "Z-018"}),
    ],
)
def test_repository_indexes_only_selected_active_cuts(scenario, in_range, missing_zones):
    repository = load_repository(PROJECT_ROOT / "data", SCENARIO_FILES[scenario])
    assert len(repository.supplies) == 3000
    assert repository.supplies["1547560"].zone == "Z-013"
    assert repository.supplies["1547560"].address[1] == ""
    assert all(address[1] for address in repository.zones_by_address)
    assert (
        repository.zones_by_address[normalize_address("Rivadavia", "751", "Villa Cumbrera")]
        == {"Z-007"}
    )
    assert (
        repository.zones_by_address[normalize_address("Las Acacias", "1370", "Isla Morena")]
        == {"Z-028", "Z-030"}
    )
    identifiers = [
        cut.identifier for cuts in repository.active_cuts.values() for cut in cuts
    ]
    assert identifiers and all(identifier.startswith(in_range) for identifier in identifiers)
    assert missing_zones.isdisjoint(repository.active_cuts)


def test_missing_or_unreadable_file_fails_loading(source_dir):
    (source_dir / NORMAL_CUTS).unlink()
    with pytest.raises(SourceUnavailable):
        load_repository(source_dir, NORMAL_CUTS)
    (source_dir / NORMAL_CUTS).mkdir()
    with pytest.raises(SourceUnavailable):
        load_repository(source_dir, NORMAL_CUTS)


@pytest.mark.parametrize(
    "replacement",
    [
        "not,a,valid,header\n",
        "corte_id,corte_id,zona_id,estado,inicio,eta_restitucion,causa,actualizado_en\n",
        "T-1,Z-018,en_reparacion\n",
        "T-1,Z-018,en_reparacion,2026-11-15T14:00:00-03:00,,test,2026-11-15T16:00:00-03:00,extra\n",
        "T-1,missing,en_reparacion,2026-11-15T14:00:00-03:00,,test,2026-11-15T16:00:00-03:00\n",
        "T-1,Z-018,desconocido,2026-11-15T14:00:00-03:00,,test,2026-11-15T16:00:00-03:00\n",
        "T-1,Z-018,en_reparacion,not-a-date,,test,2026-11-15T16:00:00-03:00\n",
        "T-1,Z-018,en_reparacion,2026-11-15T14:00:00-03:00,2026-11-15T19:00:00,test,2026-11-15T16:00:00-03:00\n",
        "T-1,Z-018,en_reparacion,2026-11-15T14:00:00-03:00,,test,2026-11-15T16:00:00\n",
        'T-1,Z-018,en_reparacion,2026-11-15T14:00:00-03:00,,"sin cierre,2026-11-15T16:00:00-03:00\n',
    ],
)
def test_rejects_invalid_cut_source(source_dir, replacement):
    path = source_dir / NORMAL_CUTS
    content = path.read_text(encoding="utf-8-sig")
    path.write_text(content + replacement, encoding="utf-8")
    with pytest.raises(SourceUnavailable):
        load_repository(source_dir, NORMAL_CUTS)


@pytest.mark.parametrize("file_name", ["zonas.csv", "suministros.csv", NORMAL_CUTS])
def test_rejects_duplicate_identifiers(source_dir, file_name):
    path = source_dir / file_name
    content = path.read_text(encoding="utf-8-sig")
    first_record = content.splitlines()[1]
    path.write_text(content + first_record + "\n", encoding="utf-8")
    with pytest.raises(SourceUnavailable):
        load_repository(source_dir, NORMAL_CUTS)
