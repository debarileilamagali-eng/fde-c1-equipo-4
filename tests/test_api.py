import asyncio
from shutil import copyfile

import pytest
from fastapi.testclient import TestClient

from src import main
from src.config import PROJECT_ROOT, SCENARIO_FILES

CONSULTATION_URL = "/api/v1/cortes/consulta"
ADDRESS = {"calle": "Las Acacias", "numero": "4626", "localidad": "Isla Morena"}
AMBIGUOUS_ADDRESS = {**ADDRESS, "numero": "1370"}
SOURCE_ERROR = {
    "error": "fuente_no_disponible",
    "mensaje": "No fue posible consultar la información.",
}
API_KEY = "clave-ficticia-para-pruebas"
API_KEY_HEADERS = {"X-API-Key": API_KEY}
AUTH_ERROR = {
    "error": "no_autorizado",
    "mensaje": "Credenciales no válidas.",
}
INVALID_CONFIGURED_KEYS = [
    pytest.param("", id="empty"),
    pytest.param("   ", id="spaces-only"),
    pytest.param(" clave", id="leading-space"),
    pytest.param("clave ", id="trailing-space"),
    pytest.param("cla ve", id="internal-space"),
    pytest.param("clavé", id="non-ascii"),
    pytest.param("cla\tve", id="tab"),
    pytest.param("clave\n", id="newline"),
    pytest.param("cla\x1fve", id="control"),
    pytest.param("cla\x7fve", id="delete"),
]
API_KEY_FORMAT_ERROR = "API_KEY debe contener caracteres ASCII imprimibles sin espacios."


@pytest.fixture
def dotenv_path(monkeypatch, tmp_path):
    monkeypatch.delenv("DATA_SCENARIO", raising=False)
    monkeypatch.delenv("RAILWAY_ENVIRONMENT_ID", raising=False)
    monkeypatch.setenv("API_KEY", API_KEY)
    return tmp_path / ".env"


@pytest.fixture
def normal_client(monkeypatch, dotenv_path):
    monkeypatch.setenv("DATA_SCENARIO", "normal")
    with TestClient(main.create_app(dotenv_path=dotenv_path), headers=API_KEY_HEADERS) as client:
        yield client


@pytest.mark.parametrize(
    ("dot_env", "process", "expected"),
    [
        (None, None, "sin_corte_activo"),
        ("DATA_SCENARIO=normal\n", None, "corte_con_eta"),
        ("DATA_SCENARIO=normal\n", "masivo", "sin_corte_activo"),
        ("DATA_SCENARIO=no_valido\n", "normal", "corte_con_eta"),
    ],
)
def test_scenario_configuration(monkeypatch, dotenv_path, dot_env, process, expected):
    if dot_env is not None:
        dotenv_path.write_text(dot_env, encoding="utf-8")
    if process is not None:
        monkeypatch.setenv("DATA_SCENARIO", process)

    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json() == {"status": "ok"}
        response = client.post(CONSULTATION_URL, json=ADDRESS, headers=API_KEY_HEADERS)

    assert response.status_code == 200
    assert response.json()["resultado"] == expected


@pytest.mark.parametrize(
    ("dot_env", "process"),
    [
        ("DATA_SCENARIO=otro\n", None),
        ("DATA_SCENARIO=normal\n", "otro"),
        (None, ""),
        ("DATA_SCENARIO\n", None),
    ],
)
def test_invalid_configuration_prevents_startup(dotenv_path, monkeypatch, dot_env, process):
    if dot_env is not None:
        dotenv_path.write_text(dot_env, encoding="utf-8")
    if process is not None:
        monkeypatch.setenv("DATA_SCENARIO", process)
    with pytest.raises(ValueError, match="DATA_SCENARIO"):
        with TestClient(main.create_app(dotenv_path=dotenv_path)):
            pytest.fail("La aplicación arrancó con configuración inválida.")


def test_query_uses_only_selected_scenario(monkeypatch, dotenv_path):
    expected = {"normal": "N-0004", "masivo": "M-0017"}
    for scenario, identifier in expected.items():
        monkeypatch.setenv("DATA_SCENARIO", scenario)
        with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
            response = client.post(
                CONSULTATION_URL, json={"nro_suministro": "1547560"}, headers=API_KEY_HEADERS
            )
        assert response.status_code == 200
        assert response.json()["resultado"] == "eta_vencida"
        assert response.json()["zona_id"] == "Z-013"
        assert response.json()["corte"]["corte_id"] == identifier
        assert response.json()["corte"]["eta_restitucion"] is None


