# kevintea.github.io

**English** | [Español](#español)

Personal website and professional portfolio for Kevin Tea, published with GitHub Pages.

The portfolio introduces Kevin's approach to product risk, functional analysis, AI-assisted
testing and automation. A Playwright workshop example links directly to the test and distinguishes
the existing assertions from a proposed follow-up. The site uses semantic HTML and CSS without
a build step or JavaScript.

[Psynaps](./index.html#psynaps) is the featured product. Kevin describes his own release
responsibilities. Usage figures come from [Psynaps](https://psynaps.app/) and are static.

[Household Budget](./index.html#budget) illustrates an installment rounding test from the
expense manager project with synthetic amounts. Switch between the original and mutated
examples with arrow keys. The portfolio renders the expected outcomes locally.

## Structure

- `/index.html`: canonical English version.
- `/es/index.html`: maintained Spanish peer.
- `/css/site.css`: shared responsive and accessible visual system.
- `/404.html`: custom recovery page.
- `/google-clone`, `/todo-list`, `/ecclesiastical-cards`: preserved historical learning exercises;
  they are not part of the current portfolio narrative.

## Local preview

Serve the repository root with any static HTTP server. Root-relative paths intentionally mirror the
GitHub Pages deployment at `https://kevintea.github.io/`.

The sun and moon control switches the current page between dark and light. Each language page
starts in dark mode. Expand the experience entries with a click or the keyboard.

Expand each project for a simulated example. In [How I Engineer Quality](./index.html#process),
use the arrow keys to follow seven decisions about one booking. In the Lab, switch between the
original and revised departures to compare the two refund outcomes. The five
[Field Notes](./index.html#notes) open with Enter or Space.

In [Quality Engineering Lab](./index.html#lab), use Tab to reach a group and the arrow keys to
change the case or its inputs. The CSS switches between prepared outcomes for a booking, a
payment retry and an AI-assisted review. These simulations run no transactions or agents.

### Optional browser checks

With Python 3.9+, Playwright for Python and Google Chrome installed, run
`python -B tests/portfolio.py` from the repository root. The checks serve local files through
Playwright's request interception and block external requests, including web fonts. They cover
both languages at four widths, navigation, keyboard interaction and legacy links.

## Español

Sitio personal y portfolio profesional de Kevin Tea, publicado con GitHub Pages.

El portfolio presenta el enfoque de Kevin sobre riesgos de producto, análisis funcional,
pruebas asistidas por IA y automatización. Un ejemplo del taller de Playwright enlaza con
la prueba y distingue las verificaciones actuales de una posible ampliación.
El sitio utiliza HTML semántico y CSS sin compilación ni JavaScript.

[Psynaps](./es/index.html#psynaps) es el producto destacado. Kevin explica su papel en las
decisiones de salida a producción. Las cifras de uso son estáticas y provienen de
[Psynaps](https://psynaps.app/).

[Presupuesto del hogar](./es/index.html#budget) muestra una prueba de redondeo de cuotas del
gestor de gastos con importes ficticios. Usá las flechas para alternar entre el cálculo
original y la mutación. El portfolio muestra los resultados esperados en forma local.

### Estructura

- `/index.html`: versión canónica en inglés.
- `/es/index.html`: versión equivalente mantenida en español.
- `/css/site.css`: sistema visual compartido, responsive y accesible.
- `/404.html`: página de recuperación personalizada.
- `/google-clone`, `/todo-list`, `/ecclesiastical-cards`: ejercicios históricos de aprendizaje
  preservados; no forman parte de la narrativa actual del portfolio.

### Vista local

Servir la raíz del repositorio con cualquier servidor HTTP estático. Las rutas absolutas reflejan
intencionalmente el despliegue de GitHub Pages en `https://kevintea.github.io/`.

El control del sol y la luna cambia el tema de la página actual. Cada idioma comienza en modo
oscuro. Los apartados de experiencia se pueden desplegar con un clic o con el teclado.

Desplegá cada proyecto para ver un ejemplo simulado. En [How I Engineer Quality](./es/index.html#process)
usá las flechas para recorrer siete decisiones sobre una reserva. En el Lab, compará el reintegro
según el horario original y el nuevo. Las cinco [Field Notes](./es/index.html#notas) se abren
con Enter o la barra espaciadora.

En [Quality Engineering Lab](./es/index.html#lab), usá Tab para llegar a cada grupo y las flechas
para cambiar de caso o de opción. El CSS muestra resultados preparados para una reserva, un
reintento de pago y una revisión con IA. Son simulaciones sin transacciones ni agentes en vivo.

### Pruebas opcionales de navegador

Con Python 3.9 o posterior, Playwright para Python y Google Chrome instalados, ejecutar
`python -B tests/portfolio.py` desde la raíz del repositorio. Playwright intercepta las
solicitudes para servir los archivos locales y bloquea las externas, incluidas las fuentes web.
Las pruebas cubren los dos idiomas en cuatro anchos, la navegación, el teclado y los enlaces anteriores.
