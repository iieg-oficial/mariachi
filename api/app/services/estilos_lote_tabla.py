from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field

Number = int | float
Cut = Number | None

COLUMNAS_REQUERIDAS = ('capa', 'nombre_capa_geoserver', 'campo', 'cortes_rangos')
ORIENTACIONES_INVERTIDAS = {'superior', 'invertir'}
ABIERTOS = {
    '', 'null', 'none', 'nan', '+', '-', 'y más', 'y mas', 'y menos', 'más', 'mas', 'menos',
    'más de', 'mas de', 'menos de', 'sin límite', 'sin limite', 'abierto', '∞', '-∞', '+∞', 'inf', '-inf',
}
NO_PERMITIDOS = re.compile(r'[^0-9a-záéíóúñ.\-+∞ ]')
NUMERO = re.compile(r'[-+]?(\d+(\.\d*)?|\.\d+)')
COLOR = re.compile(r'#?[0-9a-fA-F]{6}')
NOMBRE_ESTILO = re.compile(r'[A-Za-z0-9_\-]+')
MEZCLA = 'Los cortes mezclan números y texto'
SEVERIDAD = re.compile(r'(SENSIBLE|COMPARATIVA|CRITICA)')
SEVERIDADES = {'SENSIBLE': 'Sensible', 'COMPARATIVA': 'Comparativa', 'CRITICA': 'Crítico'}

DEFAULT_STROKE = {'color': '#FFFFFF', 'width': 0.35, 'opacity': 1.0, 'linejoin': 'bevel'}
DEFAULT_NULL_STYLE = {
    'enabled': True,
    'label': 'Sin dato',
    'stroke': {'color': '#7A7A7A', 'width': 0.35, 'opacity': 1.0, 'linejoin': 'bevel'},
    'background_color': '#FFFFFF',
    'hatch': {
        'well_known_name': 'shape://times',
        'color': '#7A7A7A',
        'size': 7,
        'stroke_width': 1.0,
        'opacity': 1.0,
    },
}


class TablaInvalidaError(ValueError):
    pass


@dataclass
class FilaLote:
    fila: int
    nombre: str
    workspace: str
    layer_name: str
    attribute: str
    unidades: str
    paleta: str
    orientacion: str
    cortes_texto: str = ''
    cortes: list[Cut] = field(default_factory=list)
    categorias: list[str] = field(default_factory=list)
    colores: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    errores: list[str] = field(default_factory=list)
    alias: str | None = None
    reemplaza: bool = False
    estilo: str = ''
    estilo_calculado: str = ''
    colores_propios: str = ''
    predeterminado: bool = True
    tipo: str = ''
    severidad: str = ''
    severidad_2: str = ''

    @property
    def numero_clases(self) -> int:
        if self.categorias:
            return len(self.categorias)
        return max(len(self.cortes) - 1, 0)

    @property
    def style_name(self) -> str:
        return self.estilo or self.estilo_calculado or self.layer_name

    @property
    def resource_id(self) -> str:
        return f'{self.alias}:{self.style_name}'

    def borrador_data(self) -> dict:
        forma = {'shape': 'categorized', 'categorias': self.categorias} if self.categorias else {'shape': 'choropleth'}
        return {
            **forma,
            'layer_name': self.layer_name,
            'style_title': self.nombre,
            'style_abstract': f'Unidades: {self.unidades}' if self.unidades else '',
            'attribute': self.attribute,
            'cortes': self.cortes,
            'labels': self.labels,
            'colors': self.colores,
            'stroke': dict(DEFAULT_STROKE),
            'null_style': dict(DEFAULT_NULL_STYLE),
            'default_style': self.predeterminado,
            'origen': 'lote',
            'tabla': self.fila_tabla(),
        }

    def fila_tabla(self) -> dict[str, str]:
        return {
            'capa': self.nombre,
            'nombre_capa_geoserver': f'{self.workspace}:{self.layer_name}',
            'campo': self.attribute,
            'unidades': self.unidades,
            'paleta': self.paleta,
            'tipo': self.tipo,
            'numero_clases': str(self.numero_clases or ''),
            'severidad': self.severidad,
            'severidad_2': self.severidad_2,
            'orientacion_favorable': self.orientacion,
            'cortes_rangos': self.cortes_texto,
            'nombre_estilo': self.estilo,
            'colores': self.colores_propios,
        }

    def to_dict(self) -> dict:
        return {
            'fila': self.fila,
            'nombre': self.nombre,
            'workspace': self.workspace,
            'alias': self.alias,
            'layer_name': self.layer_name,
            'style_name': self.style_name,
            'estilo': self.estilo,
            'predeterminado': self.predeterminado,
            'colores_propios': self.colores_propios,
            'attribute': self.attribute,
            'unidades': self.unidades,
            'paleta': self.paleta,
            'tipo': self.tipo,
            'numero_clases': self.numero_clases,
            'severidad': self.severidad,
            'severidad_2': self.severidad_2,
            'orientacion': self.orientacion,
            'cortes_texto': self.cortes_texto,
            'cortes': self.cortes,
            'categorias': self.categorias,
            'colores': self.colores,
            'labels': self.labels,
            'errores': self.errores,
            'reemplaza': self.reemplaza,
        }


