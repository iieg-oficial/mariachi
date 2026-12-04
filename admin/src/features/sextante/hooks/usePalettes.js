import { useCallback, useEffect, useState } from 'react';
import { fetchPalettes } from '@features/mapalab-layers/hooks/useSldEditor';
import { fetchPaletteUsage } from '@features/sextante/api/palettesService';

export default function usePalettes() {
    const [state, setState] = useState({ palettes: null, usos: {} });

    const reload = useCallback(async () => {
        const [palettes, usos] = await Promise.all([
            fetchPalettes().catch(() => []),
            fetchPaletteUsage().catch(() => ({})),
        ]);
        setState({ palettes, usos });
    }, []);

    useEffect(() => {
        let active = true;
        Promise.all([
            fetchPalettes().catch(() => []),
            fetchPaletteUsage().catch(() => ({})),
        ]).then(([palettes, usos]) => {
            if (active) setState({ palettes, usos });
        });
        return () => { active = false; };
    }, []);

    return { ...state, loading: state.palettes === null, reload };
}
