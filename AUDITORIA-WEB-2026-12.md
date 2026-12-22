# Auditoría de la web pública · diciembre de 2026

Fecha: 22-12-2026 · Rama: `claude/auditoria-web-9480d7` · Punto de partida: commit `9691fce` (lo publicado hoy: `styles.css?v=166`, `main.js?v=68`).

Alcance: `web-publica/` (lo que publica Netlify en interlanguage.es). No se ha tocado la plataforma, `supabase/`, el despliegue ni los archivos `.env`. Nada se ha subido ni publicado.

Continúa la auditoría del 12-10-2026 (`docs/audits/2026-10-12-auditoria-web-publica.md`). Muchos puntos de entonces ya están resueltos (formularios a Netlify Forms, `AGENTS.md` cerrado al público, aviso de cookies, logo ligero). Aquí solo sale lo que sigue abierto o es nuevo.

---

## Resumen

La web está bien construida. Es HTML, CSS y JS sin dependencias, con cabeceras de seguridad muy buenas, fuentes propias, fotos en AVIF/WebP y una accesibilidad cuidada. No hay secretos en el repositorio ni enlaces rotos. Los fallos están en cuatro sitios:

- **Lo legal**: el aviso legal publicado tiene los huecos sin rellenar.
- **El móvil**: la portada descargaba fotos de páginas que nadie estaba viendo.
- **Google**: cuatro programas y «Quiénes somos» no tienen dirección propia.
- **El mantenimiento**: un tercio del CSS era de diseños retirados, y los dos generadores de páginas ya no funcionan.

### Las 10 mejoras de más impacto

| n.º | Mejora | Gravedad | Estado |
|---|---|---|---|
| 1 | Rellenar el aviso legal y la política de privacidad (hoy dicen «[RAZÓN SOCIAL]», «[CIF]»…) | Crítico | **Decisión de Jaime** (datos + asesor) |
| 2 | La portada en móvil ya no descarga las fotos de las vistas ocultas: **1,54 → 0,79 MB y LCP 6,2 → 4,5 s** | Alto | **Aplicado** (`4d0ed23`) |
| 3 | Dar dirección propia (página real) a Campamentos en Madrid, Extraescolar, Campamentos en el extranjero, Estudiar en el extranjero y Quiénes somos | Alto | Propuesto (decidir las direcciones) |
| 4 | Vídeos de destinos: botón de pausa (WCAG nivel A) y menos peso (≈8 MB en escritorio) | Alto | **Decisión de Jaime** |
| 5 | Quitar el CSS de diseños retirados: **−71 KB sin comprimir; `styles.css` de 50,4 a 40,2 KB comprimido** | Alto | **Aplicado** (`8166c3f`) |
| 6 | Arreglar los dos generadores de páginas (inglés y páginas de país): hoy regenerar rompe la web en inglés | Alto | Propuesto (código) |
| 7 | Reglas de la casa en fotos: varias parecen hechas con IA y una enseña el nombre de una alumna | Alto | **Decisión de Jaime** |
| 8 | Alergias de menores viajan por Netlify Forms sin mención en la política de privacidad | Alto | **Decisión de Jaime** (asesor) |
| 9 | Cargar el JS y el CSS de cada programa solo donde se usa | Medio | Propuesto (código) |
| 10 | Netlify: quitar el script que inyecta en cada página y confirmar que llegan los avisos de formularios | Medio | **Tarea de Jaime** (panel de Netlify) |

---

## Métricas antes y después

Medidas en local con Chrome y Playwright (no hay Node en este Mac, así que no hay Lighthouse). Móvil simulado: 412 × 823, CPU ×4, red «Slow 4G» (150 ms, 1,6 Mbps). Mediana de tres cargas. El servidor local imita a Netlify (aplica `_headers` y comprime), pero usa HTTP/1.1: las cifras absolutas salen **peores** que en producción. Sirven para comparar.

**Móvil** (enlace directo a cada vista)

