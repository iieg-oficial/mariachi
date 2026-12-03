import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';

vi.mock('@features/mapalab-layers/hooks/useSldEditor', () => ({
    fetchPalettes: () => Promise.resolve([
        { id: 1, name: 'S_ROJO_5_SENSIBLE', tipo: 'secuencial', severidad: 'SENSIBLE', n_classes: 5, colors: ['#111111', '#222222', '#333333', '#444444', '#555555'] },
    ]),
}));

vi.mock('@features/sextante/api/palettesService', () => ({
    fetchPaletteUsage: () => Promise.resolve({ S_ROJO_5_SENSIBLE: [{ resource_id: 'a:b', capa: 'Capa uno' }] }),
}));

vi.mock('@features/sextante/api/stylesBatchService', () => ({
    readTableFile: vi.fn(() => new Promise(() => {})),
    batchErrorMessage: (err, fallback) => err?.message || fallback,
}));

vi.mock('@shared/services/message', () => ({
    message: { error: vi.fn(), success: vi.fn() },
}));

import PaletteModal from '@features/sextante/components/stylesBatch/PaletteModal';

const ROW = { nombre: 'Capa', paleta: 'S_ROJO_5_SENSIBLE', colores_propios: '', cortes_texto: '1,2,3,4,5,6', orientacion: 'Ascendente' };

describe('PaletteModal', () => {
    it('muestra el area para soltar y abre el archivo elegido', async () => {
        render(<PaletteModal row={ROW} onPick={() => {}} onClose={() => {}} />);
        expect(await screen.findByText('1 capa')).toBeTruthy();
        expect(screen.getByText('Arrastra un CSV o Excel')).toBeTruthy();
        const file = new File(['x'], 'paletas.csv', { type: 'text/csv' });
        fireEvent.change(screen.getByTestId('palette-file-input'), { target: { files: [file] } });
        expect(await screen.findByText('Cargar de archivo')).toBeTruthy();
    });
});
