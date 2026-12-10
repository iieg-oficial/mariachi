from types import SimpleNamespace

import pytest

from app.api.routes import mapalab_mcp_internal
from app.models.asistente_consulta import AsistenteConsulta
from app.models.mapalab_mcp_event import MapalabMcpEvent
from tests.conftest import ADMIN_PREFIX

URL = f"{ADMIN_PREFIX}/internal/mapalab/asistente"
TOKEN = {"X-Internal-Token": "secreto"}
ID = "0123456789abcdef"


@pytest.fixture
def token_interno(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(mapalab_mcp_internal, "get_settings", lambda: SimpleNamespace(mapalab_internal_token="secreto"))


def _consulta(**extra: object) -> dict:
    base = {
        "idConsulta": ID,
        "timestamp": "2026-12-10T12:00:00+00:00",
        "pregunta": "primarias en zapopan",
        "historialMensajes": 2,
        "tools": [{"tool": "crear_mapa", "argumentos": {"capas": ["primaria"]}, "error": False}],
        "vueltas": 2,
        "fallasGuardia": [],
        "reintentado": False,
        "huboMapa": True,
        "resultado": "ok",
        "latenciaMs": 12000,
        "promptTokens": 1900,
        "evalTokens": 35,
        "modelo": "qwen3.5:9b",
        "digest": "56671c2ab938",
        "instrucciones": "ad07ac47614f",
        "ipHash": "h" * 64,
        "trazas": [{"vuelta": 0, "entrada": [{"role": "user", "content": "primarias"}], "respuesta": {"content": ""}}],
        "metricasVueltas": [{"vuelta": 0, "prompt_eval_count": 900}],
    }
    return {**base, **extra}


def test_sin_token_no_entra(client) -> None:
    assert client.post(f"{URL}/consultas", json={"items": []}).status_code in (401, 503)


def test_guarda_la_consulta_y_no_duplica(client, db_session, token_interno) -> None:
    res = client.post(f"{URL}/consultas", json={"items": [_consulta(), _consulta()]}, headers=TOKEN)
    assert res.status_code == 200, res.text
    assert res.json()["inserts"] == 1
    assert client.post(f"{URL}/consultas", json={"items": [_consulta()]}, headers=TOKEN).json()["inserts"] == 0
    fila = db_session.get(AsistenteConsulta, ID)
    assert fila.hubo_mapa and fila.prompt_tokens == 1900 and fila.dia.isoformat() == "2026-12-10"
    assert fila.trazas[0]["entrada"][0]["content"] == "primarias"


def test_rechaza_ids_y_resultados_invalidos(client, token_interno) -> None:
    for malo in (_consulta(idConsulta="x"), _consulta(resultado="otro")):
        assert client.post(f"{URL}/consultas", json={"items": [malo]}, headers=TOKEN).status_code == 422


def test_la_valoracion_actualiza_la_consulta_y_gana_la_ultima(client, db_session, token_interno) -> None:
    client.post(f"{URL}/consultas", json={"items": [_consulta()]}, headers=TOKEN)
    valoraciones = [
        {"idConsulta": ID, "valor": -1, "timestamp": "2026-12-10T12:05:00+00:00"},
        {"idConsulta": ID, "valor": 1, "timestamp": "2026-12-10T12:01:00+00:00"},
        {"idConsulta": "fedcba9876543210", "valor": 1, "timestamp": "2026-12-10T12:01:00+00:00"},
    ]
    res = client.post(f"{URL}/valoraciones", json={"items": valoraciones}, headers=TOKEN)
    assert res.json()["actualizadas"] == 2
    assert db_session.get(AsistenteConsulta, ID).valoracion == -1


def test_mcp_events_guarda_el_id_consulta(client, db_session, token_interno) -> None:
    evento = {"timestamp": "2026-12-10T12:00:00", "method": "tools/call", "tool": "cifras", "status": "ok", "idConsulta": ID}
    res = client.post(f"{ADMIN_PREFIX}/internal/mapalab/mcp/events", json={"items": [evento]}, headers=TOKEN)
    assert res.status_code == 200, res.text
    assert db_session.query(MapalabMcpEvent).one().id_consulta == ID