| Página | FCP | LCP | Peso descargado | Peticiones |
|---|---|---|---|---|
| Portada | 2,0 → 1,7 s | 6,2 → **4,5 s** | 1,54 → **0,79 MB** | 34 → 25 |
| Estudiar en el extranjero | 2,0 → 1,7 s | 7,1 → **6,8 s** | 1,78 → **1,21 MB** | 36 → 28 |
| Campamentos en Madrid | 1,9 → 1,7 s | 5,2 → **4,5 s** | 1,83 → **1,18 MB** | 34 → 26 |
| Campamentos en el extranjero | 2,0 → 1,7 s | 7,0 → **5,2 s** | 1,46 → **0,89 MB** | 34 → 26 |
| Extraescolar | 1,9 → 1,7 s | 5,2 → **3,5 s** | 1,38 → **0,63 MB** | 32 → 23 |
| Quiénes somos | 1,9 → 1,6 s | 1,9 → **1,6 s** | 1,30 → **0,59 MB** | 31 → 25 |
| País (Reino Unido) | 1,9 → 1,6 s | 4,4 → **4,3 s** | 0,72 → **0,70 MB** | 19 → 19 |
| Portada en inglés | 2,0 → 1,7 s | 6,0 → **4,5 s** | 1,54 → **0,79 MB** | 34 → 25 |
| Legal | 1,3 → 1,2 s | 1,3 → **1,2 s** | 0,19 → **0,18 MB** | 6 → 6 |

**Escritorio** (1440 px, sin limitar la red: el LCP no cambia de forma medible, 0,1–0,5 s en ambos casos)

| Página | Peso descargado | Peticiones |
|---|---|---|
| Portada | 1,43 → **0,69 MB** | 37 → 25 |
| Estudiar en el extranjero | 1,49 → **1,01 MB** | 35 → 24 |
| Campamentos en Madrid | 1,46 → **0,84 MB** | 36 → 25 |
| Campamentos en el extranjero | 1,37 → **0,76 MB** | 34 → 23 |
| Extraescolar | 0,71 → **0,71 MB** | 29 → 23 |
| Quiénes somos | 1,30 → **0,63 MB** | 32 → 24 |
| País (Reino Unido) | 0,52 → **0,51 MB** | 18 → 18 |
| Portada en inglés | 1,43 → **0,69 MB** | 37 → 25 |
| Legal | 0,19 → **0,18 MB** | 6 → 6 |

Otras cifras:

- Primera pintura (FCP) en móvil: unos 0,3 s antes en todas las páginas, por la poda del CSS. El LCP de «Estudiar en el extranjero» y de las páginas de país apenas cambia: su foto de cabecera ya era lo primero que se pedía.
- Consola del navegador: antes, un error en cada página (`interest-cohort`); ahora, ninguno.
- CSS de la portada (comprimido): 79,8 → 68,5 KB. `styles.css` sin comprimir: 232 → 172 KB.
- Accesibilidad automática: sin desbordamiento horizontal a 320 px en ninguna página; sin fallos de contraste AA (salvo texto sobre foto, que no se puede medir así); sin campos sin etiqueta, ids duplicados ni botones sin nombre.
- Producción (solo lectura, 22-12-2026): cabeceras de seguridad activas; `/AGENTS.md`, `/form-handler.php` e `/images/nuevas/*` dan 404; `www` redirige a la raíz con 301; Netlify ha procesado las dos definiciones de formulario (señal de que los detecta; que lleguen los avisos por correo no se puede comprobar desde aquí).

---

## Hallazgos por área

Gravedad: **crítico** (riesgo legal o de perder clientes hoy) · **alto** · **medio** · **bajo**.

### 1. Código

