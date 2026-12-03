const NAME_COLUMNS = ['palette_name', 'paleta', 'nombre', 'name'];
const LIST_COLUMNS = ['colores', 'colors'];
const HEX = /^[0-9a-f]{1,6}$/i;

const detectDelimiter = (line) => ['\t', ';', ','].find((d) => line.includes(d)) || ',';

export const parseCsv = (text) => {
    const source = String(text ?? '').replace(/^\uFEFF/, '');
    const delimiter = detectDelimiter(source.split('\n')[0] || '');
    const rows = [];
    let row = [];
    let cell = '';
    let quoted = false;
    for (let i = 0; i < source.length; i += 1) {
        const char = source[i];
        if (quoted) {
            if (char === '"' && source[i + 1] === '"') {
                cell += '"';
                i += 1;
            } else if (char === '"') {
                quoted = false;
            } else {
                cell += char;
            }
        } else if (char === '"') {
            quoted = true;
        } else if (char === delimiter) {
            row.push(cell);
            cell = '';
        } else if (char === '\n' || char === '\r') {
            if (char === '\r' && source[i + 1] === '\n') i += 1;
            row.push(cell);
            rows.push(row);
            row = [];
            cell = '';
        } else {
            cell += char;
        }
    }
    if (cell || row.length) rows.push([...row, cell]);
    return rows.filter((r) => r.some((c) => c.trim()));
};

export const normalizeHex = (value) => {
    const clean = String(value ?? '').trim().replace(/^#/, '').replace(/\.0+$/, '');
    return HEX.test(clean) ? `#${clean.padStart(6, '0').toUpperCase()}` : null;
};

const EXACT_HEX = /^[0-9a-f]{6}$/i;

export const oklabToHex = (L, a, b) => {
    const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
    const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
    const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
    const linear = [
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
    ];
    const channels = linear.map((c) => {
        const clamped = Math.min(1, Math.max(0, c));
        const gamma = clamped <= 0.0031308 ? 12.92 * clamped : 1.055 * clamped ** (1 / 2.4) - 0.055;
        return Math.round(Math.min(1, Math.max(0, gamma)) * 255);
    });
    return `#${channels.map((c) => c.toString(16).padStart(2, '0')).join('').toUpperCase()}`;
};

const tableHex = (raw, oklab) => {
    const clean = String(raw ?? '').trim().replace(/^#/, '');
    if (EXACT_HEX.test(clean)) return `#${clean.toUpperCase()}`;
    if (oklab) {
        const values = oklab.map((cell) => parseFloat(String(cell ?? '').replace(',', '.')));
        if (values.every(Number.isFinite)) return oklabToHex(...values);
    }
    return normalizeHex(raw);
};

const splitColors = (text) => String(text ?? '').split(/[\s,;]+/).map(normalizeHex);

export const readPaletteTable = (text) => {
    const [header = [], ...body] = parseCsv(text);
    const columns = header.map((c) => c.trim().toLowerCase());
    const nameAt = columns.findIndex((c) => NAME_COLUMNS.includes(c));
    const hexAt = columns.indexOf('hex');
    const listAt = columns.findIndex((c) => LIST_COLUMNS.includes(c));
    const stepAt = columns.indexOf('step');
    const oklabAt = ['oklab_l', 'oklab_a', 'oklab_b'].map((c) => columns.indexOf(c));
    const hasOklab = oklabAt.every((i) => i >= 0);
    if (nameAt < 0 || (hexAt < 0 && listAt < 0)) return { palettes: [], descartadas: [] };
    const palettes = new Map();
    body.forEach((cells, index) => {
        const name = (cells[nameAt] || '').trim();
        if (!name) return;
        const entries = palettes.get(name) || [];
        if (hexAt >= 0) {
            entries.push({ step: Number(cells[stepAt]) || index, hex: tableHex(cells[hexAt], hasOklab && oklabAt.map((i) => cells[i])) });
        } else {
            splitColors(cells[listAt]).forEach((hex, step) => entries.push({ step, hex }));
        }
        palettes.set(name, entries);
    });
    const all = [...palettes.entries()].map(([name, entries]) => ({
        name,
        colors: [...entries].sort((a, b) => a.step - b.step).map((e) => e.hex),
    }));
    return {
        palettes: all.filter((palette) => palette.colors.length && palette.colors.every(Boolean)),
        descartadas: all.filter((palette) => palette.colors.some((c) => !c)).map((palette) => palette.name),
    };
};

export const parsePaletteTable = (text) => readPaletteTable(text).palettes;
