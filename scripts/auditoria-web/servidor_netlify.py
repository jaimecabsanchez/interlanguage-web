"""Servidor local que imita a Netlify lo justo para medir: aplica web-publica/_headers (CSP, caché),
comprime con gzip el texto y sirve 404.html en rutas inexistentes. Uso: python3 servidor_netlify.py RAIZ PUERTO"""
import gzip, http.server, os, re, sys, fnmatch

ROOT = os.path.abspath(sys.argv[1]); PORT = int(sys.argv[2])

def parse_headers(path):
    rules, cur = [], None
    for line in open(path, encoding='utf-8'):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if not line.startswith((' ', '\t')):
            cur = (line.strip(), []); rules.append(cur)
        elif cur and ':' in line:
            k, v = line.strip().split(':', 1); cur[1].append((k.strip(), v.strip()))
    return rules

RULES = parse_headers(os.path.join(ROOT, '_headers'))
TEXT = ('.html', '.css', '.js', '.svg', '.json', '.xml', '.txt')

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path.split('?')[0].split('#')[0]
        fs = os.path.join(ROOT, p.lstrip('/'))
        status = 200
        if os.path.isdir(fs):
            if not p.endswith('/'):
                self.send_response(301); self.send_header('Location', p + '/'); self.end_headers(); return
            fs = os.path.join(fs, 'index.html')
        if not os.path.isfile(fs):
            fs = os.path.join(ROOT, '404.html'); status = 404
        body = open(fs, 'rb').read()
        ctype = self.guess_type(fs)
        enc = None
        if fs.endswith(TEXT) and 'gzip' in self.headers.get('Accept-Encoding', ''):
            body = gzip.compress(body, 6); enc = 'gzip'
        self.send_response(status)
        self.send_header('Content-Type', ctype + ('; charset=utf-8' if fs.endswith(TEXT) else ''))
        self.send_header('Content-Length', str(len(body)))
        if enc: self.send_header('Content-Encoding', enc)
        for pat, hs in RULES:
            if fnmatch.fnmatch(p, pat):
                for k, v in hs:
                    if k.lower() == 'strict-transport-security': continue
                    if k.lower() == 'content-security-policy': v = v.replace('; upgrade-insecure-requests', '')
                    self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)

http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
