import os
import re
from datetime import datetime
from pathlib import Path

from dotenv import dotenv_values

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_TIME = datetime.fromisoformat("2026-11-15T17:00:00-03:00")
SCENARIO_FILES = {
    "normal": "cortes_dia_normal.csv",
    "masivo": "cortes_dia_corte_masivo.csv",
}


def load_scenario(dotenv_path: Path) -> str:
    scenario = os.environ.get("DATA_SCENARIO")
    if scenario is None:
        scenario = dotenv_values(dotenv_path, interpolate=False).get(
            "DATA_SCENARIO", "masivo"
        )

    if scenario not in SCENARIO_FILES:
        raise ValueError("DATA_SCENARIO debe ser normal o masivo.")
    return scenario


def load_api_key(dotenv_path: Path) -> bytes | None:
    on_railway = "RAILWAY_ENVIRONMENT_ID" in os.environ
    api_key = os.environ.get("API_KEY")
    if api_key is None and not on_railway:
        local_config = dotenv_values(dotenv_path, interpolate=False)
        if "API_KEY" in local_config:
            api_key = local_config["API_KEY"] or ""

    if api_key is None:
        if on_railway:
            raise ValueError("API_KEY debe configurarse para iniciar en Railway.")
        return None

    if re.fullmatch(r"[!-~]+", api_key) is None:
        raise ValueError("API_KEY debe contener caracteres ASCII imprimibles sin espacios.")
    return api_key.encode("ascii")
