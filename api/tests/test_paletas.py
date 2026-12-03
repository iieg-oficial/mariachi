from app.models.borrador import Borrador
from app.models.paleta import Paleta
from app.services import palette_service
from tests.conftest import ADMIN_PREFIX, login_as

URL = f"{ADMIN_PREFIX}/geoserver/palettes"
EDICION = {"mariachi.sextante.view", "mariachi.mapalab.view", "mariachi.mapalab.update"}
LECTURA = {"mariachi.mapalab.view"}
CUERPO = {"name": "S_PRUEBA", "tipo": "secuencial", "n_classes": 3, "colors": ["#aa0000", "#00bb00", "#0000cc"]}


def _paleta(db, nombre="S_PRUEBA", colores=("#AA0000", "#00BB00", "#0000CC")) -> Paleta:
    paleta = Paleta(nombre=nombre, tipo="secuencial", n_classes=len(colores), colores=list(colores))
    db.add(paleta)
    db.commit()
    db.refresh(paleta)
    return paleta


def _sld(db, usuario, resource_id: str, data: dict, estado: str = "aprobado") -> None:
    db.add(Borrador(resource_type="sld", resource_id=resource_id, usuario_id=usuario.id, data=data, estado=estado))
    db.commit()


def test_listado_cae_al_csv_si_la_tabla_esta_vacia(client, db_session, editora_user):
    login_as(client, editora_user, LECTURA)
    r = client.get(URL)
    assert r.status_code == 200
    assert len(r.json()["palettes"]) == len(palette_service.leer_csv())


def test_listado_lee_de_la_base(client, db_session, editora_user):
    paleta = _paleta(db_session)
    login_as(client, editora_user, LECTURA)
    assert client.get(URL).json()["palettes"] == [{
        "id": paleta.id, "name": "S_PRUEBA", "tipo": "secuencial", "severidad": "", "n_classes": 3,
        "colors": ["#AA0000", "#00BB00", "#0000CC"],
    }]


def test_crear_normaliza_colores(client, db_session, editora_user):
    h = {"X-CSRF-Token": login_as(client, editora_user, EDICION)}
    r = client.post(URL, json=CUERPO, headers=h)
    assert r.status_code == 201
    assert r.json()["colors"] == ["#AA0000", "#00BB00", "#0000CC"]
    assert db_session.query(Paleta).count() == 1


def test_crear_requiere_permiso_de_edicion(client, editora_user):
    h = {"X-CSRF-Token": login_as(client, editora_user, LECTURA)}
    assert client.post(URL, json=CUERPO, headers=h).status_code == 403


def test_crear_nombre_repetido_es_409(client, db_session, editora_user):
    _paleta(db_session)
    h = {"X-CSRF-Token": login_as(client, editora_user, EDICION)}
    assert client.post(URL, json=CUERPO, headers=h).status_code == 409


def test_crear_valida_colores(client, editora_user):
    h = {"X-CSRF-Token": login_as(client, editora_user, EDICION)}
    assert client.post(URL, json={**CUERPO, "colors": ["#AA0000"]}, headers=h).status_code == 422
    assert client.post(URL, json={**CUERPO, "colors": ["#AA0000", "rojo"]}, headers=h).status_code == 422


def test_actualizar(client, db_session, editora_user):
    paleta = _paleta(db_session)
    h = {"X-CSRF-Token": login_as(client, editora_user, EDICION)}
    r = client.put(f"{URL}/{paleta.id}", json={**CUERPO, "name": "S_NUEVA", "colors": ["#111111", "#222222"]}, headers=h)
    assert r.status_code == 200
    assert r.json()["name"] == "S_NUEVA"
    assert r.json()["colors"] == ["#111111", "#222222"]


def test_actualizar_con_nombre_de_otra_es_409(client, db_session, editora_user):
    _paleta(db_session, "S_OTRA")
    paleta = _paleta(db_session)
    h = {"X-CSRF-Token": login_as(client, editora_user, EDICION)}
    assert client.put(f"{URL}/{paleta.id}", json={**CUERPO, "name": "S_OTRA"}, headers=h).status_code == 409
    assert client.put(f"{URL}/{paleta.id}", json=CUERPO, headers=h).status_code == 200


def test_actualizar_inexistente_es_404(client, editora_user):
    h = {"X-CSRF-Token": login_as(client, editora_user, EDICION)}
    assert client.put(f"{URL}/999", json=CUERPO, headers=h).status_code == 404


def test_eliminar_libre(client, db_session, editora_user):
    paleta = _paleta(db_session)
    h = {"X-CSRF-Token": login_as(client, editora_user, EDICION)}
    assert client.delete(f"{URL}/{paleta.id}", headers=h).status_code == 200
    assert db_session.query(Paleta).count() == 0


def test_eliminar_en_uso_es_409(client, db_session, editora_user):
    paleta = _paleta(db_session)
    _sld(db_session, editora_user, "s:homicidio", {"tabla": {"paleta": "S_PRUEBA"}})
    h = {"X-CSRF-Token": login_as(client, editora_user, EDICION)}
    r = client.delete(f"{URL}/{paleta.id}", headers=h)
    assert r.status_code == 409
    assert "en uso" in r.json()["detail"]
    assert db_session.query(Paleta).count() == 1


def test_usos_por_nombre_y_por_colores(client, db_session, editora_user):
    _paleta(db_session)
    _paleta(db_session, "S_LIBRE", ("#010101", "#020202"))
    _sld(db_session, editora_user, "s:a", {"tabla": {"paleta": "S_PRUEBA"}, "style_title": "Capa A"})
    _sld(db_session, editora_user, "s:b", {"colors": ["#aa0000", "#00bb00"], "layer_name": "capa_b"})
    _sld(db_session, editora_user, "s:c", {"colors": ["#00bb00", "#aa0000"]})
    _sld(db_session, editora_user, "s:d", {"colors": ["#ffffff", "#000000"]})
    login_as(client, editora_user, LECTURA)
    usos = client.get(f"{URL}/usos").json()["usos"]
    assert list(usos) == ["S_PRUEBA"]
    assert usos["S_PRUEBA"] == [
        {"resource_id": "s:a", "capa": "Capa A"},
        {"resource_id": "s:b", "capa": "capa_b"},
        {"resource_id": "s:c", "capa": "c"},
    ]


def test_usos_toma_el_ultimo_borrador_por_recurso(client, db_session, editora_user):
    _paleta(db_session)
    _sld(db_session, editora_user, "s:a", {"tabla": {"paleta": "S_PRUEBA"}}, "publicado")
    _sld(db_session, editora_user, "s:a", {"colors": ["#ffffff", "#000000"]}, "en_progreso")
    login_as(client, editora_user, LECTURA)
    assert client.get(f"{URL}/usos").json()["usos"] == {}
