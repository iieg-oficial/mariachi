import { useMemo, useState } from 'react';
import { Empty, Input, Segmented, Select, Spin } from 'antd';
import { SearchOutlined } from '@ant-design/icons';
import ColorRamp from '@features/sextante/components/stylesBatch/ColorRamp';
import { PaletteGrid, PaletteTile } from '@features/sextante/components/stylesBatch/PaletteTile';
import PaletteUsage from './PaletteUsage';

const ALL = '';
const USE_OPTIONS = [
    { value: ALL, label: 'Todas' },
    { value: 'uso', label: 'En uso' },
    { value: 'libre', label: 'Sin uso' },
];

const identity = (palette) => palette.name;

export default function PaletteCatalog({
    palettes,
    usos = {},
    subset,
    selected,
    onPick,
    renderActions,
    labelOf = identity,
    maxColors,
    showTipo = true,
    emptyText = 'No hay paletas con esos filtros',
}) {
    const [search, setSearch] = useState('');
    const [tipo, setTipo] = useState(ALL);
    const [uso, setUso] = useState(ALL);

    const base = useMemo(() => (palettes || []).filter((p) => (subset ? subset(p) : true)), [palettes, subset]);
    const tipos = useMemo(() => [...new Set(base.map((p) => p.tipo).filter(Boolean))].sort(), [base]);

    const visible = useMemo(() => {
        const needle = search.trim().toLowerCase();
        return base.filter((p) => (
            (!needle || p.name.toLowerCase().includes(needle) || labelOf(p).toLowerCase().includes(needle))
            && (!tipo || p.tipo === tipo)
            && (!uso || (uso === 'uso') === Boolean(usos[p.name]?.length))
        ));
    }, [base, search, tipo, uso, usos, labelOf]);

    return (
        <>
            <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 }}>
                <Input
                    allowClear
                    value={search}
                    onChange={(event) => setSearch(event.target.value)}
                    prefix={<SearchOutlined />}
                    placeholder="Buscar paleta"
                    aria-label="Buscar paleta"
                    style={{ flex: '1 1 180px', minWidth: 160 }}
                />
                {showTipo && tipos.length > 1 && (
                    <Select
                        value={tipo}
                        onChange={setTipo}
                        aria-label="Tipo"
                        style={{ minWidth: 140 }}
                        options={[{ value: ALL, label: 'Todos los tipos' }, ...tipos.map((t) => ({ value: t, label: t }))]}
                    />
                )}
                <Segmented options={USE_OPTIONS} value={uso} onChange={setUso} aria-label="Uso" />
            </div>
            {palettes === null && <Spin />}
            {palettes !== null && visible.length === 0 && <Empty description={emptyText} />}
            <PaletteGrid>
                {visible.map((palette) => (
                    <div key={palette.id ?? palette.name} style={{ position: 'relative', display: 'grid' }}>
                        <PaletteTile
                            label={labelOf(palette)}
                            selected={palette.name === selected}
                            onClick={() => onPick?.(palette)}
                            meta={<PaletteUsage uses={usos[palette.name]} />}
                        >
                            <ColorRamp colors={maxColors ? palette.colors.slice(0, maxColors) : palette.colors} stretch />
                        </PaletteTile>
                        {renderActions && (
                            <div style={{ position: 'absolute', right: 6, bottom: 4, display: 'flex' }}>
                                {renderActions(palette)}
                            </div>
                        )}
                    </div>
                ))}
            </PaletteGrid>
        </>
    );
}
