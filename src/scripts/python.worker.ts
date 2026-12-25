// Python (Pyodide) dans un worker : une boucle infinie ne bloque pas la page.
const BASE = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';
let py: any;
self.onmessage = async (e: MessageEvent<{ code: string; tests: string }>) => {
  const dire = (type: string, texte = '') => self.postMessage({ type, texte });
  try {
    if (!py) {
      dire('etat', 'Chargement de Python (une dizaine de Mo la première fois)…');
      const { loadPyodide } = await import(/* @vite-ignore */ BASE + 'pyodide.mjs');
      py = await loadPyodide({ indexURL: BASE });
    }
    py.setStdout({ batched: (t: string) => dire('sortie', t + '\n') });
    py.setStderr({ batched: (t: string) => dire('sortie', t + '\n') });
    dire('pret');
    await py.loadPackagesFromImports(e.data.code + '\n' + e.data.tests);
    const espace = py.globals.get('dict')();
    await py.runPythonAsync(e.data.code, { globals: espace, filename: 'ton_code.py' });
    await py.runPythonAsync(e.data.tests, { globals: espace, filename: 'tests' });
    dire('reussi');
  } catch (err: any) {
    // On ne garde que les lignes du code saisi et le message final, sans la pile interne de Pyodide.
    const lignes = String(err?.message ?? err).trimEnd().split('\n');
    const dernier = lignes.findLastIndex((l) => /^\s+File "/.test(l));
    const ici = lignes.filter((l) => l.includes('ton_code.py')).map((l) => l.trim().replace('File "ton_code.py", line', 'Ligne').replace(/, in (\w+)$/, ', dans $1').replace(', in <module>', ''));
    dire('erreur', [...ici, ...lignes.slice(dernier + 1)].join('\n'));
  }
};
export {};
