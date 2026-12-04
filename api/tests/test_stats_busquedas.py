from datetime import UTC, datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_current_user, get_db
from app.api.routes import mapalab_stats_busquedas


class _Resultado:
    def __init__(self, filas: list[dict]) -> None:
        self._filas = filas

    def mappings(self) -> "_Resultado":
        return self

    def all(self) -> list[dict]:
        return self._filas


class _Sesion:
    def __init__(self, filas: list[dict]) -> None:
        self.filas = filas
        self.params: dict = {}

    def execute(self, _sql, params: dict) -> _Resultado:
        self.params = params
        return _Resultado(self.filas)


@pytest.fixture
def cliente():
    sesion = _Sesion([
        {
            "query": "delitos",
            "searches": 7,
            "empty": 7,
            "unique_sessions": 4,
            "last_seen": datetime(2026, 12, 4, tzinfo=UTC),
        }
    ])
    app = FastAPI()
    app.include_router(mapalab_stats_busquedas.router)
    app.dependency_overrides[get_db] = lambda: sesion
    app.dependency_overrides[get_current_user] = lambda: object()
    return TestClient(app), sesion


def test_devuelve_las_busquedas_en_camel_case(cliente):
    http, _ = cliente
    respuesta = http.get("/mapalab-stats/searches")
    assert respuesta.status_code == 200
    assert respuesta.json() == [{
        "query": "delitos",
        "searches": 7,
        "empty": 7,
        "uniqueSessions": 4,
        "lastSeen": "2026-12-04T00:00:00Z",
    }]


def test_pasa_el_filtro_de_vacias_y_el_rango(cliente):
    http, sesion = cliente
    http.get(
        "/mapalab-stats/searches",
        params={"solo_vacias": "true", "date_from": "2026-12-01", "date_to": "2026-12-03"},
    )
    assert sesion.params["solo_vacias"] is True
    assert str(sesion.params["df"]) == "2026-12-01"
    assert str(sesion.params["dt_siguiente"]) == "2026-12-04"
    assert sesion.params["min_len"] == 3


def test_rechaza_un_limite_fuera_de_rango(cliente):
    http, _ = cliente
    assert http.get("/mapalab-stats/searches", params={"limit": 0}).status_code == 422
