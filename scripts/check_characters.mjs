import { readFileSync } from 'node:fs';
const css = readFileSync('skins/nightcode/skin.css', 'utf8');
const chars = {
  kanade:  { a:'#BB6688', lt:'#9d3f68', dk:'#d98fb0', ls:'#f4e4ec', ds:'#33202b' },
  mafuyu:  { a:'#8888CC', lt:'#5f5fb0', dk:'#b0b0e8', ls:'#e9e9f6', ds:'#232338' },
  ena:     { a:'#CCAA88', lt:'#8a6a3a', dk:'#dfc09a', ls:'#f5ede1', ds:'#342c1e' },
  mizuki:  { a:'#DDAACC', lt:'#9c5593', dk:'#e3b8dc', ls:'#f6e7f3', ds:'#342032' },
};
let fail = false;
for (const [id, c] of Object.entries(chars)) {
  const light = css.match(new RegExp('body\\[data-nl-character="' + id + '\\"]\\s*\\{([^}]*)\\}'));
  const dark = css.match(new RegExp('body\\[data-ds-dark-theme\\]\\[data-nl-character="' + id + '\\"]\\s*\\{([^}]*)\\}'));
  if (!light || !dark) { console.log('✗', id, '块缺失'); fail = true; continue; }
  const l = light[1], d = dark[1];
  const checks = [
    ['accent',     l.includes('--nl-accent: ' + c.a)],
    ['light text', l.includes('--nl-accent-text: ' + c.lt)],
    ['light soft', l.includes('--nl-accent-soft: ' + c.ls)],
    ['dark text',  d.includes('--nl-accent-text: ' + c.dk)],
    ['dark soft',  d.includes('--nl-accent-soft: ' + c.ds)],
  ];
  const bad = checks.filter(([, ok]) => !ok).map(([label]) => label);
  if (bad.length) { console.log('✗', id, bad.join(', ')); fail = true; }
  else console.log('✓', id, '四件套亮暗对齐');
}
for (const bad of ['#e4a8ca', '#8889cc', '#ccaa87']) {
  if (css.toLowerCase().includes(bad)) { console.log('✗ 出现作废值', bad); fail = true; }
}
console.log(fail ? '未通过' : '全部通过');
process.exit(fail ? 1 : 0);
