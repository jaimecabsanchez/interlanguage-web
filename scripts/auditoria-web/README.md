# Herramientas de la auditoría web (22-12-2026)

Scripts para medir y comprobar la web pública en local, sin Node ni Lighthouse. Usan Python 3 y Playwright
(`pip3 install playwright`; usan el Google Chrome instalado y el WebKit de Playwright). Nada de esto se publica:
viven fuera de `web-publica/`.

| Script | Para qué |
|---|---|
| `servidor_netlify.py RAIZ PUERTO` | Sirve una copia de `web-publica/` como lo haría Netlify: aplica `_headers` (CSP incluida), comprime con gzip y responde `404.html` en rutas que no existen. Así los errores de CSP salen en local. |
| `medir.py URL salida.json [rondas] [páginas] [solo-movil]` | LCP, FCP, CLS, TBT aproximado, bytes y peticiones por página. Móvil simulado: 412×823, DPR 2,625, CPU ×4 y red «Slow 4G» (150 ms, 1,6 Mbps). Da la mediana de las rondas. |
| `accesibilidad.py URL` | Contraste de texto (AA), objetivos táctiles < 24 px, texto < 12 px y desbordamiento a 320 px. Avisa de más (texto sobre foto, colores `color(srgb …)`): revisar cada aviso. |
| `comparar_estilos.py URL_A URL_B [anchos]` | Compara el estilo calculado de **cada elemento** (y `::before`/`::after`) entre dos versiones, en 15 páginas y varios estados (menú, desplegable, contacto, errores, desplegables abiertos). Cero diferencias = el cambio no altera nada visible. Mucho más fiable que comparar capturas, que cambian entre dos cargas de la misma versión. |
| `podar_css.py web-publica css/x.css …` | Quita del CSS los selectores que no pueden coincidir con nada (clase o id que no aparece en ningún HTML ni JS). Respeta `:not()/:is()/:where()/:has()`, los prefijos y sufijos que el JS concatena (`'tiles--' + n`, `pre + '-bg'`) y `.why-*` (se guarda por si vuelve). **Verificar siempre después con `comparar_estilos.py`.** |

Uso típico (desde la raíz del repo):

```bash
# copia «antes» (último commit) y «después» (árbol de trabajo)
mkdir -p /tmp/antes && git archive HEAD web-publica | tar -x -C /tmp/antes
python3 scripts/auditoria-web/servidor_netlify.py /tmp/antes/web-publica 8764 &
python3 scripts/auditoria-web/servidor_netlify.py web-publica 8763 &
python3 scripts/auditoria-web/comparar_estilos.py http://127.0.0.1:8764 http://127.0.0.1:8763
python3 scripts/auditoria-web/medir.py http://127.0.0.1:8763 despues.json 3
```

Limitaciones: el servidor local es HTTP/1.1 sin prioridades, así que las cifras absolutas de LCP salen peores que en
Netlify (HTTP/2). Sirven para comparar antes y después con el mismo método, no como nota de Lighthouse.
