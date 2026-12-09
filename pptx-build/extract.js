// For each slide: a text-free background PNG + every text block (runs, styles, geometry) + video rects.
const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2];

const BASE_CSS = `*{transition:none!important;animation:none!important}
.slide .r{opacity:1!important;transform:none!important}
.progress,.hud{display:none!important}
.slide.is-active video,.slide.is-active .vctl{visibility:hidden!important}`;
const HIDE_STEPS = `.slide [data-step]{opacity:0!important}`;
const SHOW_STEPS = `.slide [data-step]{opacity:1!important;transform:none!important}`;
const NO_TEXT = `*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;text-decoration-color:transparent!important}`;

function extract() {
  const stage = document.getElementById('stage');
  const sr = stage.getBoundingClientRect();
  const visible = el => {
    for (let e = el; e && e !== document.body; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false;
    }
    return true;
  };
  const roots = [document.querySelector('.slide.is-active')];
  const nav = document.querySelector('.nav');
  if (visible(nav)) roots.push(nav);

  const hex = c => { const m = c.match(/[\d.]+/g).map(Number); return { hex: m.slice(0, 3).map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase(), a: m.length > 3 ? m[3] : 1 }; };
  const isInline = el => getComputedStyle(el).display === 'inline' && el.tagName !== 'svg' && el.tagName !== 'IMG';
  const blocks = [];

  function tokensOf(node, out, pre) {
    for (const ch of node.childNodes) {
      if (ch.nodeType === 3) out.push({ node: ch, el: node, pre });
      else if (ch.nodeType === 1) {
        if (ch.tagName === 'BR') out.push({ br: true });
        else if (isInline(ch) && visible(ch)) tokensOf(ch, out, pre);
      }
    }
  }

  function handle(el) {
    const cs = getComputedStyle(el);
    if (cs.display === 'inline' || cs.display === 'contents') return;
    const pre = /^pre/.test(cs.whiteSpace);
    const parts = []; tokensOf(el, parts, pre);
    if (!parts.some(p => p.node && p.node.textContent.trim())) return;

    // split text nodes into word tokens with their line top
    const toks = [];
    for (const p of parts) {
      if (p.br) { toks.push({ br: true }); continue; }
      const t = p.node.textContent;
      const re = pre ? /[^\n]+|\n/g : /\S+\s*|\s+/g;
      let m;
      while ((m = re.exec(t))) {
        const s = m[0];
        if (s === '\n') { toks.push({ br: true }); continue; }
        const r = document.createRange(); r.setStart(p.node, m.index); r.setEnd(p.node, m.index + s.length);
        const rects = [...r.getClientRects()].filter(q => q.width > 0);
        const ecs = getComputedStyle(p.el);
        toks.push({ s, rect: rects[0] || null, rects, ecs });
      }
    }
    // collapse whitespace like the browser for non-pre text
    let runs = [], lastTop = null, lines = 1, minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9, first = true;
    for (const tk of toks) {
      if (tk.br) { runs.push({ br: true }); lastTop = null; lines++; continue; }
      let s = tk.s;
      if (!pre) s = s.replace(/\s+/g, ' ');
      if (!tk.rect) { if (!pre && runs.length && !runs[runs.length - 1].br) runs.push({ text: ' ', st: tk.ecs }); continue; }
      for (const q of tk.rects) if (q.width > 0.5) { minX = Math.min(minX, q.left); maxX = Math.max(maxX, q.right); minY = Math.min(minY, q.top); maxY = Math.max(maxY, q.bottom); }
      let soft = false;
      if (lastTop !== null && tk.rect.top > lastTop + tk.rect.height * 0.5) { soft = true; lines++; }
      if (first && !pre) s = s.replace(/^\s+/, '');
      first = false;
      if (soft && runs.length && runs[runs.length - 1].text) runs[runs.length - 1].text = runs[runs.length - 1].text.replace(/\s+$/, '');
      runs.push({ text: s, st: tk.ecs, soft });
      lastTop = tk.rect.top;
    }
    if (runs.length && runs[runs.length - 1].text) runs[runs.length - 1].text = runs[runs.length - 1].text.replace(/\s+$/, '');
    // style + merge
    const styl = st => {
      const c = hex(st.color);
      const tt = st.textTransform;
      return { font: st.fontFamily.split(',')[0].replace(/["']/g, '').trim(), size: parseFloat(st.fontSize), weight: +st.fontWeight,
        italic: st.fontStyle === 'italic', color: c.hex, alpha: c.a, ls: st.letterSpacing === 'normal' ? 0 : parseFloat(st.letterSpacing), tt,
        underline: st.textDecorationLine.includes('underline') };
    };
    const out = [];
    for (const r of runs) {
      if (r.br) { out.push({ br: true }); continue; }
      let st = styl(r.st), text = r.text;
      if (st.tt === 'uppercase') text = text.toUpperCase();
      const prev = out[out.length - 1];
      if (prev && !prev.br && !r.soft && JSON.stringify(prev.st) === JSON.stringify(st)) prev.text += text;
      else out.push({ text, st, soft: !!r.soft });
    }
    if (minX > 1e8) return;
    const lh = cs.lineHeight === 'normal' ? parseFloat(cs.fontSize) * 1.2 : parseFloat(cs.lineHeight);
    blocks.push({
      x: minX - sr.left, y: minY - sr.top, w: maxX - minX, h: maxY - minY,
      align: cs.textAlign === 'center' ? 'center' : (cs.textAlign === 'right' || cs.textAlign === 'end') ? 'right' : 'left',
      lh, lines, pre, fontSize: parseFloat(cs.fontSize), runs: out,
    });
  }

  for (const root of roots) {
    const all = [root, ...root.querySelectorAll('*')];
    for (const el of all) { if (el.closest('svg') || !visible(el)) continue; handle(el); }
  }
  const vids = [...document.querySelectorAll('.slide.is-active .video-card')].map(c => {
    const r = c.getBoundingClientRect(); const v = c.querySelector('video');
    return { x: r.x - sr.left, y: r.y - sr.top, w: r.width, h: r.height, src: v.getAttribute('src'), poster: v.getAttribute('poster') };
  });
  return { blocks, vids };
}

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  await p.goto('http://localhost:3000/index.html#1');
  const n = await p.evaluate(() => document.querySelectorAll('.slide').length);
  const plan = [];
  for (let i = 1; i <= n; i++) {
    if (i === 2) plan.push({ i, tag: '02a', steps: HIDE_STEPS });
    plan.push({ i, tag: String(i).padStart(2, '0'), steps: SHOW_STEPS });
  }
  const meta = [];
  for (const s of plan) {
    await p.goto('http://localhost:3000/index.html#' + s.i);
    await p.reload();
    await p.addStyleTag({ content: BASE_CSS + s.steps });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(600);
    const data = await p.evaluate(extract);
    await p.screenshot({ path: `${OUT}/full${s.tag}.png` });
    const st = await p.addStyleTag({ content: NO_TEXT });
    await p.waitForTimeout(150);
    await p.screenshot({ path: `${OUT}/bg${s.tag}.png` });
    meta.push({ tag: s.tag, ...data });
    console.log(s.tag, data.blocks.length, 'text blocks', data.vids.length, 'videos');
  }
  fs.writeFileSync(`${OUT}/meta.json`, JSON.stringify(meta));
  await b.close();
})();
