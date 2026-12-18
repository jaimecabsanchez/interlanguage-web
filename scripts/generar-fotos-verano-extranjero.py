#!/usr/bin/env python3
# Fotos de «Campamentos de verano en el extranjero» (rediseño del 18-12-2026).
# Origen: fotos autorizadas de los proveedores (carpeta del equipo de IA, fuera del repo). Sin IA, sin filtros ni enfoque:
# solo recorte y reducción con Lanczos. Única excepción, retoques locales a mano (retoca_remo, 18-12-2026, pedido por Jaime):
# pulsera con la bandera de España pasada a marino y escudos con el nombre del colegio rellenados con la tela de alrededor. Escalera AVIF + WebP cada ~1,2x y un JPG de reserva (ver «Nitidez en Retina»).
# Si cambias una foto o un recorte, cambia el nombre (_headers marca las imágenes como immutable).
# uso: python3 scripts/generar-fotos-verano-extranjero.py      (Pillow >= 11.3: AVIF nativo)
from PIL import Image, ImageFilter
import numpy as np
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'web-publica', 'images', 'verano') + '/'
EQ = os.path.expanduser('~/Desktop/01 Interlanguage/Colegios, dossiers y docs internos/equipo-ia')
ELEG = EQ + '/FOTOS ELEGIDAS/Campamentos de verano/'
RAT = EQ + '/colegios/Ratcliffe College/fotos-autorizadas/'
WIN = EQ + '/colegios/Winchester College Summer Programme/fotos-autorizadas/'
BLI = EQ + '/colegios/The Bliss/fotos-autorizadas/'

STEPS = [300, 380, 470, 580, 710, 860, 1030, 1240, 1500, 1800]

# nombre: (archivo, recorte (proporción ancho/alto, foco x, foco y) o None, ancho máximo[, retoque])
FOTOS = {
    # cabecera
    'vx-hero-campamento': (ELEG + '02 GISS Gordonstoun - grupo con camisetas azules.jpg', None, 1800),
    # tipos de programa (3:2)
    'vx-mod-ingles':      (RAT + 'Web-verano-grupo-chicas-IMG-155.jpg', (3/2, .5, .5), 1500),
    'vx-mod-liderazgo':   (WIN + 'horizons-conversacion-web-CHW64.jpg', (3/2, .5, .5), 1500),
    'vx-mod-academico':   (WIN + 'profesor-con-alumnas-biblioteca.jpg', (3/2, .5, .5), 1500),
    'vx-mod-aventura':    (ELEG + '03 GISS Gordonstoun - canoas.jpg', (3/2, .5, .6), 1500),
    'vx-mod-musica':      (RAT + 'Video-piano-de-cola-03m12s.jpg', (3/2, .45, .5), 1500),
    'vx-mod-deporte':     (RAT + 'Imme-p15-x603.jpeg', (3/2, .5, .45), 1500),
    # lo que cabe en un verano
    'vx-exp-surf':        (ELEG + '04 GISS Gordonstoun - surf.jpg', None, 1207),
    'vx-exp-velero':      (ELEG + '08 GISS Gordonstoun - velero.jpg', None, 1800),
    'vx-exp-futbol':      (WIN + 'actividad-futbol.jpg', None, 1500),
    'vx-exp-arte':        (RAT + 'Summ-p16-taller-arte-dos-alumnos.jpeg', None, 1500),
    'vx-exp-londres':     (ELEG + '13 BLISS - Londres en Buckingham.jpg', None, 1241),
    'vx-exp-cocina':      (RAT + 'Summ-p18-cocina-dos-alumnas.jpeg', None, 930),
    'vx-exp-barca':       (ELEG + '16 Ratcliffe verano - paseo en barca.jpeg', None, 1529),
    # un día en el programa
    'vx-dia-ingles':      (ELEG + '17 Ratcliffe verano - en clase.jpeg', None, 1231),
    'vx-dia-academico':   (WIN + 'alumna-con-paneles-proyecto.jpg', (4/5, .5, .45), 1500),
    'vx-dia-clarinete':   (RAT + 'Video-clarinete-manos-00m47s.jpg', (1, .6, .5), 1500),
    'vx-dia-remo':        (RAT + 'Web-deporte-remo-390of679.jpg', (3/2, .55, .5), 1500, 'retoca_remo'),
    # cuestionario (foto al lado, 4:5)
    'vx-encaje-cuerdas':  (ELEG + '05 GISS Gordonstoun - cuerdas en el bosque.jpg', (4/5, .55, .5), 1200),
}

