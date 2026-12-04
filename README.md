# cookarobot.com

Landing de Cook a Robot. Una sola página estática (`index.html`), publicada con **GitHub Pages** desde la rama `main`.

## Cómo se publica

Cada push a `main` publica automáticamente. No hay build: lo que hay en el repo es lo que sirve cookarobot.com.

- `index.html` — la página entera (CSS y SVG en línea; solo carga Google Fonts).
- `CNAME` — el dominio propio. No borrar: sin él GitHub Pages olvida el dominio.
- `.nojekyll` — evita que GitHub procese el sitio con Jekyll.

## Cambios

1. Rama nueva desde `main`.
2. Editar `index.html`.
3. Pull request → revisar → fusionar. Al fusionar se publica solo (tarda ~1 minuto).

## Puesta en marcha (una sola vez)

1. **Crear el repositorio** en la organización `cookarobot` de GitHub (público; GitHub Pages con dominio propio en repo privado requiere plan de pago) y subir este contenido (desde GitHub Desktop: *Add local repository* → *Publish repository*).
2. **Activar Pages**: Settings → Pages → *Build and deployment* → Source: *Deploy from a branch* → Branch `main`, carpeta `/ (root)` → Save.
3. **Dominio**: en esa misma pantalla, *Custom domain* = `cookarobot.com` → Save. Cuando el DNS resuelva, marcar *Enforce HTTPS*.
4. **DNS en Hostinger** (panel del dominio → DNS / Name servers → registros):
   - Borrar los registros `A` y `AAAA` actuales de `@` (los que apuntan al hosting de Hostinger).
   - Añadir cuatro registros `A` para `@`:
     - `185.199.108.153`
     - `185.199.109.153`
     - `185.199.110.153`
     - `185.199.111.153`
   - Añadir un `CNAME` para `www` → `<organización>.github.io` (por ejemplo `cookarobot.github.io`).
   - Propaga en minutos, hasta unas horas como mucho.
5. Comprobar: `https://cookarobot.com` debe servir la página con candado.

El hosting de Hostinger deja de usarse para esta web; el dominio sigue registrado allí.
