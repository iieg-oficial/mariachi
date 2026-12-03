import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';

const fetchPalettes = vi.fn();
const fetchPaletteUsage = vi.fn();
const createPalette = vi.fn();
const deletePalette = vi.fn();

vi.mock('@features/mapalab-layers/hooks/useSldEditor', () => ({
    fetchPalettes: (...args) => fetchPalettes(...args),
}));

vi.mock('@features/sextante/api/palettesService', () => ({
    fetchPaletteUsage: (...args) => fetchPaletteUsage(...args),
    createPalette: (...args) => createPalette(...args),
    updatePalette: vi.fn(),
    deletePalette: (...args) => deletePalette(...args),
    paletteErrorMessage: (err, fallback) => err?.message || fallback,
}));

vi.mock('@shared/services/message', () => ({
    message: { error: vi.fn(), success: vi.fn() },
}));

import PalettesModal from '@features/sextante/components/palettes/PalettesModal';
import PaletteCatalog from '@features/sextante/components/palettes/PaletteCatalog';

const PALETTES = [
    { id: 1, name: 'S_ROJO_5_CRITICA', tipo: 'secuencial', severidad: 'CRITICA', n_classes: 5, colors: ['#FFEEEE', '#FF0000'] },
    { id: 2, name: 'S_AZUL_5_SENSIBLE', tipo: 'secuencial', severidad: 'SENSIBLE', n_classes: 5, colors: ['#EEEEFF', '#0000FF'] },
    { id: 3, name: 'D_5_ROJO_AZUL', tipo: 'divergente', severidad: null, n_classes: 5, colors: ['#FF0000', '#0000FF'] },
];
const USOS = { S_ROJO_5_CRITICA: [{ resource_id: 'a:b', capa: 'Capa uno' }, { resource_id: 'a:c', capa: 'Capa dos' }] };

describe('PaletteCatalog', () => {
    it('busca por nombre y filtra por uso', () => {
        render(<PaletteCatalog palettes={PALETTES} usos={USOS} />);
        expect(screen.getByText('2 capas')).toBeTruthy();
        fireEvent.change(screen.getByLabelText('Buscar paleta'), { target: { value: 'azul' } });
        expect(screen.queryByText('S_ROJO_5_CRITICA')).toBeNull();
        expect(screen.getByText('S_AZUL_5_SENSIBLE')).toBeTruthy();
        fireEvent.change(screen.getByLabelText('Buscar paleta'), { target: { value: '' } });
        fireEvent.click(screen.getByText('En uso'));
        expect(screen.getByText('S_ROJO_5_CRITICA')).toBeTruthy();
        expect(screen.queryByText('S_AZUL_5_SENSIBLE')).toBeNull();
    });

    it('entrega la paleta elegida', () => {
        const onPick = vi.fn();
        render(<PaletteCatalog palettes={PALETTES} usos={USOS} onPick={onPick} />);
        fireEvent.click(screen.getByText('D_5_ROJO_AZUL'));
        expect(onPick).toHaveBeenCalledWith(PALETTES[2]);
    });
});

describe('PalettesModal', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        fetchPalettes.mockResolvedValue(PALETTES);
        fetchPaletteUsage.mockResolvedValue(USOS);
        createPalette.mockResolvedValue({});
        deletePalette.mockResolvedValue({});
    });

    it('deshabilita eliminar si la paleta esta en uso', async () => {
        render(<PalettesModal open onClose={() => {}} />);
        const used = await screen.findByLabelText('Eliminar S_ROJO_5_CRITICA');
        expect(used.disabled).toBe(true);
        expect(screen.getByLabelText('Eliminar S_AZUL_5_SENSIBLE').disabled).toBe(false);
    });

    it('crea una paleta nueva', async () => {
        render(<PalettesModal open onClose={() => {}} />);
        fireEvent.click(await screen.findByText('Nueva'));
        fireEvent.change(await screen.findByLabelText('Nombre'), { target: { value: 'S_VERDE_2' } });
        fireEvent.click(screen.getByText('Guardar'));
        await waitFor(() => expect(createPalette).toHaveBeenCalled());
        expect(createPalette.mock.calls[0][0]).toMatchObject({ name: 'S_VERDE_2', tipo: 'divergente', n_classes: 1 });
    });
});
