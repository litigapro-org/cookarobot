# cookarobot.com

Landing de Cook a Robot. Una sola página fuente (`index.html`) con una landing por sector, publicada con **GitHub Pages** desde la rama `main` a través de GitHub Actions.

## Cómo se publica

Cada push a `main` lanza el workflow `.github/workflows/pages.yml`, que ejecuta `build.py` y despliega la carpeta `_site/` (no se versiona). Tarda alrededor de un minuto.

- `index.html` — la página entera: home y todas las landings (CSS y SVG en línea; solo carga Google Fonts).
- `build.py` — genera `_site/`: la home, **una página por landing con su propio `title`, descripción, canonical y Open Graph** (`hospitales.html` → `cookarobot.com/hospitales`, `clinicas/dental.html` → `/clinicas/dental`…), más `404.html` (la home con router, para rutas desconocidas), `sitemap.xml` y `robots.txt`.
- `CNAME` — el dominio propio. No borrar: sin él GitHub Pages olvida el dominio.
- `.nojekyll` — evita que GitHub procese el sitio con Jekyll.

### Rutas

Las landings viven en rutas limpias: `/cita`, `/despachos`, `/fondos`, `/hospitales`, `/clinicas`, `/clinicas/dental`, `/clinicas/dermatologia`, `/clinicas/estetica`, `/clinicas/oftalmologia`, `/clinicas/general`, `/clinicas/pediatria`, `/mantenimiento`, `/gestorias`, `/ingesta`, `/seguridad`, `/docpro`, `/analystpro`, `/clinicrobot`, `/automatizaciones`, `/sectores`. Las secciones de una landing van con almohadilla (`/clinicas/dental#demo`) y las de la home como `/#casos`.

El router de `index.html` lee `location.pathname`: `/clinicas/dental` enseña el bloque `id="l-clinicas-dental"`. Los enlaces antiguos con almohadilla (`#hospitales`) se redirigen a la ruta limpia. Para añadir una landing nueva basta con un `<div class="landing" id="l-<ruta>">`, su clave en la lista `L` del router y una tarjeta; `build.py` la recoge sola.

## Reserva de cita (`/cita`)

El botón «Empieza tu piloto» (y «Pide una demo» de las landings) lleva a `/cita`, una landing más con el calendario de Google incrustado.

- El calendario sale de **Google Calendar → Crear → Horario de citas**. Una vez publicado, *Compartir → Insertar en una web* da una dirección que acaba en `?gv=true`: es la que se pega en el atributo `data-src` del `<div class="agenda" id="agenda">` de `index.html`.
- **Mientras `data-src` esté vacío**, la tarjeta no enseña un hueco en blanco: cambia sola a «Escríbenos y te proponemos hueco» con el correo.
- El calendario **no se carga al abrir la página**, sino al pulsar «Ver los huecos disponibles». Es a propósito: la [política de cookies](pages/cookies.html) dice que la web no llama a terceros, y así sigue siendo verdad hasta que el visitante lo pide. Si algún día se quiere cargar de entrada, hay que cambiar también esa página.

## Landings de clínicas (generadas)

Las seis landings de clínica (dental, dermatología, medicina estética, oftalmología, medicina general y pediatría) y el hub `/clinicas` **no se editan en `index.html`**: salen de `tools/clinicas/`.

- `tools/clinicas/base.html` — la landing dental importada del artboard de Claude Design, con el token `{SLUG}`. Es la fuente: lo que se cambie aquí sale en las cuatro.
- `tools/clinicas/card.html` — la tarjeta de sector (home y `/sectores`).
- `tools/clinicas/gen.py` — una especificación por especialidad (textos, fotos simuladas, iconos y el widget propio: periodontograma, mapa corporal, plan facial, refracción, constantes, curvas de crecimiento) y la capa de microinteracciones compartida (revelado al hacer scroll, contadores, dictado que se escribe solo, hover en tarjetas y botones). Escribe en `index.html` entre `<!-- clinicas:start -->` y `<!-- clinicas:end -->` y entre `<!-- clinicas-cards:start -->` y `<!-- clinicas-cards:end -->`.

```powershell
python tools/clinicas/gen.py
```

Para una especialidad nueva: añadir su entrada en `SPECS` (con los textos que cambian respecto a la dental), su slug en `ORDER`, y ejecutar el generador.

## Cambios

1. Rama nueva desde `main`.
2. Editar `index.html` (o `tools/clinicas/` y regenerar).
3. Comprobar en local: `python build.py` y servir `_site/` con un servidor que resuelva `/foo` → `foo.html` (como hace Pages).
4. Pull request → revisar → fusionar. Al fusionar se publica solo.

## Puesta en marcha (ya hecha el 2026-12-09)

1. Repo `litigapro-org/cookarobot` público (GitHub Pages en un repo privado exige plan de pago).
2. Settings → Pages → *Build and deployment* → Source: **GitHub Actions**.
3. *Custom domain* = `cookarobot.com`, con *Enforce HTTPS*.
4. DNS en Hostinger (solo registrador y DNS; el hosting ya no se usa): cuatro registros `A` para `@` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`, y un `CNAME` para `www` → `litigapro-org.github.io`.