| ID | Gravedad | Hallazgo | Estado |
|---|---|---|---|
| C1 | Alto | **Un tercio del CSS era código muerto.** 725 reglas o selectores de `styles.css` (≈60 KB) y otros 143 en `extranjero.css`, `estudiar.css`, `motion.css` y `recorridos.css` usaban clases que ya no existen en ningún HTML ni JS (diseños anteriores de Quiénes somos, extranjero, contacto, campamentos…). Todo ese CSS bloqueaba la primera pintura. | **Aplicado** (`8166c3f`). Se conservan `.why-*` (las notas dicen que se guardan por si vuelven) y las clases que el JS construye al vuelo. Verificado elemento a elemento: cero cambios de estilo en 15 páginas, 4 anchos y 6 estados. |
| C2 | Alto | **El generador de la versión inglesa no reproduce `index-en.html`.** `scripts/traduccion-en/build_en.py` deja en español los textos nuevos de «Quiénes somos» (se tradujeron a mano), cambia «View destination» por «See destination» y apunta las tarjetas de destino a las páginas en español. | Propuesto: pasar a `fixes.json` las traducciones hechas a mano y comprobar que regenerar da un archivo idéntico. Mientras, **no regenerar**: editar los dos archivos. |
| C3 | Alto | **El generador de las páginas de país falla.** `scripts/estudiar-en-el-extranjero/build.py` busca un bloque `.dgrid` que ya no existe en `index.html` y se detiene. | Propuesto: actualizar `Piezas` a la estructura actual. El cambio de esta auditoría en esas páginas ya está también en el generador. |
| C4 | Medio | `index.html` tiene 254 KB y siete vistas en un solo archivo. Es el archivo que más conflictos da entre agentes (lo dice `AGENTS.md`). | Propuesto junto con S1 (páginas reales): cada programa en su archivo. |
| C5 | Medio | **El CI no revisa la web pública.** Solo comprueba la plataforma. Un error de sintaxis en `web-publica/js/` llegaría a producción. | Propuesto: añadir `node --check web-publica/js/*.js` y la comprobación de enlaces internos. No aplicado: sin Node aquí no se puede probar el paso antes de subirlo. |
| C6 | Bajo | `legal.html` usa colores sueltos (`#7a8794`, `#FFF7E6`…) fuera de los tokens. | Propuesto (al revisar el texto legal). |
| C7 | Bajo | La vista «Especialidades» sigue en el HTML (oculta) aunque el programa no está confirmado. Google puede leerla. | Propuesto: quitarla o confirmarla. |
| C8 | — | **Herramientas nuevas** en `scripts/auditoria-web/`: servidor que imita a Netlify, medición de LCP/CLS, comprobación de accesibilidad, comparación de estilos y poda de CSS. | **Aplicado** (`252aec2`). |

Dependencias: no hay. Ni `package.json` ni librerías de terceros en el navegador. No hay nada que actualizar ni CVE que vigilar en la web pública.

Tests: no se han podido ejecutar los de la plataforma (no hay Node en este equipo); no aplican a la web pública. La verificación de la web se ha hecho con los scripts de `scripts/auditoria-web/`.

### 2. Seguridad y privacidad

| ID | Gravedad | Hallazgo | Estado |
|---|---|---|---|
| P1 | **Crítico** | **Aviso legal con los huecos sin rellenar.** `legal.html` publica «Titular: [RAZÓN SOCIAL]», «NIF/CIF: [CIF]», «[DOMICILIO SOCIAL]», «[CORREO DE CONTACTO]» y una caja «Pendiente de revisión… revísalo con un asesor legal». La LSSI obliga a identificar al titular. Ya salía en la auditoría de octubre. | **Decisión de Jaime**: dar razón social, CIF, domicilio y correo, y que lo revise un asesor. |
| P2 | Alto | **Datos de salud de menores en Netlify Forms.** La inscripción al campamento envía alergias, nombre, edad y colegio del niño. Netlify guarda los envíos (empresa de EE. UU.). La política de privacidad habla de «proveedor de alojamiento y correo» sin nombrarlo y no menciona datos de salud. | **Decisión de Jaime** con el asesor: nombrar a Netlify como encargado, base legal para las alergias y plazo de borrado de envíos. |
| P3 | Medio | **Netlify inyecta un script propio** (`/.netlify/scripts/hud`, 11,5 KB) al final de cada página, fuera de `</html>`. Es la barra o insignia de Netlify. | **Tarea de Jaime**: desactivarlo en el panel de Netlify (no se puede desde el repo). |
| P4 | Bajo | `Permissions-Policy` incluía `interest-cohort=()`. Esa directiva ya no existe y Chrome registra un error en la consola en cada página. | **Aplicado** (`3d32ab6`). |
| P5 | Bajo | La CSP permite `style-src 'unsafe-inline'` por los `style="…"` del HTML (unos pocos `object-position`). | Propuesto: pasarlos a clases y quitar `'unsafe-inline'`. Es configuración de producción: no aplicado. |
| P6 | Bajo | La versión en inglés de la página legal no existe; el enlace de privacidad de `index-en.html` lleva a la española. | Propuesto (al rehacer el texto legal). |

