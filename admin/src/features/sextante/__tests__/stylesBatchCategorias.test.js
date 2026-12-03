import { describe, expect, it } from 'vitest';
import { classCount, cutsForDisplay, parseCategories } from '@features/sextante/utils/stylesBatchTable';

describe('categorías en la celda de cortes', () => {
    it('lee una lista con comillas simples', () => {
        expect(parseCategories("['Muy bajo','Bajo','Medio','Alto','Muy alto']")).toEqual(['Muy bajo', 'Bajo', 'Medio', 'Alto', 'Muy alto']);
        expect(classCount("['Muy bajo','Bajo','Medio']")).toBe(3);
    });

    it('los cortes numéricos siguen siendo rangos', () => {
        expect(parseCategories('0, 10, 20')).toEqual([]);
        expect(cutsForDisplay('0, 10, y más')).toEqual([0, 10, 'y más']);
    });

    it('números mezclados con texto no son categorías', () => {
        expect(parseCategories('0, diez, 20')).toEqual([]);
        expect(cutsForDisplay('0, diez, 20')).toEqual([0, '?', 20]);
    });
});