@pytest.mark.parametrize("fields", [ADDRESS, {"nro_suministro": " 1009897 "}, {**ADDRESS, "nro_suministro": "1009897"}])
def test_lookup_by_both_modalities(normal_client, fields):
    response = normal_client.post(CONSULTATION_URL, json=fields)
    assert response.status_code == 200
    assert response.json() == {
        "resultado": "corte_con_eta",
        "zona_id": "Z-028",
        "corte": {
            "corte_id": "N-0002",
            "estado": "en_reparacion",
            "eta_restitucion": "2026-11-15T20:00:00-03:00",
            "actualizado_en": "2026-11-15T16:09:00-03:00",
        },
        "mensaje": "Existe un corte activo con horario estimado de restitución.",
    }


def test_address_with_multiple_supplies_in_same_zone(dotenv_path):
    payload = {"calle": "  RIVADAVIA", "numero": "751", "localidad": "Villa Cumbrera"}
    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        response = client.post(CONSULTATION_URL, json=payload, headers=API_KEY_HEADERS)
    assert response.status_code == 200
    assert response.json()["zona_id"] == "Z-007"
    assert response.json()["corte"]["corte_id"] == "M-0015"


@pytest.mark.parametrize(
    ("fields", "outcome"),
    [
        (AMBIGUOUS_ADDRESS, "direccion_ambigua"),
        ({**ADDRESS, "numero": "04626"}, "direccion_no_encontrada"),
        ({**ADDRESS, "nro_suministro": "1180262"}, "identificacion_inconsistente"),
        ({**ADDRESS, "nro_suministro": "01009897"}, "suministro_no_encontrado"),
    ],
)
def test_unresolved_zone_returns_only_public_fields(normal_client, fields, outcome):
    response = normal_client.post(CONSULTATION_URL, json=fields)
    assert response.status_code == 200
    reply = response.json()
    assert reply["resultado"] == outcome
    assert reply["zona_id"] is None
    assert reply["corte"] is None
    assert set(reply) == {"resultado", "zona_id", "corte", "mensaje"}


def test_supply_number_resolves_ambiguous_address(normal_client):
    response = normal_client.post(
        CONSULTATION_URL, json={**AMBIGUOUS_ADDRESS, "nro_suministro": "8239259"}
    )
    assert response.status_code == 200
    assert response.json()["corte"]["corte_id"] == "N-0002"


def test_missing_eta_and_restored_cut(normal_client, dotenv_path, monkeypatch):
    sample = {"nro_suministro": "1000605"}
    normal_response = normal_client.post(CONSULTATION_URL, json=sample)
    assert normal_response.status_code == 200
    assert normal_response.json()["resultado"] == "corte_sin_eta"
    assert normal_response.json()["corte"]["eta_restitucion"] is None

    monkeypatch.setenv("DATA_SCENARIO", "masivo")
    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        restored = client.post(CONSULTATION_URL, json=sample, headers=API_KEY_HEADERS)
    assert restored.status_code == 200
    assert restored.json()["resultado"] == "sin_corte_activo"
    assert restored.json()["zona_id"] == "Z-018"
    assert restored.json()["corte"] is None


@pytest.mark.parametrize(
    "fields",
    [
        {},
        [],
        {"nro_suministro": 1009897},
        {"nro_suministro": None},
        {"nro_suministro": "   "},
        {"calle": "Las Acacias", "nro_suministro": "1009897"},
        {**ADDRESS, "calle": ""},
        {**ADDRESS, "numero": None},
        {**ADDRESS, "numero": False},
        {**ADDRESS, "numero": 4626},
        {**ADDRESS, "numero": "46 26"},
        {**ADDRESS, "numero": "46-26"},
        {**ADDRESS, "numero": "４６２６"},
        {**ADDRESS, "DATA_SCENARIO": "masivo"},
        {**ADDRESS, "nro_suministro": None},
    ],
)
def test_invalid_inputs_have_a_public_422(normal_client, fields):
    response = normal_client.post(CONSULTATION_URL, json=fields)
    assert response.status_code == 422
    assert response.json() == {"error": "entrada_invalida", "mensaje": "La entrada no es válida."}


