import { useState } from 'react';
import { Form, Input, Select, Space } from 'antd';
import CustomRamp from '@features/sextante/components/stylesBatch/CustomRamp';

const SEVERITIES = ['SENSIBLE', 'COMPARATIVA', 'CRITICA'];

export default function PaletteForm({ palette, tipos, saving, onSave }) {
    const [name, setName] = useState(palette?.name || '');
    const [tipo, setTipo] = useState(palette?.tipo || tipos[0]);
    const [severidad, setSeveridad] = useState(palette?.severidad || undefined);

    const save = ({ colores_propios: joined }) => {
        const colors = joined.split(' ');
        onSave({ name: name.trim(), tipo, severidad: severidad || null, n_classes: colors.length, colors });
    };

    return (
        <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
            <Form layout="vertical" requiredMark={false}>
                <Form.Item label="Nombre" required validateStatus={name.trim() ? '' : 'error'}>
                    <Input value={name} onChange={(event) => setName(event.target.value)} maxLength={120} aria-label="Nombre" />
                </Form.Item>
                <Space wrap size="middle">
                    <Form.Item label="Tipo">
                        <Select
                            value={tipo}
                            onChange={setTipo}
                            aria-label="Tipo"
                            style={{ minWidth: 180 }}
                            options={tipos.map((t) => ({ value: t, label: t }))}
                        />
                    </Form.Item>
                    <Form.Item label="Severidad">
                        <Select
                            allowClear
                            value={severidad}
                            onChange={setSeveridad}
                            placeholder="Ninguna"
                            aria-label="Severidad"
                            style={{ minWidth: 180 }}
                            options={SEVERITIES.map((s) => ({ value: s, label: s }))}
                        />
                    </Form.Item>
                </Space>
            </Form>
            <CustomRamp
                initial={palette?.colors}
                onPick={(picked) => name.trim() && tipo && save(picked)}
                submitLabel="Guardar"
                busy={saving}
            />
        </Space>
    );
}
