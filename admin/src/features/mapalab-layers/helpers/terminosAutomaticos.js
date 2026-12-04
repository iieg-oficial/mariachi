const STOPWORDS = new Set([
    'a', 'al', 'de', 'del', 'e', 'el', 'en', 'la', 'las', 'lo', 'los', 'o', 'para', 'por',
    'que', 'u', 'un', 'una', 'unas', 'unos', 'y', 'se', 'su', 'sus'
]);

export const variants = (word) => {
    const out = new Set([word]);
    if (word.length > 3 && word.endsWith('s')) out.add(word.slice(0, -1));
    if (word.length > 4 && word.endsWith('es')) out.add(word.slice(0, -2));
    if (word.length > 4 && word.endsWith('ces')) out.add(`${word.slice(0, -3)}z`);
    return out;
};

export const terminosDeTexto = (text) => {
    const words = String(text || '')
        .toLowerCase()
        .normalize('NFD')
        .replace(/[̀-ͯ]/g, '')
        .split(/[^a-z0-9]+/)
        .filter((w) => w && !STOPWORDS.has(w));
    return Array.from(new Set(words));
};

export const terminosAutomaticos = (label, ancestors = []) => (
    Array.from(new Set([label, ...ancestors].flatMap(terminosDeTexto)))
);

export const variantesDe = (words) => new Set(words.flatMap((w) => Array.from(variants(w))));

export const esRepetida = (tag, variantesAutomaticas) => {
    const words = terminosDeTexto(tag);
    return words.length > 0
        && words.every((w) => Array.from(variants(w)).some((v) => variantesAutomaticas.has(v)));
};
