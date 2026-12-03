import api from '@shared/services/api';

const BASE = '/geoserver/palettes';

export { batchErrorMessage as paletteErrorMessage } from './stylesBatchService';

export const fetchPaletteUsage = async () => (await api.get(`${BASE}/usos`)).data.usos || {};

export const createPalette = async (body) => (await api.post(BASE, body)).data;

export const updatePalette = async (id, body) => (await api.put(`${BASE}/${id}`, body)).data;

export const deletePalette = async (id) => (await api.delete(`${BASE}/${id}`)).data;
