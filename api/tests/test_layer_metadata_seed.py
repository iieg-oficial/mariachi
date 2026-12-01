import re

import pytest
from sqlalchemy import JSON, CheckConstraint, MetaData, create_engine, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy.schema import DefaultClause

from app.models.layer import Layer, Workspace
from app.models.layer_metadata import LayerMetadata
from app.schemas.layer import LayerCreate, LayerUpdate
from app.services import layer_service
from app.services.layer_metadata_seed import ensure_layer_metadata


def _ddl_sqlite() -> MetaData:
    md = MetaData()
    for modelo in (Workspace, Layer, LayerMetadata):
        tabla = modelo.__table__.to_metadata(md)
        for restriccion in [c for c in tabla.constraints if isinstance(c, CheckConstraint)]:
            tabla.constraints.discard(restriccion)
        for col in tabla.columns:
            if isinstance(col.type, (ARRAY, JSONB)):
                col.type = JSON()
            arg = getattr(col.server_default, 'arg', None)
            if arg is not None and not isinstance(arg, str):
                limpio = re.sub(r'\bNOW\(\)', 'CURRENT_TIMESTAMP', str(arg), flags=re.IGNORECASE)
                col.server_default = DefaultClause(text(limpio))
    return md


_engine = create_engine('sqlite:///:memory:', connect_args={'check_same_thread': False}, poolclass=StaticPool)
with _engine.connect() as _c:
    _c.execute(text("ATTACH DATABASE ':memory:' AS mapalab"))
    _c.commit()
_MD = _ddl_sqlite()
_Session = sessionmaker(bind=_engine, autoflush=False, autocommit=False)

ARBOL = [
    ('salud', None, 'Salud', 'tema'),
    ('oferta', 'salud', 'Oferta e infraestructura', 'category'),
    ('establecimientos', 'oferta', 'Establecimientos de salud', 'group'),
    ('primer-nivel', 'establecimientos', 'Primer nivel', 'label'),
    ('economia', None, 'Economía', 'tema'),
    ('cultivos', 'economia', 'Clasificador de cultivos IIEG', 'group'),
    ('pueblos', None, 'Pueblos indígenas', 'category'),
]


@pytest.fixture()
def de():
    _MD.create_all(bind=_engine)
    s = _Session()
    s.add_all([
        Workspace(alias='salud', geoserver_workspace='salud', db_schema='salud'),
        Workspace(alias='economia', geoserver_workspace='economia', db_schema='economia'),
        Workspace(alias='seguridad', geoserver_workspace='seguridad_y_proteccion_ciudadana', db_schema='seguridad'),
    ])
    s.add_all([Layer(id=i, parent_id=p, label=lbl, node_type=t) for i, p, lbl, t in ARBOL])
    s.commit()
    try:
        yield s
    finally:
        s.close()
        _MD.drop_all(bind=_engine)


def _hoja(id_: str, padre: str, label: str, ws: str, capa: str, cql: str = '') -> LayerCreate:
    return LayerCreate(
        id=id_, parent_id=padre, label=label, node_type='leaf',
        workspace_alias=ws, geoserver_layer=capa, cql_filter=cql, geometry_type='point',
    )


def _crear(de, hoja: LayerCreate) -> Layer:
    return layer_service.create_layer(de, hoja, 'test', skip_geoserver_validation=True)


class TestFichaAlCrear:
    def test_hoja_suelta_crea_ficha_con_su_label(self, de):
        _crear(de, _hoja('loc', 'pueblos', 'Localidades indígenas', 'salud', 'localidades'))
        ficha = de.get(LayerMetadata, 'salud:localidades')
        assert ficha.layer_name_usuario == 'Localidades indígenas'
        assert ficha.layer_name_db == 'localidades'
        assert ficha.workspace == 'salud'

    def test_opciones_de_cultivos_comparten_una_ficha_con_nombre_del_grupo(self, de):
        for cultivo in ('Agave', 'Maíz', 'Mango'):
            _crear(de, _hoja(f'c-{cultivo}', 'cultivos', cultivo, 'economia', 'cultivos', f"prediccion = '{cultivo}'"))
        fichas = de.query(LayerMetadata).all()
        assert [f.layer_key for f in fichas] == ['economia:cultivos']
        assert fichas[0].layer_name_usuario == 'Clasificador de cultivos IIEG'

    def test_salud_salta_el_label_y_toma_el_grupo(self, de):
        _crear(de, _hoja('imss', 'primer-nivel', 'IMSS', 'salud', 'unidades_salud', "nombre_institucion = 'IMSS'"))
        assert de.get(LayerMetadata, 'salud:unidades_salud').layer_name_usuario == 'Establecimientos de salud'

    def test_no_pisa_una_ficha_existente(self, de):
        de.add(LayerMetadata(layer_key='economia:cultivos', layer_name_usuario='Cultivos', descripcion='ya capturada'))
        de.flush()
        _crear(de, _hoja('c-agave', 'cultivos', 'Agave', 'economia', 'cultivos'))
        ficha = de.get(LayerMetadata, 'economia:cultivos')
        assert (ficha.layer_name_usuario, ficha.descripcion) == ('Cultivos', 'ya capturada')

    def test_usa_el_workspace_de_geoserver_no_el_alias(self, de):
        _crear(de, _hoja('robo', 'pueblos', 'Robo', 'seguridad', 'robo_negocio'))
        assert de.get(LayerMetadata, 'seguridad_y_proteccion_ciudadana:robo_negocio') is not None
        assert de.get(LayerMetadata, 'seguridad:robo_negocio') is None

    @pytest.mark.parametrize('nodo', ['salud', 'oferta', 'establecimientos', 'primer-nivel'])
    def test_nodos_que_no_son_hoja_no_crean_ficha(self, de, nodo):
        assert ensure_layer_metadata(de, de.get(Layer, nodo), 'test') is False
        assert de.query(LayerMetadata).count() == 0


class TestFichaAlEditarYRestaurar:
    def test_cambiar_la_capa_crea_la_ficha_nueva(self, de):
        hoja = _crear(de, _hoja('loc', 'pueblos', 'Localidades', 'salud', 'localidades'))
        layer_service.update_layer(
            de, hoja, LayerUpdate(geoserver_layer='localidades_2025'), 'test', skip_geoserver_validation=True,
        )
        assert de.get(LayerMetadata, 'salud:localidades_2025') is not None

    def test_restaurar_crea_la_ficha_si_falta(self, de):
        hoja = Layer(
            id='vieja', parent_id='pueblos', label='Vieja', node_type='leaf',
            workspace_alias='salud', geoserver_layer='vieja',
        )
        de.add(hoja)
        de.flush()
        layer_service.soft_delete_layer(de, hoja, 'test')
        layer_service.restore_layer(de, hoja, 'test')
        assert de.get(LayerMetadata, 'salud:vieja') is not None
