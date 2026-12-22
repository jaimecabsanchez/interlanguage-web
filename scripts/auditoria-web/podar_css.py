"""Quita del CSS los selectores que no pueden coincidir con nada: los que usan una clase o un id que no aparece
en ningún HTML ni JS de web-publica/. Respeta comentarios, @keyframes, @font-face, los selectores con :not()/:is()/
:where()/:has(), los prefijos y sufijos que el JS concatena (se detectan solos: 'tiles--' + n, pre + '-bg') y .why-*,
que AGENTS.md pide conservar. Verificar SIEMPRE después con comparar_estilos.py.
Uso: python3 podar_css.py RUTA_WEB_PUBLICA archivo.css [...]  (escribe en su sitio e informa de lo quitado)"""
import glob, os, re, sys

ROOT = sys.argv[1]
KEEP_PREFIX = ('why-',)   # AGENTS.md: se conserva por si vuelve
# prefijos que el JS concatena ('tiles--' + n, 'cx-' + lado…): se calculan, no se escriben a mano
_js = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(ROOT, 'js/*.js')))
KEEP_PREFIX += tuple(sorted(set(re.findall(r'([A-Za-z][\w-]*-)[\'"]\s*\+', _js))))
KEEP_SUFFIX = tuple(sorted(set(re.findall(r'\+\s*[\'"](-[\w-]+)', _js))))   # pre + '-bg' …
corpus = ''
for f in glob.glob(os.path.join(ROOT, '**/*.html'), recursive=True) + glob.glob(os.path.join(ROOT, 'js/*.js')):
    if '/propuestas/' in f:
        continue
    corpus += open(f, encoding='utf-8').read()
TOKENS = set(re.findall(r'[A-Za-z][\w-]*', corpus))


def selector_alive(sel):
    if re.search(r':(not|is|where|has|matches)\(', sel):
        return True   # con pseudoclases funcionales no se poda (una clase ausente dentro de :not() coincide siempre)
    s = re.sub(r'"[^"]*"|\'[^\']*\'', '', sel)          # sin cadenas de atributos
    s = re.sub(r'\[[^\]]*\]', '', s)
    for name in re.findall(r'[.#]([A-Za-z_][\w-]*)', s):
        if name.startswith(KEEP_PREFIX) or name.endswith(KEEP_SUFFIX) or any(x in name for x in KEEP_SUFFIX):
            continue
        if name not in TOKENS:
            return False
    return True


def split_top(sel):
    out, depth, cur = [], 0, ''
    for ch in sel:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return out


def find_block_end(s, i):
    """i apunta a '{'; devuelve el índice de su '}' (saltando comentarios y cadenas)."""
    depth, n = 0, len(s)
    while i < n:
        if s.startswith('/*', i):
            i = s.index('*/', i) + 2; continue
        c = s[i]
        if c in '"\'':
            j = i + 1
            while s[j] != c:
                j += 2 if s[j] == '\\' else 1
            i = j + 1; continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError('llave sin cerrar')


removed = []


def process(s):
    out, i, n = [], 0, len(s)
    while i < n:
        if s.startswith('/*', i):
            j = s.index('*/', i) + 2; out.append(s[i:j]); i = j; continue
        if s[i] in ' \t\r\n}':
            out.append(s[i]); i += 1; continue
        # prelude hasta '{' o ';'
        j = i
        while j < n and s[j] not in '{;':
            if s.startswith('/*', j):
                j = s.index('*/', j) + 2; continue
            j += 1
        if j >= n:
            out.append(s[i:]); break
        prelude = s[i:j]
        if s[j] == ';':
            out.append(s[i:j + 1]); i = j + 1; continue
        end = find_block_end(s, j)
        body = s[j + 1:end]
        p = prelude.strip()
        if p.startswith('@'):
            if re.match(r'@(media|supports|container|layer|document)\b', p):
                inner = process(body)
                if re.sub(r'/\*.*?\*/', '', inner, flags=re.S).strip() == '':
                    removed.append(p[:60] + ' {vacío}')
                else:
                    out.append(prelude + '{' + inner + '}')
            else:
                out.append(s[i:end + 1])
        else:
            lead = prelude[:len(prelude) - len(prelude.lstrip())]
            sels = split_top(p)
            alive = [x for x in sels if selector_alive(x)]
            if not alive:
                removed.append(p[:90])
                # quita también el salto de línea que le sigue si la regla ocupaba su propia línea
            elif len(alive) < len(sels):
                removed.append('(parcial) ' + ', '.join(x.strip() for x in sels if x not in alive)[:90])
                sep = ',\n' if '\n' in p else ', '
                out.append(lead + sep.join(x.strip() for x in alive) + '{' + body + '}')
            else:
                out.append(s[i:end + 1])
        i = end + 1
    return ''.join(out)


for css in sys.argv[2:]:
    removed.clear()
    src = open(css, encoding='utf-8').read()
    new = process(src)
    new = re.sub(r'\n[ \t]*\n([ \t]*\n)+', '\n\n', new)        # sin huecos de varias líneas
    new = re.sub(r'(?m)^[ \t]+$', '', new)
    open(css, 'w', encoding='utf-8').write(new)
    print(f'{css}: {len(src.encode())/1024:.1f} → {len(new.encode())/1024:.1f} KB · {len(removed)} reglas/selectores quitados')
