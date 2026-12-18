import { describe, it, expect } from 'vitest';
import { lecturaVieja } from '@shared/components/nodos/nodoUtils';

const AHORA = Date.parse('2026-12-18T19:00:00Z');
const hace = (ms) => ({ medido_en: new Date(AHORA - ms).toISOString() });
const MIN = 60000;

describe('lecturaVieja', () => {
    it('no dice nada si la lectura es fresca', () => {
        expect(lecturaVieja(hace(2 * MIN), AHORA)).toBeNull();
        expect(lecturaVieja(hace(3 * MIN), AHORA)).toBeNull();
    });

    it('no dice nada sin medido_en o con uno invalido', () => {
        expect(lecturaVieja({}, AHORA)).toBeNull();
        expect(lecturaVieja(undefined, AHORA)).toBeNull();
        expect(lecturaVieja({ medido_en: 'basura' }, AHORA)).toBeNull();
    });

    it('da minutos, horas y dias', () => {
        expect(lecturaVieja(hace(12 * MIN), AHORA)).toBe('hace 12 min');
        expect(lecturaVieja(hace(3 * 60 * MIN), AHORA)).toBe('hace 3 h');
        expect(lecturaVieja(hace(2 * 1440 * MIN), AHORA)).toBe('hace 2 d');
    });

    it('tiene forma compacta', () => {
        expect(lecturaVieja(hace(12 * MIN), AHORA, true)).toBe('hace 12m');
        expect(lecturaVieja(hace(3 * 60 * MIN), AHORA, true)).toBe('hace 3h');
        expect(lecturaVieja(hace(2 * 1440 * MIN), AHORA, true)).toBe('hace 2d');
    });
});
