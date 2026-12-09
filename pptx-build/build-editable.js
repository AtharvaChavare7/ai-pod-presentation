// Editable deck: text-free slide art as the background image, every text block as a real text box, videos on top.
const pptxgen = require('pptxgenjs');
const fs = require('fs'), path = require('path');
const [ED, ROOT, OUT] = process.argv.slice(2);
const meta = JSON.parse(fs.readFileSync(path.join(ED, 'meta.json')));
const PX = 13.333 / 1920;     // inches per CSS px
const PT = 0.5;               // points per CSS px (1920px = 960pt)

function face(st) {
  const f = st.font, w = st.weight;
  if (f === 'Geist') return w >= 700 ? ['Geist', true] : w >= 600 ? ['Geist SemiBold', false] : w >= 500 ? ['Geist Medium', false] : ['Geist', false];
  if (f === 'Geist Mono') return w >= 600 ? ['Geist Mono SemiBold', false] : w >= 500 ? ['Geist Mono Medium', false] : ['Geist Mono', false];
  return [f, w >= 600];
}

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.title = 'Your AI Intern Just Started';
const b64 = f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');

for (const m of meta) {
  const s = pres.addSlide();
  s.addImage({ path: path.join(ED, `bg${m.tag}.png`), x: 0, y: 0, w: 13.333, h: 7.5, altText: 'Slide artwork', objectName: 'Slide artwork' });
  for (const v of m.vids) {
    s.addMedia({ type: 'video', path: path.join(ROOT, v.src), cover: b64(path.join(ROOT, v.poster)), x: v.x * PX, y: v.y * PX, w: v.w * PX, h: v.h * PX });
  }
  m.blocks.forEach((b, k) => {
    const content = b.h - (b.lines - 1) * b.lh;          // glyph box height of one line
    const top = b.y - (b.lh - content) / 2;              // CSS line-box top
    const height = b.lines * b.lh;
    const chars = b.runs.reduce((n, r) => n + (r.text ? r.text.length : 0), 0);
    const ls = Math.max(0, ...b.runs.map(r => (r.st && r.st.ls) || 0));
    const slack = b.w * 0.08 + 10 + chars * ls * 1.5;
    let x = b.x;
    if (b.align === 'center') x -= slack / 2; else if (b.align === 'right') x -= slack;
    const runs = [];
    b.runs.forEach((r, i) => {
      if (r.br) { if (runs.length) runs[runs.length - 1].options.breakLine = true; else runs.push({ text: '', options: { breakLine: true } }); return; }
      const [fontFace, bold] = face(r.st);
      const o = { fontFace, bold, italic: r.st.italic, fontSize: Math.round(r.st.size * PT * 10) / 10, color: r.st.color };
      if (r.st.alpha < 1) o.transparency = Math.round((1 - r.st.alpha) * 100);
      if (r.st.ls) o.charSpacing = Math.round(r.st.ls * PT * 100) / 100;
      if (r.st.underline) o.underline = { style: 'sng' };
      if (r.soft) o.softBreakBefore = true;
      runs.push({ text: r.text, options: o });
    });
    s.addText(runs, {
      x: x * PX, y: top * PX, w: (b.w + slack) * PX, h: height * PX,
      margin: 0, valign: 'top', align: b.align, fit: 'none', wrap: b.lines > 1 && !b.pre,
      lineSpacing: Math.round(b.lh * PT * 10) / 10, paraSpaceBefore: 0, paraSpaceAfter: 0,
      isTextBox: true, objectName: `Text ${k + 1}`,
    });
  });
}
pres.writeFile({ fileName: OUT }).then(f => console.log('wrote', f));
