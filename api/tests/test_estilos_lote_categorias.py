from __future__ import annotations

from unittest.mock import MagicMock, patch

from app.models.borrador import Borrador
from app.services import borrador_service, estilos_lote, estilos_lote_estilo
from app.services.estilos_lote import sld_de_fila
from app.services.estilos_lote_tabla import interpretar_fila, leer_tabla, paletas_por_nombre
from app.services.sld_parser import parse_sld

PALETAS = paletas_por_nombre([
    {'name': 'S_CINCO', 'tipo': 'secuencial', 'colors': ['#111111', '#222222', '#333333', '#444444', '#555555']},
])
CATEGORIAS = ['Muy bajo', 'Bajo', 'Medio', 'Alto', 'Muy alto']


def _fila(cortes: str, **extra: str) -> dict[str, str]:
    return {
        'capa': 'Marginación', 'nombre_capa_geoserver': 'marginacion:indice', 'campo': 'grado',
        'paleta': 'S_CINCO', 'cortes_rangos': cortes, **extra,
    }


def test_lista_de_texto_es_categorica():
    fila = interpretar_fila(2, _fila("['Muy bajo','Bajo','Medio','Alto','Muy alto']"), PALETAS)
    assert fila.errores == []
    assert fila.categorias == CATEGORIAS
    assert fila.labels == CATEGORIAS
    assert fila.numero_clases == 5
    assert fila.colores == ['#111111', '#222222', '#333333', '#444444', '#555555']
    assert fila.borrador_data()['shape'] == 'categorized'
    assert fila.borrador_data()['categorias'] == CATEGORIAS


def test_sin_corchetes_ni_comillas_tambien():
    fila = interpretar_fila(2, _fila('Muy bajo, Bajo, Medio, Alto, Muy alto'), PALETAS)
    assert fila.categorias == CATEGORIAS


def test_cortes_numericos_siguen_siendo_rangos():
    fila = interpretar_fila(2, _fila('0, 10, 20'), PALETAS)
    assert fila.categorias == []
    assert fila.borrador_data()['shape'] == 'choropleth'


def test_categorias_repetidas_o_colores_de_menos():
    repetidas = interpretar_fila(2, _fila('Alto, alto'), PALETAS)
    assert repetidas.errores == ['Hay categorías repetidas']
    mezcla = interpretar_fila(2, _fila('0, diez, 20'), PALETAS)
    assert mezcla.categorias == []
    colores = interpretar_fila(2, _fila('Bajo, Alto', colores='#000000'), PALETAS)
    assert colores.errores == ['Hay 1 colores y 2 clases']


def test_sld_categorico_compara_cada_valor():
    fila = interpretar_fila(2, _fila("['Muy bajo','Bajo','Medio','Alto','Muy alto']"), PALETAS).to_dict()
    xml = sld_de_fila(fila)
    assert xml.count('<ogc:PropertyIsEqualTo>') == 5
    assert '<ogc:Literal>Muy alto</ogc:Literal>' in xml
    assert '<sld:Title>Muy bajo</sld:Title>' in xml


def test_aprobar_borrador_categorico_sube_su_sld():
    data = interpretar_fila(2, _fila('Bajo, Alto', colores='#000000 #FFFFFF'), PALETAS).borrador_data()
    borrador = Borrador(resource_type='sld', resource_id='marginacion:indice', usuario_id=1,
                        estado='pendiente_revision', data=data)
    dataengine = MagicMock()
    dataengine.query.return_value.filter.return_value.first.return_value = MagicMock(geoserver_workspace='marginacion')
    with patch.object(borrador_service, 'GeoServerClient') as cliente, \
            patch.object(borrador_service, 'notify_tree_changed'):
        cliente.return_value.put_sld.return_value = 'sha'
        borrador_service.apply_borrador(None, dataengine, borrador, 'admin@example.com')
    _ws, _estilo, xml = cliente.return_value.put_sld.call_args.args
    assert xml.count('<ogc:PropertyIsEqualTo>') == 2


def test_reabrir_borrador_categorico_sin_tabla_conserva_categorias():
    data = interpretar_fila(2, _fila('Bajo, Alto', colores='#000000 #FFFFFF'), PALETAS).borrador_data()
    data.pop('tabla', None)
    borrador = Borrador(resource_type='sld', resource_id='marginacion:indice', usuario_id=1, data=data)
    fila = estilos_lote._fila_reconstruida(borrador, {'marginacion': 'marginacion'})
    assert fila['cortes_rangos'] == 'Bajo, Alto'
    reabierta = interpretar_fila(2, fila, PALETAS)
    assert reabierta.errores == []
    assert reabierta.categorias == ['Bajo', 'Alto']


def test_estilo_publicado_categorico_se_reabre_con_sus_categorias():
    fila = interpretar_fila(2, _fila("['Muy bajo','Bajo','Medio','Alto','Muy alto']"), PALETAS).to_dict()
    cliente = MagicMock()
    cliente.get_sld.return_value = sld_de_fila(fila)
    assert parse_sld(cliente.get_sld.return_value).editable is False
    tabla = leer_tabla(estilos_lote_estilo.tabla_de_estilo('marginacion', 'indice', cliente))[0]
    assert tabla['campo'] == 'grado'
    assert tabla['cortes_rangos'] == 'Muy bajo, Bajo, Medio, Alto, Muy alto'
    assert tabla['colores'] == '#111111 #222222 #333333 #444444 #555555'
    assert interpretar_fila(2, tabla, PALETAS).categorias == CATEGORIAS