Lo que está bien: CSP estricta con hash para el único script en línea (comprobado: el hash coincide), HSTS con `preload`, `X-Frame-Options: DENY`, `nosniff`, `COOP`; ningún secreto en el repo (revisado con patrones de claves, tokens y contraseñas); todos los `target="_blank"` llevan `rel`; campo trampa contra robots en los formularios; ningún campo enviado se pierde (los nombres coinciden con las definiciones de Netlify); `AGENTS.md`, `form-handler.php` y los borradores de fotos dan 404 en producción.

### 3. Rapidez

| ID | Gravedad | Hallazgo | Estado |
|---|---|---|---|
| R1 | Alto | **La portada descargaba fotos de páginas ocultas.** Las cabeceras de Estudiar fuera y Campamentos fuera llevaban `fetchpriority="high"` sin `loading="lazy"`, y lo mismo el carrusel y las fotos del equipo. En móvil eran ≈730 KB de más compitiendo con la foto principal. | **Aplicado** (`4d0ed23`). Las vistas siguen enseñando sus fotos al abrirlas (comprobado en Chrome y Safari, por enlace directo y navegando). Regla nueva en `web-publica/AGENTS.md`. |
| R2 | Alto | **CSS muerto en el camino crítico** (ver C1). | **Aplicado** (`8166c3f`). |
| R3 | Alto | **Vídeos de destinos muy pesados.** Ocho MP4 de 1,6 a 3,2 MB. En escritorio se reproducen los cuatro a la vez al llegar a la sección: ≈8,4 MB. En móvil, uno cada vez (2,3–3,2 MB cada uno). | **Decisión de Jaime**: recomprimir (≈500–800 KB cada uno es razonable para una tarjeta) o dejar solo la foto. Cambia la calidad visual. |
| R4 | Medio | **JS que la portada no necesita.** `extranjero.js` (29 KB comprimido) y `recorridos.js` (20 KB) se descargan y ejecutan en la portada aunque solo sirven en sus vistas. | Propuesto: cargarlos al abrir la vista. |
| R5 | Medio | **Las páginas de país cargan la hoja y el JS de toda la web**: ≈60 KB de CSS y 54 KB de JS (comprimidos) para 25 KB de HTML. | Propuesto: una hoja común pequeña + la de la página. Va con S1. |
| R6 | Medio | **Fuentes: 164 KB precargados** antes de pintar (Newsreader redonda pesa 91 KB: lleva dos ejes variables, peso 500–700 y tamaño óptico 12–72). Se probó quitar la precarga de la cursiva: no mejora el LCP. | Propuesto: recortar el eje óptico al rango que se usa (14–58) o servir dos instancias fijas. Cambia levemente el dibujo: decisión de diseño. |
| R7 | Medio | **432 imágenes sin usar (57 MB) se publican.** 15 MB están en `images/nuevas/` (ya dan 404). No afectan a la velocidad, pero alargan cada despliegue y publican fotos que no se enseñan. | Propuesto: moverlas a `material-fuente/`. Algunas se guardan a propósito (`hero-castillo`, `profesor-ritmo`…): **decisión de Jaime**. |
| R8 | Bajo | La foto de cabecera de las páginas de país no tenía prioridad alta (es su LCP). | **Aplicado** (`b63ece8`), también en el generador. |
| R9 | Bajo | `legal.html`, `404.html` y `llamada.html` pedían `styles.css?v=165`: con caché `immutable`, quien ya las conocía veía la hoja vieja. | **Aplicado** (`cd51de5`). |

Lo que está bien: AVIF/WebP/JPEG con `srcset` bien calculado, fuentes autoalojadas con `font-display: swap`, caché inmutable con versión en el nombre, HTML siempre revalidado, `defer` en todo el JS, cero bloqueos de hilo principal (TBT ≈ 0) y CLS por debajo de 0,04 en todas las páginas.

### 4. UX y accesibilidad

