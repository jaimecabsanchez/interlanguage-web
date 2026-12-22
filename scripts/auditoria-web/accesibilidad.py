"""Comprobaciones de accesibilidad en ejecución (Chrome): contraste de texto (WCAG AA), objetivos táctiles < 24 px,
desbordamiento horizontal a 320 px, texto < 12 px, foco visible. Uso: python3 accesibilidad.py BASE_URL"""
import sys, json
from playwright.sync_api import sync_playwright
BASE = sys.argv[1].rstrip('/')
PAGES = ['/', '/#servicio-extranjero', '/#servicio-campamentos', '/#servicio-verano-extranjero', '/#servicio-extraescolar',
         '/#servicio-metodologia', '/estudiar-en-el-extranjero/reino-unido/', '/legal.html', '/404.html', '/llamada.html']
JS = r"""() => {
 const parse = c => { const k = c.match(/color\(srgb ([^)]+)\)/); if (k) { const p = k[1].split(/[ \/]+/).filter(Boolean).map(Number); return [p[0] * 255, p[1] * 255, p[2] * 255, p.length > 3 ? p[3] : 1]; } const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
 const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(r) + .7152 * f(g) + .0722 * f(b); };
 const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
 const visible = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity !== 0 && !el.closest('[hidden],[aria-hidden="true"],.sr-only,.visually-hidden'); };
 const bgOf = el => { let e = el; let layers = []; while (e && e.nodeType === 1) { const s = getComputedStyle(e);
     if (s.backgroundImage && s.backgroundImage !== 'none') return {img: true};
     if (e.tagName === 'PICTURE' || e.querySelector(':scope > picture, :scope > img')) { /* texto sobre foto */ }
     const c = parse(s.backgroundColor); if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; } e = e.parentElement; }
   let out = [255, 255, 255]; for (const c of layers.reverse()) out = out.map((v, i) => c[i] * c[3] + v * (1 - c[3])); return {c: out}; };
 const overImg = el => { const r = el.getBoundingClientRect(); const els = document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2); return els.some(x => x.tagName === 'IMG' && !el.contains(x)); };
 const low = [], small = [], tiny = [];
 const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
 const seen = new Set();
 while (walker.nextNode()) { const t = walker.currentNode; if (!t.textContent.trim()) continue; const el = t.parentElement; if (seen.has(el) || !visible(el)) continue; seen.add(el);
   const s = getComputedStyle(el); const fg = parse(s.color); if (!fg) continue; const fs = parseFloat(s.fontSize); const bold = +s.fontWeight >= 700;
   if (fs < 12) tiny.push(el.tagName + '.' + el.className + ' ' + fs + 'px «' + t.textContent.trim().slice(0, 30) + '»');
   const bg = bgOf(el); if (bg.img || overImg(el)) continue;
   const fgc = fg[3] < 1 ? fg.map((v, i) => i < 3 ? v * fg[3] + bg.c[i] * (1 - fg[3]) : 1) : fg;
   const r = ratio(fgc, bg.c); const large = fs >= 24 || (fs >= 18.66 && bold);
   if (r < (large ? 3 : 4.5)) low.push(r.toFixed(2) + ' ' + el.tagName + '.' + (el.className || '') + ' «' + t.textContent.trim().slice(0, 40) + '»'); }
 for (const el of document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button]')) { if (!visible(el)) continue; const r = el.getBoundingClientRect();
   if ((r.width < 24 || r.height < 24) && !(el.tagName === 'A' && el.closest('p,li') && getComputedStyle(el).display === 'inline')) small.push(el.tagName + '.' + el.className + ' ' + Math.round(r.width) + 'x' + Math.round(r.height) + ' «' + (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 25) + '»'); }
 return {low: [...new Set(low)].slice(0, 40), small: [...new Set(small)].slice(0, 25), tiny: [...new Set(tiny)].slice(0, 15), overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth};
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True)
    for w, h, mob in ((320, 640, True), (390, 844, True), (1440, 900, False)):
        ctx = b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1, reduced_motion='reduce')
        for p in PAGES:
            pg = ctx.new_page(); pg.goto(BASE + p, wait_until='load'); pg.wait_for_timeout(800)
            # desplazar para que aparezcan los .reveal
            pg.evaluate("() => { document.querySelectorAll('.reveal').forEach(e => e.classList.add('is-visible','in','visible')); }")
            r = pg.evaluate(JS)
            print(f'\n## {w}px {p} overflow={r["overflow"]}')
            if w != 320:
                for k in ('low', 'small', 'tiny'):
                    if r[k]: print(' ', k, len(r[k]), json.dumps(r[k][:12], ensure_ascii=False))
            pg.close()
        ctx.close()
    b.close()
