import { describe, it, expect, vi } from 'vitest';
import { render, screen, within, fireEvent } from '@testing-library/react';
import SearchesTable from '@features/mapalab-stats/components/SearchesTable';

const fila = (extra) => ({ query: 'zapopan', searches: 8, empty: 3, uniqueSessions: 5, lastSeen: null, ...extra });

describe('SearchesTable', () => {
    it('muestra las columnas de la fila y guion si no hay última vez', () => {
        render(<SearchesTable rows={[fila()]} />);
        const celdas = within(screen.getByText('zapopan').closest('tr')).getAllByRole('cell').map((c) => c.textContent);
        expect(celdas).toEqual(['zapopan', '8', '3', '5', '—']);
    });

    it('el interruptor avisa si se piden solo las vacías o todas', () => {
        const onChange = vi.fn();
        render(<SearchesTable rows={[fila()]} soloVacias onChange={onChange} />);
        fireEvent.click(screen.getByText('Todas'));
        expect(onChange).toHaveBeenCalledWith(false);
    });

    it('sin filas muestra el vacío', () => {
        render(<SearchesTable rows={[]} />);
        expect(screen.getByText('Sin búsquedas en este periodo')).toBeTruthy();
    });
});
