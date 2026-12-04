import { Button, Form, Select, Space, Tag, Tooltip, Typography } from 'antd';
import { terminosAutomaticos, variantesDe, esRepetida } from '@features/mapalab-layers/helpers/terminosAutomaticos';

const { Text } = Typography;

const normalizeTags = (values) => (
    Array.isArray(values)
        ? Array.from(new Set(values.map((v) => String(v).toLowerCase().trim()).filter(Boolean)))
        : values
);

export default function SearchTagsField({ form, label, ancestors }) {
    const tags = Form.useWatch('searchTags', form);
    const automaticos = terminosAutomaticos(label, ancestors);
    const set = variantesDe(automaticos);
    const repetidas = (tags || []).filter((t) => esRepetida(t, set));

    const quitarRepetidas = () => {
        form.setFieldValue('searchTags', (tags || []).filter((t) => !esRepetida(t, set)));
    };

    return (
        <>
            <Form.Item
                label="Términos automáticos"
                tooltip="Se buscan solos: nombre, tema, subtema, plurales y acentos. Solo lectura."
            >
                <Space size={[4, 4]} wrap>
                    {automaticos.length === 0 && <Text type="secondary">Sin términos</Text>}
                    {automaticos.map((t) => (
                        <Tag key={t} style={{ margin: 0, color: '#8c8c8c' }}>{t}</Tag>
                    ))}
                </Space>
            </Form.Item>
            <Form.Item
                label="Sinónimos de búsqueda"
                name="searchTags"
                normalize={normalizeTags}
                tooltip="Agrega solo otras palabras que la gente usaría, por ejemplo colegio para escuela. Separa con coma o Enter; una frase con espacios es una sola etiqueta."
                extra={repetidas.length > 0 && (
                    <Button shape="round" size="small" onClick={quitarRepetidas} style={{ marginTop: 8 }}>
                        Quitar repetidas
                    </Button>
                )}
            >
                <Select
                    mode="tags"
                    tokenSeparators={[',']}
                    placeholder="colegio, sin violencia"
                    style={{ width: '100%' }}
                    open={false}
                    suffixIcon={null}
                    tagRender={({ label: text, value, closable, onClose }) => {
                        const repetida = esRepetida(value, set);
                        const tag = (
                            <Tag
                                color={repetida ? 'warning' : '#FF8300'}
                                closable={closable}
                                onClose={onClose}
                                style={{
                                    margin: '3px 4px 3px 0',
                                    fontSize: 14,
                                    color: repetida ? undefined : '#262626',
                                    padding: '2px 10px',
                                    borderRadius: 6,
                                }}
                            >
                                {text}
                            </Tag>
                        );
                        return repetida ? <Tooltip title="Ya se encuentra automáticamente">{tag}</Tooltip> : tag;
                    }}
                />
            </Form.Item>
        </>
    );
}