| ID | Gravedad | Hallazgo | Estado |
|---|---|---|---|
| U1 | Alto | **Vídeos en bucle sin forma de pararlos** (escritorio), también con «reducir movimiento» activado. WCAG 2.2.2 (nivel A) pide poder pausar lo que se mueve más de 5 s. Fue una decisión del 05-11-2026. | **Decisión de Jaime**: botón de pausa discreto o respetar «reducir movimiento». |
| U2 | Alto | **Fotos que parecen generadas con IA.** La regla de la casa es «ni fotos de IA». `AGENTS.md` ya marca el Big Ben como IA y duda de `campus-paseo` y `extraescolar-aula`. La foto principal de la portada y los vídeos de destinos («Recreación aérea…», dice su texto alternativo) también lo parecen. | **Decisión de Jaime**: confirmar el origen y sustituir las que lo sean. |
| U3 | Alto | **Nombre de una alumna a la vista.** La miniatura de «Campamentos de verano en Madrid» en «¿Qué programa os interesa?» enseña un gorro de cocinero con un nombre de pila escrito. Regla de la casa: ni nombres de alumnos. | **Decisión de Jaime**: recortar o cambiar la foto (`alumnos-cocinando-banner`). |
| U4 | Medio | **Sin teléfono ni WhatsApp.** Solo hay correo. Para familias españolas, el teléfono da confianza y convierte. El botón flotante de WhatsApp está programado: solo falta el número (`WHATSAPP_NUMBER` en `js/main.js`). | **Decisión de Jaime**: dar el número (y el teléfono, si se quiere publicar). |
| U5 | Medio | **Sin medición.** No hay analítica: no se sabe cuántas familias llegan ni cuántas escriben. Los eventos (`ilTrack`) ya están en el código, apagados. | **Decisión de Jaime**: qué herramienta (recomiendo una sin cookies, p. ej. Plausible o el análisis de Netlify) para no necesitar aviso de cookies. |
| U6 | Bajo | Antetítulos y etiquetas a 11,5 px (`.eyebrow`, `dt` de las fichas, «Aquí empezamos»). WCAG no pone mínimo, pero en móvil cuesta leerlos. | Propuesto: subirlos a 12–13 px. Cambio de diseño. |
| U7 | Bajo | La barra de puntos del carrusel de «Así se vive la experiencia» tiene botones de 15 × 40 px en móvil. Cumple WCAG porque las flechas y las pestañas hacen lo mismo. | Sin cambio. |
| U8 | Bajo | La página legal mezcla «usted» y «tú» («Puede ejercer…», «no te mostramos…»). | Propuesto al rehacer el texto. |

Lo que está bien: un único `h1` visible por vista y foco al `h1` al cambiar de vista; enlace «Saltar al contenido»; menús accesibles con teclado; FAQ con `<details>`; casillas de 24 px; formularios con etiquetas, errores claros y datos que se conservan si falla el envío; contraste AA en todo el texto medible; nada se sale de la pantalla a 320 px.

### 5. SEO

| ID | Gravedad | Hallazgo | Estado |
|---|---|---|---|
| S1 | Alto | **Google ve una sola página para cinco contenidos.** Campamentos en Madrid, Extraescolar, Campamentos en el extranjero, Estudiar en el extranjero (la general) y Quiénes somos son vistas de `index.html` con `#`. No tienen título ni descripción propios para Google y no salen en el sitemap. Las páginas de país (`/estudiar-en-el-extranjero/reino-unido/`…) demuestran que el modelo de páginas reales funciona. | Propuesto: el mismo modelo para los cinco, con direcciones como `/campamentos-verano-madrid/`, `/ingles-extraescolar/`, `/campamentos-verano-extranjero/`, `/estudiar-en-el-extranjero/` y `/quienes-somos/`, y los `#servicio-…` antiguos redirigidos (ya hay mecanismo en `js/rutas.js`). **Jaime decide las direcciones.** |
| S2 | Medio | La descripción de la portada (meta, Open Graph y datos estructurados) anuncia «especialidades en inglés», un programa sin confirmar. | Propuesto: «Extraescolares, campamentos de verano y estudios en el extranjero para niños y jóvenes de 3 a 18 años. Más de 30 años de experiencia, en Madrid y Londres.» Cambia un texto público: decisión de Jaime. |
| S3 | Medio | Las ocho páginas de país comparten la misma imagen para redes sociales (`og-image.jpg`). | Propuesto: una por país, con su foto de cabecera. |
| S4 | Bajo | El rastro de migas (datos estructurados) de las páginas de país enlaza «Estudiar en el extranjero» a `/#servicio-extranjero`. Se arregla solo con S1. | Propuesto. |
| S5 | Bajo | `legal.html` no tenía canónica. | **Aplicado** (`cd51de5`). |
| S6 | Bajo | No hay perfil de empresa de Google ni Search Console comprobables desde aquí. | Tarea de Jaime (si no está hecho). |

