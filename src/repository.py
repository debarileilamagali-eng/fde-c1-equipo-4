import csv
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

Address = tuple[str, str, str]
ACTIVE_STATES = {"en_evaluacion", "en_reparacion"}
CUT_STATES = {*ACTIVE_STATES, "restituido"}


@dataclass(frozen=True)
class Supply:
    zone: str
    address: Address


@dataclass(frozen=True)
class Cut:
    identifier: str
    state: str
    eta: datetime | None
    updated_at: datetime


@dataclass(frozen=True)
class Repository:
    supplies: dict[str, Supply]
    zones_by_address: dict[Address, set[str]]
    active_cuts: dict[str, list[Cut]]


class SourceUnavailable(Exception):
    """No se pudo cargar una fuente de datos completa y válida."""


def normalize_address(street: str, number: str, locality: str) -> Address:
    def normalize(value: str) -> str:
        decomposed = unicodedata.normalize("NFD", value.casefold())
        unaccented = "".join(char for char in decomposed if not unicodedata.combining(char))
        return " ".join(unaccented.split())

    return normalize(street), normalize(number), normalize(locality)


def load_rows(path: Path, columns: set[str]) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source, strict=True)
        if (
            rows.fieldnames is None
            or set(rows.fieldnames) != columns
            or len(rows.fieldnames) != len(columns)
        ):
            raise ValueError("Cabecera CSV inválida.")

        records: list[dict[str, str]] = []
        for row in rows:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("Fila CSV inválida.")
            records.append(row)
        return records


def timestamp(value: str) -> datetime:
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() is None:
        raise ValueError("Fecha sin desplazamiento horario.")
    return instant


def load_repository(data_dir: Path, cut_file: str) -> Repository:
    try:
        zone_rows = load_rows(data_dir / "zonas.csv", {"zona_id", "nombre", "localidad"})
        supply_rows = load_rows(
            data_dir / "suministros.csv",
            {"nro_suministro", "calle", "numero", "localidad", "zona_id", "tipo",
             "titular", "telefono"},
        )
        if not zone_rows or not supply_rows:
            raise ValueError("El padrón de zonas y suministros debe contener registros.")

        cut_rows = load_rows(
            data_dir / cut_file,
            {"corte_id", "zona_id", "estado", "inicio", "eta_restitucion", "causa",
             "actualizado_en"},
        )

        zones: set[str] = set()
        for row in zone_rows:
            zone = row["zona_id"]
            if not zone.strip() or zone in zones:
                raise ValueError("Identificador de zona inválido.")
            zones.add(zone)

        supplies: dict[str, Supply] = {}
        zones_by_address: dict[Address, set[str]] = defaultdict(set)
        for row in supply_rows:
            number = row["nro_suministro"].strip()
            zone = row["zona_id"]
            if not number or number in supplies or zone not in zones:
                raise ValueError("Identificador o zona de suministro inválidos.")

            address = normalize_address(row["calle"], row["numero"], row["localidad"])
            if not address[0] or not address[2]:
                raise ValueError("Calle o localidad del suministro inválida.")
            supplies[number] = Supply(zone=zone, address=address)
            if address[1]:
                zones_by_address[address].add(zone)

        active_cuts: dict[str, list[Cut]] = defaultdict(list)
        cut_ids: set[str] = set()
        for row in cut_rows:
            identifier = row["corte_id"]
            zone = row["zona_id"]
            state = row["estado"]
            if not identifier.strip() or identifier in cut_ids or zone not in zones:
                raise ValueError("Identificador o zona de corte inválidos.")
            if state not in CUT_STATES:
                raise ValueError("Estado de corte inválido.")
            cut_ids.add(identifier)

            timestamp(row["inicio"])
            updated_at = timestamp(row["actualizado_en"])
            eta = timestamp(row["eta_restitucion"]) if row["eta_restitucion"] else None
            if state in ACTIVE_STATES:
                active_cuts[zone].append(Cut(identifier, state, eta, updated_at))
    except (OSError, ValueError, csv.Error) as error:
        raise SourceUnavailable from error

    return Repository(supplies, dict(zones_by_address), dict(active_cuts))
