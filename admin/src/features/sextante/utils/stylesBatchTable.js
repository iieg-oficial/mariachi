export const SLD_EDIT_PERMISSIONS = [
    'mariachi.mapalab.update',
    'mariachi.mapalab.manage',
    'mariachi.sextante.update',
    'mariachi.sextante.manage',
];

export const TABLE_COLUMNS = [
    'capa',
    'nombre_capa_geoserver',
    'campo',
    'unidades',
    'paleta',
    'tipo',
    'numero_clases',
    'severidad',
    'severidad_2',
    'orientacion_favorable',
    'cortes_rangos',
];

const EXTRA_COLUMNS = ['nombre_estilo', 'colores'];

export const ORIENTATIONS = [
    { value: 'Inferior', icon: '↓', label: 'Menor es mejor' },
    { value: 'Superior', icon: '↑', label: 'Mayor es mejor' },
    { value: 'Central', icon: '◎', label: 'Lo ideal es el centro' },
    { value: '', icon: '–', label: 'Sin juicio' },
];

const OPEN_WORDS = new Set([
    '', 'null', 'none', 'nan', '+', '-', 'y más', 'y mas', 'y menos', 'más', 'mas', 'menos',
    'más de', 'mas de', 'menos de', 'sin límite', 'sin limite', 'abierto', '∞', '-∞', '+∞',
]);
const NOT_ALLOWED = /[^0-9a-záéíóúñ.\-+∞ ]/g;

const quote = (value) => {
    const text = String(value ?? '');
    return /[",\n\t]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
};

const parseCut = (part) => {
    const clean = part.toLowerCase().replaceAll('−', '-').replace(NOT_ALLOWED, '').replace(/\s+/g, ' ').trim();
    if (OPEN_WORDS.has(clean)) return null;
    const number = Number(clean.replaceAll(' ', ''));
    return Number.isFinite(number) ? number : Number.NaN;
};

export const parseCuts = (text) => {
    const parts = String(text ?? '').replace(/[[\]]/g, '').split(',');
    if (parts.every((part) => !part.trim())) return [];
    return parts.map(parseCut);
};

const QUOTES = /^['"“”‘’\s]+|['"“”‘’\s]+$/g;

export const parseCategories = (text) => {
    const parts = String(text ?? '').trim().replace(/^\[|\]$/g, '').split(',').map((part) => part.replace(QUOTES, ''));
    if (parts.length < 2 || parts.some((part) => !part)) return [];
    const cuts = parts.map(parseCut);
    return cuts.every((cut) => Number.isNaN(cut)) ? parts : [];
};

export const formatCuts = (cuts) => `[${cuts.map((c) => (c === null ? 'null' : c)).join(', ')}]`;

const rangeCutsForDisplay = (text) => parseCuts(text).map((c, index) => {
    if (c !== null) return Number.isNaN(c) ? '?' : c;
    return index === 0 ? 'y menos' : 'y más';
});

export const cutsForDisplay = (text) => {
    const categories = parseCategories(text);
    return categories.length ? categories : rangeCutsForDisplay(text);
};

export const cutsForEditing = (text) => cutsForDisplay(text).join(', ');

export const classCount = (text) => parseCategories(text).length || Math.max(parseCuts(text).length - 1, 0);

export const hasZeroClass = (text) => {
    const cuts = parseCuts(text);
    return cuts.length > 2 && cuts[0] !== null && cuts[0] === cuts[1];
};

export const rowsToTable = (rows) => [
    [...TABLE_COLUMNS, ...EXTRA_COLUMNS].join(','),
    ...rows.map((row) => [
        row.nombre,
        `${row.workspace}:${row.layer_name}`,
        row.attribute,
        row.unidades,
        row.paleta,
        row.tipo,
        row.numero_clases,
        row.severidad,
        row.severidad_2,
        row.orientacion,
        row.cortes_texto,
        row.estilo,
        row.colores_propios,
    ].map(quote).join(',')),
].join('\n');

const isHeaderRow = (row) => TABLE_COLUMNS.every((column) => (row[column] || '').trim().toLowerCase() === column);

export const gridToTable = (gridRows) => {
    const rows = gridRows
        .filter((row) => TABLE_COLUMNS.some((column) => (row[column] || '').trim()))
        .filter((row) => !isHeaderRow(row));
    if (!rows.length) return '';
    return [
        TABLE_COLUMNS.join(','),
        ...rows.map((row) => TABLE_COLUMNS.map((column) => quote((row[column] || '').trim())).join(',')),
    ].join('\n');
};

export const updateRow = (rows, fila, changes) => rows.map((row) => (
    row.fila === fila ? { ...row, ...changes } : row
));

export const removeRows = (rows, filas) => rows.filter((row) => !filas.includes(row.fila));

export const severityOf = (paletteName) => {
    const match = /_(SENSIBLE|COMPARATIVA|CRITICA)$/.exec(paletteName || '');
    return match ? match[1] : 'SENSIBLE';
};

export const draftToRow = (draft) => ({
    fila: draft.id,
    nombre: draft.data?.style_title || draft.resource_id,
    alias: draft.resource_id.split(':')[0],
    layer_name: draft.data?.layer_name,
    attribute: draft.data?.attribute,
    unidades: (draft.data?.style_abstract || '').replace(/^Unidades: /, ''),
    cortes: draft.data?.cortes || [],
    categorias: draft.data?.categorias || [],
    labels: draft.data?.labels || [],
    colores: draft.data?.colors || [],
    xml: draft.data?.shape === 'xml' ? draft.data.xml : undefined,
    reemplaza: true,
});

export const isXmlDraft = (draft) => draft.data?.shape === 'xml';

export const emptyGrid = (count = 6) => Array.from({ length: count }, () => ({}));