@pytest.mark.parametrize(
    "body",
    [b'{"nro_suministro": "entrada simulada"', b'{"nro_suministro":"\xff"}'],
)
def test_malformed_json_has_a_public_422(normal_client, body):
    response = normal_client.post(
        CONSULTATION_URL,
        content=body,
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert response.json() == {"error": "entrada_invalida", "mensaje": "La entrada no es válida."}


def test_unexpected_error_has_a_public_500(monkeypatch, dotenv_path):
    def fail(*_args):
        raise RuntimeError("contenido interno simulado")

    monkeypatch.setattr(main, "consult", fail)
    with TestClient(main.create_app(dotenv_path=dotenv_path), raise_server_exceptions=False) as client:
        response = client.post(CONSULTATION_URL, json=ADDRESS, headers=API_KEY_HEADERS)
    assert response.status_code == 500
    assert response.json() == {"error": "error_interno", "mensaje": "Ocurrió un error interno."}


@pytest.mark.parametrize("bad_cut", [None, "contenido interno simulado", "directory"])
def test_unavailable_or_invalid_data_has_a_public_503(tmp_path, dotenv_path, bad_cut):
    for name in ("suministros.csv", "zonas.csv"):
        copyfile(PROJECT_ROOT / "data" / name, tmp_path / name)
    cut = tmp_path / SCENARIO_FILES["masivo"]
    if bad_cut == "directory":
        cut.mkdir()
    elif bad_cut is not None:
        cut.write_text(bad_cut, encoding="utf-8")

    with TestClient(main.create_app(data_dir=tmp_path, dotenv_path=dotenv_path)) as client:
        for response in (
            client.get("/health"),
            client.post(CONSULTATION_URL, json=ADDRESS, headers=API_KEY_HEADERS),
        ):
            assert response.status_code == 503
            assert response.json() == SOURCE_ERROR


@pytest.mark.parametrize(
    ("empty_file", "expected_status"),
    [("zonas.csv", 503), ("suministros.csv", 503), (SCENARIO_FILES["masivo"], 200)],
)
def test_source_file_with_only_a_header(tmp_path, dotenv_path, empty_file, expected_status):
    for name in ("suministros.csv", "zonas.csv", SCENARIO_FILES["masivo"]):
        copyfile(PROJECT_ROOT / "data" / name, tmp_path / name)
    path = tmp_path / empty_file
    header = path.read_text(encoding="utf-8-sig").splitlines()[0]
    path.write_text(header + "\n", encoding="utf-8")

    with TestClient(main.create_app(data_dir=tmp_path, dotenv_path=dotenv_path)) as client:
        health = client.get("/health")
        response = client.post(
            CONSULTATION_URL, json={"nro_suministro": "1000605"}, headers=API_KEY_HEADERS
        )

    assert health.status_code == response.status_code == expected_status
    if expected_status == 200:
        assert health.json() == {"status": "ok"}
        assert response.json()["resultado"] == "sin_corte_activo"
    else:
        assert health.json() == response.json() == SOURCE_ERROR


@pytest.mark.parametrize("received_key", [None, "", "   ", "otra-clave-ficticia"])
def test_invalid_api_keys_return_the_same_public_401(dotenv_path, received_key):
    headers = {} if received_key is None else {"X-API-Key": received_key}
    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        response = client.post(CONSULTATION_URL, json=ADDRESS, headers=headers)

    assert response.status_code == 401
    assert response.json() == AUTH_ERROR
    assert response.headers["WWW-Authenticate"] == "APIKey"
    assert API_KEY not in response.text
    assert API_KEY not in str(response.headers)
    if received_key and received_key.strip():
        assert received_key not in response.text
        assert received_key not in str(response.headers)


@pytest.mark.parametrize(
    ("headers", "status", "error"),
    [
        ({}, 401, AUTH_ERROR),
        (API_KEY_HEADERS, 422, {"error": "entrada_invalida", "mensaje": "La entrada no es válida."}),
    ],
)
def test_authentication_precedes_json_validation(dotenv_path, headers, status, error):
    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        response = client.post(
            CONSULTATION_URL,
            content=b"{",
            headers={"Content-Type": "application/json", **headers},
        )

    assert response.status_code == status
    assert response.json() == error


def test_unauthorized_request_does_not_read_body_or_consult(dotenv_path, monkeypatch):
    application = main.create_app(dotenv_path=dotenv_path)

    async def unexpected_receive():
        pytest.fail("El backend intentó leer el cuerpo de una solicitud sin clave.")

    def unexpected_consult(*_args):
        pytest.fail("El backend intentó ejecutar una consulta sin clave.")

    monkeypatch.setattr(main, "consult", unexpected_consult)
    scope = {
        "type": "http",
        "method": "POST",
        "path": CONSULTATION_URL,
        "headers": [(b"content-type", b"application/json")],
    }
    messages = []

    async def send(message):
        messages.append(message)

    async def request():
        async with application.router.lifespan_context(application):
            await application(scope, unexpected_receive, send)

    asyncio.run(request())
    assert messages[0]["type"] == "http.response.start"
    assert messages[0]["status"] == 401


def test_unconfigured_local_api_denies_consultations(dotenv_path, monkeypatch):
    monkeypatch.delenv("API_KEY")

    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        health = client.get("/health")
        response = client.post(CONSULTATION_URL, json=ADDRESS, headers=API_KEY_HEADERS)

    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    assert response.status_code == 401
    assert response.json() == AUTH_ERROR


@pytest.mark.parametrize("configured_key", INVALID_CONFIGURED_KEYS)
@pytest.mark.parametrize("on_railway", [False, True], ids=["local", "railway"])
def test_invalid_process_api_key_prevents_startup(
    dotenv_path, monkeypatch, configured_key, on_railway
):
    dotenv_path.write_text(f"API_KEY={API_KEY}\n", encoding="utf-8")
    monkeypatch.setenv("API_KEY", configured_key)
    if on_railway:
        monkeypatch.setenv("RAILWAY_ENVIRONMENT_ID", "railway-simulado")

    with pytest.raises(ValueError) as error:
        with TestClient(main.create_app(dotenv_path=dotenv_path)):
            pytest.fail("El backend inició con una clave inválida.")
    assert str(error.value) == API_KEY_FORMAT_ERROR


@pytest.mark.parametrize("configured_key", INVALID_CONFIGURED_KEYS)
def test_invalid_dotenv_api_key_prevents_local_startup(dotenv_path, monkeypatch, configured_key):
    monkeypatch.delenv("API_KEY")
    dotenv_path.write_text(f'API_KEY="{configured_key}"\n', encoding="utf-8")

    with pytest.raises(ValueError) as error:
        with TestClient(main.create_app(dotenv_path=dotenv_path)):
            pytest.fail("El backend inició con una clave local inválida.")
    assert str(error.value) == API_KEY_FORMAT_ERROR


def test_bare_dotenv_api_key_prevents_local_startup(dotenv_path, monkeypatch):
    monkeypatch.delenv("API_KEY")
    dotenv_path.write_text("API_KEY\n", encoding="utf-8")

    with pytest.raises(ValueError) as error:
        with TestClient(main.create_app(dotenv_path=dotenv_path)):
            pytest.fail("El backend inició con una clave local sin valor.")
    assert str(error.value) == API_KEY_FORMAT_ERROR


def test_api_key_accepts_ascii_range_boundaries(dotenv_path, monkeypatch):
    configured_key = "!~"
    monkeypatch.setenv("API_KEY", configured_key)

    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        response = client.post(
            CONSULTATION_URL, json=ADDRESS, headers={"X-API-Key": configured_key}
        )

    assert response.status_code == 200


def test_api_key_can_use_local_dotenv_with_process_precedence(dotenv_path, monkeypatch):
    dotenv_key = "clave-ficticia-en-dotenv"
    dotenv_path.write_text(f"API_KEY={dotenv_key}\n", encoding="utf-8")

    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        process_response = client.post(CONSULTATION_URL, json=ADDRESS, headers=API_KEY_HEADERS)
        dotenv_response = client.post(
            CONSULTATION_URL, json=ADDRESS, headers={"X-API-Key": dotenv_key}
        )
    assert process_response.status_code == 200
    assert dotenv_response.status_code == 401

    monkeypatch.delenv("API_KEY")
    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        dotenv_response = client.post(
            CONSULTATION_URL, json=ADDRESS, headers={"X-API-Key": dotenv_key}
        )
    assert dotenv_response.status_code == 200


def test_railway_requires_api_key_in_process_environment(dotenv_path, monkeypatch):
    monkeypatch.setenv("RAILWAY_ENVIRONMENT_ID", "railway-simulado")
    dotenv_path.write_text(f"API_KEY={API_KEY}\n", encoding="utf-8")
    monkeypatch.delenv("API_KEY")

    with pytest.raises(ValueError, match="API_KEY") as error:
        with TestClient(main.create_app(dotenv_path=dotenv_path)):
            pytest.fail("Railway inició sin una clave en el entorno del servicio.")
    assert API_KEY not in str(error.value)


def test_railway_with_valid_key_starts_and_documents_authentication(dotenv_path, monkeypatch):
    monkeypatch.setenv("RAILWAY_ENVIRONMENT_ID", "railway-simulado")
    with TestClient(main.create_app(dotenv_path=dotenv_path)) as client:
        health = client.get("/health")
        response = client.post(CONSULTATION_URL, json=ADDRESS, headers=API_KEY_HEADERS)
        openapi = client.get("/openapi.json").json()

    assert health.status_code == response.status_code == 200
    assert health.json() == {"status": "ok"}
    assert API_KEY not in response.text
    consultation = openapi["paths"][CONSULTATION_URL]["post"]
    assert consultation["security"] == [{"APIKeyHeader": []}]
    assert "401" in consultation["responses"]
    assert openapi["components"]["securitySchemes"]["APIKeyHeader"] == {
        "type": "apiKey", "in": "header", "name": "X-API-Key",
    }
    assert "security" not in openapi["paths"]["/health"]["get"]
