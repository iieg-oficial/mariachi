import { useRef } from 'react';
import { Typography } from 'antd';
import { InboxOutlined } from '@ant-design/icons';

const { Text } = Typography;

export default function PaletteDropArea({ dragging, onFile }) {
    const input = useRef(null);

    const change = (event) => {
        const picked = event.target.files?.[0];
        event.target.value = '';
        if (picked) onFile(picked);
    };

    return (
        <button
            type="button"
            data-testid="palette-drop-area"
            onClick={() => input.current?.click()}
            style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 8,
                padding: '12px 16px',
                cursor: 'pointer',
                borderRadius: 8,
                color: 'var(--ant-color-text-secondary)',
                background: dragging ? 'var(--ant-color-primary-bg)' : 'transparent',
                border: `1px dashed ${dragging ? 'var(--ant-color-primary)' : 'var(--ant-color-border)'}`,
            }}
        >
            <InboxOutlined />
            <Text type="secondary">Arrastra un CSV o Excel</Text>
            <input
                ref={input}
                type="file"
                hidden
                accept=".xlsx,.xlsm,.csv,.tsv,.txt"
                data-testid="palette-file-input"
                aria-label="Elegir un CSV o Excel"
                onChange={change}
            />
        </button>
    );
}
