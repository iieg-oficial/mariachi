import { useMemo, useState } from 'react';
import { Button, Modal, Segmented, Space, Tooltip, Typography } from 'antd';
import { ArrowLeftOutlined, BgColorsOutlined } from '@ant-design/icons';
import { message } from '@shared/services/message';
import usePalettes from '@features/sextante/hooks/usePalettes';
import PaletteCatalog from '@features/sextante/components/palettes/PaletteCatalog';
import { classCount, severityOf } from '@features/sextante/utils/stylesBatchTable';
import CustomRamp from './CustomRamp';
import PaletteDropArea from './PaletteDropArea';
import PaletteFile, { PALETTE_FILE } from './PaletteFile';

const { Text } = Typography;

const SEVERITIES = [
    { value: 'SENSIBLE', label: 'Sensible' },
    { value: 'COMPARATIVA', label: 'Comparativa' },
    { value: 'CRITICA', label: 'Crítica' },
];

const TITLES = { propia: 'Colores personalizados', archivo: 'Cargar de archivo' };

const familyName = (name) => name
    .replace(/^S_/, '')
    .replace(/_(\d+|\/)_(SENSIBLE|COMPARATIVA|CRITICA)$/, '')
    .replace(/^D_\d+_/, '')
    .replaceAll('_S_', ' · ')
    .replaceAll('_', ' ')
    .toLowerCase();

export default function PaletteModal({ row, onPick, onClose }) {
    const { palettes, usos } = usePalettes();
    const [severity, setSeverity] = useState(severityOf(row?.paleta));
    const [mode, setMode] = useState(row?.colores_propios ? 'propia' : 'catalogo');
    const [custom, setCustom] = useState(() => (row?.colores_propios ? row.colores : []));
    const [customKey, setCustomKey] = useState(0);
    const [file, setFile] = useState(null);
    const [dragging, setDragging] = useState(false);

    const classes = row ? classCount(row.cortes_texto) : 0;
    const diverging = row?.orientacion === 'Central';

    const subset = useMemo(() => (palette) => {
        if (palette.colors.length < classes) return false;
        if (diverging) return palette.tipo === 'divergente';
        return palette.tipo !== 'divergente' && palette.name.endsWith(`_${severity}`)
            && (palette.n_classes === null || palette.n_classes === classes);
    }, [classes, diverging, severity]);

    const openCustom = (colors) => {
        setCustom(colors);
        setCustomKey((k) => k + 1);
        setMode('propia');
    };

    const takeFile = (picked) => {
        if (!PALETTE_FILE.test(picked.name)) {
            message.error('Elige un Excel (.xlsx) o un CSV');
            return;
        }
        setFile(picked);
        setMode('archivo');
    };

    const drop = (event) => {
        event.preventDefault();
        setDragging(false);
        const dropped = event.dataTransfer?.files?.[0];
        if (dropped) takeFile(dropped);
    };

    const dropZone = {
        onDragOver: (event) => {
            event.preventDefault();
            setDragging(true);
        },
        onDragLeave: (event) => {
            if (!event.currentTarget.contains(event.relatedTarget)) setDragging(false);
        },
        onDrop: drop,
    };

    const catalog = (
        <>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
                {diverging
                    ? <Text type="secondary">Dos lados</Text>
                    : <Segmented options={SEVERITIES} value={severity} onChange={setSeverity} />}
                <Tooltip title="Crear una paleta personalizada">
                    <Button
                        shape="circle"
                        icon={<BgColorsOutlined />}
                        aria-label="Crear una paleta personalizada"
                        onClick={() => openCustom(row?.colores || [])}
                    />
                </Tooltip>
            </div>
            <PaletteCatalog
                palettes={palettes}
                usos={usos}
                subset={subset}
                selected={row?.colores_propios ? undefined : row?.paleta}
                labelOf={(palette) => familyName(palette.name)}
                maxColors={classes}
                showTipo={false}
                emptyText={`No hay colores de ${classes} clases con esa severidad`}
                onPick={(palette) => onPick({ paleta: palette.name, colores_propios: '' })}
            />
            <PaletteDropArea dragging={dragging} onFile={takeFile} />
        </>
    );

    const title = mode === 'catalogo'
        ? row?.nombre
        : (
            <Space>
                <Button type="text" size="small" icon={<ArrowLeftOutlined />} aria-label="Volver al catálogo" onClick={() => setMode('catalogo')} />
                {TITLES[mode]}
            </Space>
        );

    return (
        <Modal open={Boolean(row)} title={title} footer={null} onCancel={onClose} width={720} destroyOnHidden>
            <div
                {...dropZone}
                data-testid="palette-drop"
                style={{ display: 'grid', gap: 16 }}
            >
                {mode === 'catalogo' && catalog}
                {mode === 'propia' && <CustomRamp key={customKey} initial={custom} classes={classes} onPick={onPick} />}
                {mode === 'archivo' && file && <PaletteFile file={file} classes={classes} onChoose={openCustom} />}
            </div>
        </Modal>
    );
}
