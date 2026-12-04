import { describe, expect, it } from 'vitest';
import { normalizeHex, oklabToHex, parseCsv, parsePaletteTable, readPaletteTable } from '@features/sextante/utils/paletteFile';

describe('paletteFile', () => {
    it('restores the zeros that Excel ate', () => {
        expect(normalizeHex('6466')).toBe('#006466');
        expect(normalizeHex('#ffe3ea')).toBe('#FFE3EA');
        expect(normalizeHex('zz')).toBeNull();
    });

    it('reads quoted cells and other delimiters', () => {
        expect(parseCsv('a;b\n"x;y";"z ""q"""\n')).toEqual([['a', 'b'], ['x;y', 'z "q"']]);
    });

    it('groups the pipeline table by palette and step', () => {
        const text = [
            'palette_name,tipo_paleta,step,hex',
            'S_MAGENTA_3,secuencial,2,FFACC4',
            'S_MAGENTA_3,secuencial,1,FFE3EA',
            'S_MAGENTA_3,secuencial,3,6466',
            'S_MALA,secuencial,1,nope',
        ].join('\n');
        expect(parsePaletteTable(text)).toEqual([
            { name: 'S_MAGENTA_3', colors: ['#FFE3EA', '#FFACC4', '#006466'] },
        ]);
    });

    it('accepts one row per palette with a colors column', () => {
        expect(parsePaletteTable('nombre,colores\nMia,"#111111 222222"')).toEqual([
            { name: 'Mia', colors: ['#111111', '#222222'] },
        ]);
        expect(parsePaletteTable('x,y\n1,2')).toEqual([]);
    });

    describe('with OKLab columns', () => {
        const head = 'palette_name,step,hex,oklab_L,oklab_a,oklab_b';
        const read = (hex, triplet) => readPaletteTable(`${head}\nP,1,${hex},${triplet}`);

        it('recovers colors that Excel turned into numbers', () => {
            expect(read('72', '0.263659,-0.065633,0.054565').palettes[0].colors).toEqual(['#072E00']);
            expect(read('830000000', '0.60446,-0.056626,-0.168804').palettes[0].colors).toEqual(['#0083E7']);
            expect(read('2E+017', '0.264028,-0.058769,0.026678').palettes[0].colors).toEqual(['#002E17']);
        });

        it('keeps a valid six char hex', () => {
            expect(read('#ffe354', '0.1,0.1,0.1').palettes[0].colors).toEqual(['#FFE354']);
        });

        it('converts OKLab to hex', () => {
            expect(oklabToHex(1, 0, 0)).toBe('#FFFFFF');
            expect(oklabToHex(0, 0, 0)).toBe('#000000');
        });
    });

    it('reports palettes dropped for an invalid color', () => {
        const text = 'palette_name,step,hex\nBuena,1,FFE354\nMala,1,2E+017';
        expect(readPaletteTable(text)).toEqual({
            palettes: [{ name: 'Buena', colors: ['#FFE354'] }],
            descartadas: ['Mala'],
        });
    });
});
