import os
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
