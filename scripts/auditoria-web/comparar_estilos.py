"""Compara el estilo calculado (todas las propiedades, también ::before/::after) de cada elemento entre dos servidores."""
import sys
from playwright.sync_api import sync_playwright
A, B = sys.argv[1], sys.argv[2]
PAGES = ['/', '/#servicio-campamentos', '/#servicio-extraescolar', '/#servicio-verano-extranjero', '/#servicio-extranjero',
         '/#servicio-metodologia', '/#servicio-especialidades', '/estudiar-en-el-extranjero/reino-unido/', '/estudiar-en-el-extranjero/estados-unidos/',
         '/en/study-abroad/ireland/', '/index-en.html', '/index-en.html#servicio-extranjero', '/legal.html', '/404.html', '/llamada.html']
STATES = {'menu': "document.getElementById('navToggle').click()", 'desplegable': "document.getElementById('servicesTrigger').click()",
          'contacto': "(()=>{const b=document.querySelector('#contacto .lf-opt');if(b){b.click();}})()",
          'detalles': "document.querySelectorAll('details').forEach(d=>d.open=true)",
          'errores': "(()=>{const b=document.querySelector('#contacto .lf-opt');if(b)b.click();const f=document.getElementById('leadForm');const s=f&&f.querySelector('[type=submit]');if(s)s.click();})()"}
JS = r"""(detail) => { const out = []; const all = document.querySelectorAll('*'); let i = 0;
  const h = str => { let x = 2166136261; for (let k = 0; k < str.length; k++) { x ^= str.charCodeAt(k); x = Math.imul(x, 16777619); } return x >>> 0; };
  for (const el of all) { i++; if (el.closest('script,style,head')) continue;
    for (const ps of [null, '::before', '::after']) { const cs = getComputedStyle(el, ps); if (ps && (cs.content === 'none' || cs.content === 'normal')) continue;
      let s = ''; for (let k = 0; k < cs.length; k++) { const p = cs[k]; if (p.startsWith('transition') || p.startsWith('animation')) continue; s += p + ':' + cs.getPropertyValue(p) + ';'; }
      const key = i + ':' + el.tagName + '.' + (typeof el.className === 'string' ? el.className : '') + (ps || '');
      out.push(detail && detail.includes(key) ? [key, s] : [key, h(s)]); } }
  return out; }"""
FREEZE = "*,*::before,*::after{animation:none!important;transition:none!important}"
OKCSS = "() => [...document.styleSheets].every(s => { try { return s.cssRules.length >= 0; } catch (e) { return false; } }) && [...document.querySelectorAll('link[rel=stylesheet]')].every(l => l.sheet)"
def dump(pg, url, st, detail=None):
    for intento in range(4):   # el servidor local a veces corta una descarga bajo carga: si falta una hoja de estilos, se recarga
        pg.goto(url, wait_until='load')
        if pg.evaluate(OKCSS): break
    else:
        raise RuntimeError('no cargan las hojas de estilos: ' + url)
    pg.add_style_tag(content=FREEZE)   # sin animaciones ni transiciones: el valor no depende del momento de la medida
    pg.evaluate("document.fonts.ready.then(() => true)"); pg.wait_for_timeout(600)
    if st: pg.evaluate(STATES[st]); pg.wait_for_timeout(500)
    return pg.evaluate(JS, detail)
diffs = 0
with sync_playwright() as pw:
    br = pw.chromium.launch(channel='chrome')
    for w in [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '390,768,1100,1440').split(',')]:
        ctx = br.new_context(viewport={'width': w, 'height': 900}, reduced_motion='reduce'); pg = ctx.new_page()
        for p, st in [(p, None) for p in PAGES] + [('/', s) for s in STATES] + [(q, 'detalles') for q in ('/#servicio-extranjero', '/#servicio-campamentos', '/#servicio-verano-extranjero', '/estudiar-en-el-extranjero/irlanda/')]:
            if st == 'menu' and w > 1024: continue
            if st == 'desplegable' and w <= 1024: continue
            a, b = dump(pg, A + p, st), dump(pg, B + p, st)
            if len(a) != len(b): print(w, p, st, 'NODOS', len(a), len(b)); diffs += 1; continue
            keys = [ka for (ka, sa), (kb, sb) in zip(a, b) if sa != sb]
            if keys:
                diffs += 1; print(w, p, st or '', len(keys), 'elementos distintos', flush=True)
                da_ = dict(dump(pg, A + p, st, keys[:6])); db_ = dict(dump(pg, B + p, st, keys[:6]))
                for k in keys[:6]:
                    x = dict(t.split(':', 1) for t in str(da_.get(k)).split(';') if ':' in t); y = dict(t.split(':', 1) for t in str(db_.get(k)).split(';') if ':' in t)
                    print('    ', k[:70], {q: (x.get(q), y.get(q)) for q in set(x) | set(y) if x.get(q) != y.get(q)} if x and y else 'sin detalle', flush=True)
        ctx.close()
    br.close()
print('páginas con diferencias:', diffs)