# miniaturas del cuestionario (una sola, 520 px)
MINIS = {
    'vx-q-tenis':     (WIN + 'actividad-tenis.jpg', None),
    'vx-q-orientacion': (ELEG + '07 GISS Gordonstoun - carrera de orientacion en el bosque.jpg', (4/3, .55, .5)),
    'vx-q-noria':     (ELEG + '12 BLISS - Londres con la noria.jpg', None),
    'vx-q-montana':   (ELEG + '01 GISS Gordonstoun - grupo en la montana con lago.jpg', (4/3, .5, .7)),
    'vx-q-arte':      (ELEG + '10 GISS Gordonstoun - taller de arte.jpg', None),
    'vx-q-castillo':  (ELEG + '11 BLISS - excursion a un castillo.jpg', None),
    'vx-q-grupo':     (BLI + 'folleto-p04-trabajo-en-grupo.jpg', None),
}


def crop(im, c):
    """Recorta el mayor rectángulo con la proporción pedida, centrado en el foco (fracciones de 0 a 1)."""
    if not c:
        return im
    ratio, fx, fy = c
    w, h = im.size
    cw, ch = (w, round(w / ratio)) if w / h < ratio else (round(h * ratio), h)
    x0 = min(max(round(fx * w - cw / 2), 0), w - cw)
    y0 = min(max(round(fy * h - ch / 2), 0), h - ch)
    return im.crop((x0, y0, x0 + cw, y0 + ch))


