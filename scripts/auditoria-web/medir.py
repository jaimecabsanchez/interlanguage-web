"""Mide páginas con Chrome (Playwright): LCP, FCP, CLS, TBT aproximado, bytes y peticiones, errores de consola y CSP.
Móvil: 412x823, DPR 2.625, CPU x4, red «Slow 4G» de Lighthouse (150 ms, 1,6 Mbps bajada, 750 kbps subida).
Uso: python3 medir.py BASE_URL salida.json [rondas] [páginas separadas por comas] [solo-movil]"""
import json, sys, statistics
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/'); OUT = sys.argv[2]; ROUNDS = int(sys.argv[3]) if len(sys.argv) > 3 else 3
PAGES = [p for p in (sys.argv[4].split(',') if len(sys.argv) > 4 else ['/', '/#servicio-extranjero', '/#servicio-campamentos', '/#servicio-verano-extranjero', '/#servicio-extraescolar', '/#servicio-metodologia', '/estudiar-en-el-extranjero/reino-unido/', '/index-en.html', '/legal.html'])]

INIT = """
window.__m = {lcp:0, cls:0, lt:[], lcpEl:''};
new PerformanceObserver(l => { for (const e of l.getEntries()) { window.__m.lcp = e.startTime; window.__m.lcpEl = (e.element && (e.element.currentSrc || e.element.tagName + '.' + e.element.className)) || e.url || ''; } }).observe({type:'largest-contentful-paint', buffered:true});
new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__m.cls += e.value; }).observe({type:'layout-shift', buffered:true});
new PerformanceObserver(l => { for (const e of l.getEntries()) window.__m.lt.push([e.startTime, e.duration]); }).observe({type:'longtask', buffered:true});
"""

def run(pw, url, mobile):
    b = pw.chromium.launch(channel='chrome', headless=True)
    ctx = b.new_context(viewport={'width': 412, 'height': 823} if mobile else {'width': 1440, 'height': 900},
                        device_scale_factor=2.625 if mobile else 1, is_mobile=mobile, has_touch=mobile)
    pg = ctx.new_page(); cdp = ctx.new_cdp_session(pg)
    cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
    if mobile:
        cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6e6/8*0.9, 'uploadThroughput': 750e3/8*0.9})
        cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    tot = {'bytes': 0, 'req': 0, 'img': 0, 'font': 0, 'js': 0, 'css': 0}
    def on_fin(e):
        tot['bytes'] += e.get('encodedDataLength', 0)
    kinds = {}
    def on_resp(e):
        kinds[e['requestId']] = e.get('type', '')
    def on_fin2(e):
        t = kinds.get(e['requestId'], ''); n = e.get('encodedDataLength', 0); tot['req'] += 1
        k = {'Image': 'img', 'Font': 'font', 'Script': 'js', 'Stylesheet': 'css'}.get(t)
        if k: tot[k] += n
    cdp.on('Network.loadingFinished', on_fin); cdp.on('Network.responseReceived', on_resp); cdp.on('Network.loadingFinished', on_fin2)
    errs = []
    pg.on('console', lambda m: errs.append(m.text[:200]) if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: errs.append('JS: ' + str(e)[:200]))
    pg.add_init_script(INIT)
    pg.goto(url, wait_until='load', timeout=120000)
    pg.wait_for_timeout(3500)
    m = pg.evaluate("""() => { const p = performance.getEntriesByType('paint').find(e => e.name === 'first-contentful-paint');
        const fcp = p ? p.startTime : 0; const tbt = window.__m.lt.filter(([s]) => s > fcp).reduce((a, [s, d]) => a + Math.max(0, d - 50), 0);
        return {fcp, lcp: window.__m.lcp, lcpEl: window.__m.lcpEl, cls: window.__m.cls, tbt, dom: document.getElementsByTagName('*').length}; }""")
    b.close()
    m.update(tot); m['errors'] = errs
    return m

res = {}
with sync_playwright() as pw:
    for mobile in ((True,) if len(sys.argv) > 5 else (True, False)):
        for p in PAGES:
            runs = [run(pw, BASE + p, mobile) for _ in range(ROUNDS)]
            key = ('movil ' if mobile else 'escritorio ') + p
            med = {k: round(statistics.median(r[k] for r in runs), 3) for k in ('fcp', 'lcp', 'cls', 'tbt', 'bytes', 'req', 'img', 'font', 'js', 'css', 'dom')}
            med['lcpEl'] = runs[-1]['lcpEl'][-90:]; med['errors'] = sorted(set(sum((r['errors'] for r in runs), [])))
            res[key] = med
            print(key, {k: med[k] for k in ('fcp', 'lcp', 'cls', 'tbt', 'bytes', 'req')}, med['lcpEl'], med['errors'][:3], flush=True)
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
