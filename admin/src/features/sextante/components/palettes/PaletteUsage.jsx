import { Tooltip, Typography } from 'antd';

const { Text } = Typography;

const SMALL = { fontSize: 12 };

export default function PaletteUsage({ uses = [] }) {
    if (!uses.length) return <Text type="secondary" style={SMALL}>Sin uso</Text>;
    const names = [...new Set(uses.map((use) => use.capa))];
    return (
        <Tooltip title={<div>{names.map((name) => <div key={name}>{name}</div>)}</div>}>
            <Text style={SMALL}>{names.length === 1 ? '1 capa' : `${names.length} capas`}</Text>
        </Tooltip>
    );
}
