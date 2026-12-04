import { Card, Empty, Segmented, Table, Typography } from 'antd';

const { Text } = Typography;

const OPCIONES = [
    { label: 'Sin resultados', value: 'vacias' },
    { label: 'Todas', value: 'todas' },
];

const fecha = (v) => (v ? new Date(v).toLocaleString('es-MX', { dateStyle: 'short', timeStyle: 'short' }) : '—');

const columns = [
    { title: 'Búsqueda', dataIndex: 'query', key: 'query', render: (q) => <Text strong>{q}</Text> },
    { title: 'Veces', dataIndex: 'searches', key: 'searches', width: 90, align: 'right',
        sorter: (a, b) => a.searches - b.searches },
    { title: 'Sin resultados', dataIndex: 'empty', key: 'empty', width: 130, align: 'right',
        sorter: (a, b) => a.empty - b.empty, defaultSortOrder: 'descend',
        render: (v) => (v > 0 ? <Text strong type="danger">{v}</Text> : <Text type="secondary">{v}</Text>) },
    { title: 'Sesiones', dataIndex: 'uniqueSessions', key: 'uniqueSessions', width: 100, align: 'right',
        sorter: (a, b) => a.uniqueSessions - b.uniqueSessions },
    { title: 'Última vez', dataIndex: 'lastSeen', key: 'lastSeen', width: 150, render: fecha },
];

const SearchesTable = ({ rows = [], loading, soloVacias = true, onChange }) => (
    <Card
        title="Búsquedas"
        size="small"
        extra={(
            <Segmented
                shape="round"
                size="small"
                options={OPCIONES}
                value={soloVacias ? 'vacias' : 'todas'}
                onChange={(v) => onChange?.(v === 'vacias')}
            />
        )}
    >
        <Text type="secondary" style={{ display: 'block', marginBottom: 12 }}>
            Lo que la gente escribe en el buscador del visor
        </Text>
        {!loading && rows.length === 0 ? (
            <Empty description="Sin búsquedas en este periodo" />
        ) : (
            <Table
                rowKey="query"
                size="small"
                loading={loading}
                columns={columns}
                dataSource={rows}
                pagination={false}
                scroll={{ x: true }}
            />
        )}
    </Card>
);

export default SearchesTable;
