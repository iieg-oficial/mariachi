import { useEffect, useMemo, useState } from 'react';
import { Button, Space, Spin, Typography } from 'antd';
import useIsMobile from '@shared/hooks/useIsMobile';
import { fetchDraftImage } from '@features/sextante/api/stylesBatchService';
import { clearPreviewCache } from '@features/sextante/hooks/useStylePreview';
import { draftToRow } from '@features/sextante/utils/stylesBatchTable';
import { MapImage } from './PreviewCard';

const { Text } = Typography;

function DraftImage({ id, part, caption, minHeight }) {
    const [state, setState] = useState({ src: null, failed: false, intento: 0 });
    useEffect(() => {
        let activo = true;
        let url = null;
        fetchDraftImage(id, part)
            .then((src) => { url = src; if (activo) setState((s) => ({ ...s, src, failed: false })); })
            .catch(() => { if (activo) setState((s) => ({ ...s, failed: true })); });
        return () => {
            activo = false;
            if (url) URL.revokeObjectURL(url);
        };
    }, [id, part, state.intento]);
    const retry = () => setState((s) => ({ src: null, failed: false, intento: s.intento + 1 }));
    return (
        <Space orientation="vertical" size={4} style={{ width: '100%' }}>
            <Text type="secondary" style={{ fontSize: 12, textTransform: 'uppercase' }}>{caption}</Text>
            <div style={{ minHeight, display: 'grid', placeItems: 'center' }}>
                {state.failed && (
                    <Space orientation="vertical" align="center" size={4}>
                        <Text type="secondary">No se pudo pintar el borrador</Text>
                        <Button size="small" shape="round" onClick={retry}>Reintentar</Button>
                    </Space>
                )}
                {!state.failed && !state.src && <Spin />}
                {state.src && <img src={state.src} alt={caption} style={{ maxWidth: '100%', height: 'auto' }} />}
            </div>
        </Space>
    );
}

export default function DraftPreview({ borrador }) {
    const { isMobile } = useIsMobile();
    const row = useMemo(() => draftToRow(borrador), [borrador]);
    useEffect(() => clearPreviewCache, []);
    if (!row.layer_name) {
        return <Text type="secondary">Este borrador no dice a qué capa aplica: no hay vista previa.</Text>;
    }
    const columns = isMobile ? 'minmax(0, 1fr)' : 'minmax(0, 1fr) minmax(0, 1fr) auto';
    return (
        <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
            <Text type="secondary" style={{ fontFamily: 'monospace', fontSize: 12 }}>{borrador.resource_id}</Text>
            <div style={{ display: 'grid', gridTemplateColumns: columns, gap: 16, alignItems: 'start' }}>
                <MapImage alias={row.alias} layerName={row.layer_name} row={null} caption="Hoy en el visor" />
                <DraftImage id={borrador.id} part="mapa" caption="Este borrador" minHeight={200} />
                <DraftImage id={borrador.id} part="leyenda" caption="Leyenda" minHeight={60} />
            </div>
        </Space>
    );
}
