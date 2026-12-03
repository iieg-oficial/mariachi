from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.layer import Layer
from app.models.layer_metadata import LayerMetadata
from app.services.layer_keys import canonical_layer_key


def _nombre_para_ficha(session: Session, layer: Layer) -> str:
    padre_id = layer.parent_id
    vistos: set[str] = set()
    while padre_id and padre_id not in vistos:
        vistos.add(padre_id)
        padre = session.get(Layer, padre_id)
        if padre is None:
            break
        if padre.node_type == 'group':
            return padre.label
        if padre.node_type != 'label':
            break
        padre_id = padre.parent_id
    return layer.label


def ensure_layer_metadata(session: Session, layer: Layer, updated_by: str | None) -> bool:
    if layer.node_type != 'leaf' or not layer.workspace_alias or not layer.geoserver_layer:
        return False
    layer_key = canonical_layer_key(session, f'{layer.workspace_alias}:{layer.geoserver_layer}')
    if session.get(LayerMetadata, layer_key) is not None:
        return False
    session.add(LayerMetadata(
        layer_key=layer_key,
        workspace=layer_key.split(':', 1)[0],
        layer_name_db=layer.geoserver_layer,
        layer_name_usuario=_nombre_para_ficha(session, layer),
        updated_by=updated_by,
    ))
    session.flush()
    return True