def leer_tabla(texto: str) -> list[dict[str, str]]:
    contenido = (texto or '').lstrip('﻿').strip()
    if not contenido:
        raise TablaInvalidaError('La tabla está vacía')
    primera = contenido.splitlines()[0]
    delimitador = '\t' if '\t' in primera else ','
    lector = csv.DictReader(io.StringIO(contenido), delimiter=delimitador)
    columnas = {(c or '').strip().lower() for c in (lector.fieldnames or [])}
    faltan = [c for c in COLUMNAS_REQUERIDAS if c not in columnas]
    if faltan:
        raise TablaInvalidaError(f'Faltan columnas: {", ".join(faltan)}')
    filas = []
    for fila in lector:
        limpia = {(k or '').strip().lower(): (v or '').strip() for k, v in fila.items() if k}
        if any(limpia.values()):
            filas.append(limpia)
    if not filas:
        raise TablaInvalidaError('La tabla no tiene filas')
    return filas


def _numero(texto: str) -> Number:
    valor = float(texto)
    return int(valor) if valor.is_integer() else valor


def _corte(parte: str) -> Cut:
    limpia = ' '.join(NO_PERMITIDOS.sub('', parte.lower().replace('−', '-')).split())
    if limpia in ABIERTOS:
        return None
    sin_espacios = limpia.replace(' ', '')
    if NUMERO.fullmatch(sin_espacios):
        return _numero(sin_espacios)
    raise ValueError(parte.strip())


def leer_cortes(texto: str) -> list[Cut]:
    partes = (texto or '').strip().strip('[]').split(',')
    if [p.strip() for p in partes] == ['']:
        return []
    return [_corte(p) for p in partes]


def leer_categorias(texto: str) -> list[str]:
    partes = [p.strip().strip('\'"“”‘’').strip() for p in (texto or '').strip().strip('[]').split(',')]
    if any(not p for p in partes):
        raise ValueError('Hay una categoría vacía')
    if any(NUMERO.fullmatch(p.replace(' ', '')) for p in partes):
        raise ValueError(MEZCLA)
    if len({p.lower() for p in partes}) != len(partes):
        raise ValueError('Hay categorías repetidas')
    if len(partes) < 2:
        raise ValueError('Se necesitan al menos dos categorías')
    return partes


def leer_colores(texto: str) -> list[str]:
    partes = [p for p in re.split(r'[\s,;]+', (texto or '').strip()) if p]
    for parte in partes:
        if not COLOR.fullmatch(parte):
            raise ValueError(parte)
    return ['#' + p.lstrip('#').upper() for p in partes]


def validar_cortes(cortes: list[Cut]) -> list[str]:
    if len(cortes) < 3:
        return ['Faltan cortes: se necesitan al menos dos clases']
    if any(c is None for c in cortes[1:-1]):
        return ['Un corte vacío solo puede ir al principio o al final']
    numeros = [c for c in cortes if c is not None]
    if len(numeros) > 2 and numeros[0] == numeros[1] == numeros[2]:
        return ['Solo el primer corte se puede repetir']
    for i in range(1, len(numeros)):
        repetido_inicial = i == 1 and numeros[0] == numeros[1]
        if numeros[i] < numeros[i - 1] or (numeros[i] == numeros[i - 1] and not repetido_inicial):
            return ['Los cortes deben ir de menor a mayor']
    return []


def formato_numero(x: Number) -> str:
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    if isinstance(x, int):
        return f'{x:,}'.replace(',', ' ')
    entero, _, decimales = f'{x:.10f}'.rstrip('0').partition('.')
    signo = '-' if entero.startswith('-') else ''
    miles = f'{int(entero.lstrip("-") or 0):,}'.replace(',', ' ')
    return f'{signo}{miles}' + (f'.{decimales}' if decimales else '')