Lo que está bien: títulos y descripciones únicos en las páginas de país; canónicas; `hreflang` ES/EN recíproco en páginas y sitemap; datos estructurados válidos (organización, web y migas); `robots.txt` correcto; `404` con `noindex`; redirección `www` → raíz.

---

## Qué se ha aplicado

Todo en la rama `claude/auditoria-web-9480d7`, sin subir. Cada commit tiene una sola intención.

| Commit | Qué |
|---|---|
| `4d0ed23` | Las vistas ocultas ya no descargan sus fotos al abrir la portada (`loading="lazy"` en sus cabeceras, carrusel y equipo). `motion.js?v=5`. Regla nueva en `web-publica/AGENTS.md`. |
| `3d32ab6` | `Permissions-Policy` sin `interest-cohort` (error de consola en Chrome). |
| `cd51de5` | `legal.html`, `404.html` y `llamada.html` con `styles.css?v=166`; canónica en `legal.html`. |
| `b63ece8` | Foto de cabecera de las páginas de país con `fetchpriority="high"` (páginas y generador). |
| `8166c3f` | CSS muerto fuera (868 reglas o selectores); versiones `styles.css?v=167`, `extranjero.css?v=32`, `estudiar.css?v=2`, `motion.css?v=2`, `recorridos.css?v=5`. |
| `252aec2` | Herramientas de medición y verificación en `scripts/auditoria-web/` (con README). |
| último commit | Este informe. |

Cómo se ha verificado: comparación del estilo calculado de cada elemento (cero diferencias) en 15 páginas, a 390, 768, 1100 y 1440 px, con menú, desplegable, contacto, errores de formulario y desplegables abiertos; fotos de cada vista cargadas y visibles en Chrome y WebKit (Safari), por enlace directo y navegando; hash de la CSP comprobado; mediciones antes y después con el mismo método.

---

## Qué queda propuesto (código, sin decisión de marca)

Por orden de impacto. Ninguno cambia textos ni diseño.

1. **Arreglar los generadores** (C2, C3). Hacer que `build_en.py` y `build.py` reproduzcan exactamente los archivos actuales y añadir esa comprobación a una prueba. Es lo primero, porque S1 y cualquier cambio grande dependen de ellos.
2. **Páginas reales para los cinco contenidos** (S1, C4, R5), cuando Jaime fije las direcciones.
3. **JS por vista** (R4): `extranjero.js` y `recorridos.js` solo al abrir su vista. Ahorra ≈50 KB comprimidos de JS en la portada.
4. **CI de la web pública** (C5): sintaxis de `web-publica/js/`, enlaces internos y que regenerar no cambie nada.
5. **Quitar `'unsafe-inline'` de la CSP** (P5) tras pasar los `style="…"` a clases.
6. **Fuentes** (R6) y **vídeos** (R3) más ligeros, si Jaime acepta el cambio visual.

---

## Lo que necesita decisión de Jaime

1. **Aviso legal**: razón social, CIF, domicilio, correo y revisión de un asesor (P1). Incluir Netlify y las alergias en la política de privacidad (P2).
2. **Fotos**: confirmar cuáles son de IA y sustituirlas (U2); cambiar la que enseña el nombre de una alumna (U3).
3. **Vídeos de destinos**: botón de pausa o respetar «reducir movimiento» (U1), y recomprimirlos (R3).
4. **Direcciones de las cinco páginas nuevas** (S1).
5. **Contacto**: número de WhatsApp y, si se quiere, teléfono visible (U4).
6. **Medición**: qué herramienta de analítica, mejor sin cookies (U5).
7. **Panel de Netlify**: quitar el script inyectado (P3) y comprobar con un envío real que llegan los avisos de los formularios.
8. **Textos**: nueva descripción de la portada sin «especialidades» (S2) y qué hacer con la vista «Especialidades» (C7).
9. **Imágenes sin usar**: si se pueden sacar de `web-publica/` (R7).
