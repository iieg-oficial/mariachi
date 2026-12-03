import { useMemo, useState } from 'react';
import { Button, Modal, Popconfirm, Space, Tooltip } from 'antd';
import { ArrowLeftOutlined, DeleteOutlined, EditOutlined, PlusOutlined } from '@ant-design/icons';
import { message } from '@shared/services/message';
import {
    createPalette,
    deletePalette,
    paletteErrorMessage,
    updatePalette,
} from '@features/sextante/api/palettesService';
import usePalettes from '@features/sextante/hooks/usePalettes';
import PaletteCatalog from './PaletteCatalog';
import PaletteForm from './PaletteForm';

export default function PalettesModal({ open, onClose }) {
    const { palettes, usos, reload } = usePalettes();
    const [editing, setEditing] = useState(null);
    const [saving, setSaving] = useState(false);
    const tipos = useMemo(() => [...new Set((palettes || []).map((p) => p.tipo).filter(Boolean))].sort(), [palettes]);

    const save = async (body) => {
        setSaving(true);
        try {
            if (editing.id) await updatePalette(editing.id, body);
            else await createPalette(body);
            message.success('Paleta guardada');
            await reload();
            setEditing(null);
        } catch (err) {
            message.error(paletteErrorMessage(err, 'No se pudo guardar la paleta'));
        } finally {
            setSaving(false);
        }
    };

    const remove = async (palette) => {
        try {
            await deletePalette(palette.id);
            message.success('Paleta eliminada');
            await reload();
        } catch (err) {
            message.error(paletteErrorMessage(err, 'No se pudo eliminar la paleta'));
        }
    };

    const actions = (palette) => {
        const inUse = Boolean(usos[palette.name]?.length);
        return (
            <Space size={0}>
                <Tooltip title="Editar">
                    <Button type="text" size="small" icon={<EditOutlined />} aria-label={`Editar ${palette.name}`} onClick={() => setEditing(palette)} />
                </Tooltip>
                <Popconfirm
                    title="Eliminar la paleta"
                    okText="Eliminar"
                    cancelText="Cancelar"
                    okButtonProps={{ danger: true }}
                    disabled={inUse}
                    onConfirm={() => remove(palette)}
                >
                    <Tooltip title={inUse ? 'En uso, no se puede eliminar' : 'Eliminar'}>
                        <Button type="text" size="small" danger disabled={inUse} icon={<DeleteOutlined />} aria-label={`Eliminar ${palette.name}`} />
                    </Tooltip>
                </Popconfirm>
            </Space>
        );
    };

    const title = editing
        ? (
            <Space>
                <Button type="text" size="small" icon={<ArrowLeftOutlined />} aria-label="Volver a las paletas" onClick={() => setEditing(null)} />
                {editing.id ? 'Editar paleta' : 'Nueva paleta'}
            </Space>
        )
        : 'Paletas';

    return (
        <Modal open={open} title={title} footer={null} onCancel={onClose} width={760} destroyOnHidden afterClose={() => setEditing(null)}>
            {editing ? (
                <PaletteForm key={editing.id ?? 'nueva'} palette={editing} tipos={tipos.length ? tipos : ['secuencial']} saving={saving} onSave={save} />
            ) : (
                <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
                    <Button shape="round" icon={<PlusOutlined />} onClick={() => setEditing({})}>Nueva</Button>
                    <PaletteCatalog palettes={palettes} usos={usos} renderActions={actions} />
                </Space>
            )}
        </Modal>
    );
}