def generar_labels(cortes: list[Cut], unidades: str) -> list[str]:
    sufijo = ' %' if unidades.strip() == '%' else ''
    cero_aparte = cortes[0] is not None and cortes[0] == cortes[1]
    ultima_abierta = cortes[-1] is None
    n = len(cortes) - 1
    labels = []
    for k in range(n):
        a, b = cortes[k], cortes[k + 1]
        if a is None:
            texto = f'< {formato_numero(b)}'
        elif cero_aparte and k == 0:
            texto = formato_numero(a)
        elif ultima_abierta and k == n - 1:
            texto = f'> {formato_numero(a)}'
        else:
            texto = f'{formato_numero(a)} a {formato_numero(b)}'
        labels.append(texto + sufijo)
    return labels


def paletas_por_nombre(paletas: list[dict]) -> dict[str, dict]:
    return {p['name']: p for p in paletas}


def interpretar_fila(numero: int, fila: dict[str, str], paletas: dict[str, dict]) -> FilaLote:
    workspace, _, layer_name = fila.get('nombre_capa_geoserver', '').partition(':')
    resultado = FilaLote(
        fila=numero,
        nombre=fila.get('capa', ''),
        workspace=workspace.strip(),
        layer_name=layer_name.strip(),
        attribute=fila.get('campo', ''),
        unidades=fila.get('unidades', ''),
        paleta=fila.get('paleta', ''),
        orientacion=fila.get('orientacion_favorable', ''),
        cortes_texto=fila.get('cortes_rangos', ''),
        estilo=fila.get('nombre_estilo', ''),
        colores_propios=fila.get('colores', ''),
        tipo=fila.get('tipo', ''),
        severidad=fila.get('severidad', ''),
        severidad_2=fila.get('severidad_2', ''),
    )
    if not resultado.nombre:
        resultado.errores.append('Falta el nombre de la capa')
    if not resultado.workspace or not resultado.layer_name:
        resultado.errores.append('nombre_capa_geoserver debe ser workspace:capa')
    if not resultado.attribute:
        resultado.errores.append('Falta el campo')
    if resultado.estilo and not NOMBRE_ESTILO.fullmatch(resultado.estilo):
        resultado.errores.append('El nombre del estilo solo admite letras sin acento, números, _ y -')
    try:
        resultado.cortes = leer_cortes(fila.get('cortes_rangos', ''))
    except ValueError as exc:
        try:
            resultado.categorias = leer_categorias(fila.get('cortes_rangos', ''))
        except ValueError as exc_categorias:
            motivo = str(exc_categorias)
            resultado.errores.append(f'No entiendo el corte «{exc}»' if motivo == MEZCLA else motivo)
            return resultado
        resultado.labels = list(resultado.categorias)
        _resolver_colores(resultado, paletas)
        return resultado
    errores_cortes = validar_cortes(resultado.cortes)
    resultado.errores.extend(errores_cortes)
    if not errores_cortes:
        resultado.labels = generar_labels(resultado.cortes, resultado.unidades)
    _resolver_colores(resultado, paletas)
    return resultado


def _resolver_colores(fila: FilaLote, paletas: dict[str, dict]) -> None:
    clases = fila.numero_clases
    if fila.colores_propios:
        fila.tipo = 'personalizada'
        _colores_propios(fila, clases)
        return
    paleta = paletas.get(fila.paleta)
    if paleta is None:
        fila.errores.append(f'La paleta «{fila.paleta}» no existe' if fila.paleta else 'Faltan los colores')
        return
    _describir_paleta(fila, paleta)
    orientacion = fila.orientacion.strip().lower()
    if clases < 1:
        return
    colores = list(paleta.get('colors') or [])
    if len(colores) < clases:
        fila.errores.append(f'La paleta tiene {len(colores)} colores y hay {clases} clases')
        return
    colores = colores[:clases]
    fila.colores = list(reversed(colores)) if orientacion in ORIENTACIONES_INVERTIDAS else colores


def _describir_paleta(fila: FilaLote, paleta: dict) -> None:
    fila.tipo = paleta.get('tipo') or fila.tipo
    lados = [SEVERIDADES[s] for s in SEVERIDAD.findall(fila.paleta.upper())]
    if not lados:
        return
    fila.severidad = lados[0]
    fila.severidad_2 = lados[1] if len(lados) > 1 else ''


def _colores_propios(fila: FilaLote, clases: int) -> None:
    try:
        colores = leer_colores(fila.colores_propios)
    except ValueError as exc:
        fila.errores.append(f'El color «{exc}» no es válido')
        return
    if clases >= 1 and len(colores) != clases:
        fila.errores.append(f'Hay {len(colores)} colores y {clases} clases')
        return
    fila.colores = colores