# ---------- retoques locales ----------
def recolor_band(im, box):
    x0, y0, x1, y1 = box
    reg = im.crop(box)
    hsv = np.asarray(reg.convert('HSV')).astype(float)
    H = hsv[..., 0] * 360 / 255; S = hsv[..., 1] / 255; V = hsv[..., 2] / 255
    mask = (S > 0.45) & ((H < 16) | (H > 335) | ((H > 30) & (H < 70)))
    mi = Image.fromarray((mask * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    m = np.asarray(mi).astype(float)[..., None] / 255
    navy = np.array([38, 48, 82], float)
    lum = (0.35 + 0.9 * V)[..., None]
    new = np.clip(navy * lum, 0, 255)
    a = np.asarray(reg).astype(float)
    out = a * (1 - m) + new * m
    im.paste(Image.fromarray(out.astype('uint8')), (x0, y0))

def coons(a, x0, y0, x1, y1, grain=2.0, feather=10, seed=1, left=True):
    """Rellena la caja con un parche de Coons: encaja con los cuatro bordes y añade un grano suave."""
    k = 3
    T = a[y0-k:y0, x0:x1].mean(axis=0); B = a[y1:y1+k, x0:x1].mean(axis=0)
    L = a[y0:y1, x0-k:x0].mean(axis=1); R = a[y0:y1, x1:x1+k].mean(axis=1)
    def sm(e, r=25):
        k_ = np.exp(-0.5 * (np.arange(-2*r, 2*r+1) / r) ** 2); k_ /= k_.sum()
        p = np.pad(e, ((2*r, 2*r), (0, 0)), mode='edge')
        return np.stack([np.convolve(p[:, c], k_, mode='valid') for c in range(3)], axis=1)
    T, B, L, R = sm(T), sm(B), sm(L), sm(R)
    if not left:
        L = R.copy(); T = np.repeat(T[-1:], len(T), axis=0); B = np.repeat(B[-1:], len(B), axis=0)
    h, w = y1 - y0, x1 - x0
    v = np.linspace(0, 1, h)[:, None, None]; u = np.linspace(0, 1, w)[None, :, None]
    Lv = T[None] * (1 - v) + B[None] * v
    Lh = L[:, None] * (1 - u) + R[:, None] * u
    c00, c01, c10, c11 = (T[0] + L[0]) / 2, (T[-1] + R[0]) / 2, (B[0] + L[-1]) / 2, (B[-1] + R[-1]) / 2
    Bl = c00 * (1-u) * (1-v) + c01 * u * (1-v) + c10 * (1-u) * v + c11 * u * v
    fill = Lv + Lh - Bl
    fim = Image.fromarray(np.clip(fill, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(4))
    fill = np.asarray(fim).astype(float)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, grain, (h, w, 1))
    fill = fill + n
    m = np.ones((h, w))
    for i in range(feather):
        q = (i + 1) / (feather + 1)
        m[i, :] = np.minimum(m[i, :], q); m[-1 - i, :] = np.minimum(m[-1 - i, :], q)
        m[:, i] = np.minimum(m[:, i], q); m[:, -1 - i] = np.minimum(m[:, -1 - i], q)
    m = m[..., None]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + fill * m

def blur_fill(a, box, pad=300, sigma=38, feather=26):
    """Zona desenfocada: rellena la caja con la media ponderada (convolución normalizada) de la tela azul de alrededor."""
    x0, y0, x1, y1 = box
    X0, Y0, X1, Y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    win = a[Y0:Y1, X0:X1]
    valid = (win[..., 2] > win[..., 0] + 5).astype(float)            # tela azul, no pelo ni piel
    valid[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 0
    def g(arr, sg):
        r = int(3 * sg); k_ = np.exp(-0.5 * (np.arange(-r, r + 1) / sg) ** 2); k_ /= k_.sum()
        p = np.pad(arr, r, mode='reflect')
        p = np.apply_along_axis(lambda c: np.convolve(c, k_, mode='valid'), 0, p)
        return np.apply_along_axis(lambda c: np.convolve(c, k_, mode='valid'), 1, p)
    def nc(sg):
        w_ = g(valid, sg)
        return np.stack([g(win[..., c] * valid, sg) for c in range(3)], axis=-1) / (w_[..., None] + 1e-6), w_
    f1, w1 = nc(sigma); f2, w2 = nc(sigma * 3)
    t_ = np.clip(w1 / 0.25, 0, 1)[..., None]
    fill = f1 * t_ + f2 * (1 - t_)
    m = np.zeros(win.shape[:2]); m[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 255
    m = np.asarray(Image.fromarray(m.astype('uint8')).filter(ImageFilter.GaussianBlur(feather / 2))).astype(float)[..., None] / 255
    a[Y0:Y1, X0:X1] = win * (1 - m) + fill * m

def retoca_remo(im):
    """Foto de ciencia del deporte: pulsera con la bandera en tono marino y sin escudos con el nombre del colegio."""
    recolor_band(im, (2458, 2030, 2590, 2275))
    a = np.asarray(im).astype(float).copy()
    coons(a, 2490, 1462, 2770, 1790)
    blur_fill(a, (3800, 1420, 4100, 1820))
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))


def main():
    os.makedirs(OUT, exist_ok=True)
    solo = set(sys.argv[1:])          # opcional: nombres concretos, p. ej. vx-dia-deporte
    for name, spec in FOTOS.items():
        src, c, cap = spec[:3]
        if solo and name not in solo:
            continue
        im = Image.open(src).convert('RGB')
        if len(spec) > 3:
            im = globals()[spec[3]](im)
        im = crop(im, c)
        if im.width > cap:
            im = im.resize((cap, round(im.height * cap / im.width)), Image.LANCZOS)
        native = im.width
        widths = [w for w in STEPS if w < native * 0.97] + [native]
        for w in widths:
            r = im if w == native else im.resize((w, round(im.height * w / native)), Image.LANCZOS)
            r.save('%s%s-%d.webp' % (OUT, name, w), quality=82, method=6)
            r.save('%s%s-%d.avif' % (OUT, name, w), quality=60)
        fb = min(native, 1030)
        r = im if fb == native else im.resize((fb, round(im.height * fb / native)), Image.LANCZOS)
        r.save('%s%s.jpg' % (OUT, name), quality=82, optimize=True, progressive=True)
        print(name, im.size, widths)
    for name, (src, c) in MINIS.items():
        if solo and name not in solo:
            continue
        im = crop(Image.open(src).convert('RGB'), c)
        w = min(520, im.width)
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save('%s%s-%d.webp' % (OUT, name, w), quality=80, method=6)
        print(name, im.size)


if __name__ == '__main__':
    main()
