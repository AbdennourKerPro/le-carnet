/** Plugin remark : espace insécable avant : ; ? ! » % et après «, pour ne jamais les isoler en bout de ligne.
 * Un point, une virgule ou une parenthèse juste après une formule rejoint la formule, pour la même raison,
 * comme une parenthèse ouvrante juste avant. */
export default function espaces() {
  const visiter = (n) => {
    if (n.type === 'text') n.value = n.value.replace(/ ([:;?!»%])/g, '\u00a0$1').replace(/« /g, '«\u00a0');
    n.children?.forEach((c, i) => {
      const avant = n.children[i - 1];
      const m = c.type === 'text' && avant?.type === 'inlineMath' && c.value.match(/^[.,)]+/);
      if (m) {
        c.value = c.value.slice(m[0].length);
        avant.value += `\\text{${m[0]}}`;
        avant.data.hChildren = [{ type: 'text', value: avant.value }];
      }
      if (c.type === 'inlineMath' && avant?.type === 'text' && avant.value.endsWith('(')) {
        avant.value = avant.value.slice(0, -1);
        c.value = `\\text{(}${c.value}`;
        c.data.hChildren = [{ type: 'text', value: c.value }];
      }
      visiter(c);
    });
  };
  return visiter;
}
