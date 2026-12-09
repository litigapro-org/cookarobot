#!/usr/bin/env python3
"""Genera las páginas legales de cookarobot.com en pages/: aviso legal, privacidad y cookies.

Son páginas estáticas ligeras, fuera del router de index.html, con la misma
tipografía y paleta. build.py las copia a la raíz de _site (Pages sirve
/privacidad desde privacidad.html) y las mete en el sitemap.

Los datos del titular viven en TITULAR: lo que esté en None no se pinta. Cuando
haya razón social, NIF, domicilio y datos registrales, rellenarlos aquí y
regenerar (son obligatorios por el art. 10 de la LSSI).

Uso:  python tools/legal/gen.py
"""
import html
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "pages")
sys.stdout.reconfigure(encoding="utf-8")

TITULAR = dict(
    nombre="Cook a Robot",
    razon_social="Santana Digital, S.L.",
    nif=None,
    domicilio="Calle del Calvario, 13, 28012 Madrid (España)",
    registro=None,  # p. ej. "Registro Mercantil de Madrid, tomo …, folio …, hoja …"
    email="team@cookarobot.com",
    web="https://cookarobot.com",
)
FECHA = "9 de diciembre de 2026"

CSS = """
*{box-sizing:border-box;margin:0}
:root{--ink:#121833;--muted:#545B78;--line:#E6E7EE;--bg:#FAFAFC;--card:#FFFFFF;--acc:#3F5BF0;--acc-soft:#EEF0FA}
html{-webkit-text-size-adjust:100%}
body{font-family:'Poppins',Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
.top{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px 24px;border-bottom:1px solid var(--line);background:var(--card)}
.lockup{display:inline-flex;align-items:center;gap:10px;font-weight:700;color:var(--ink);font-size:1.05rem}
.mark{width:30px;height:30px;border-radius:50%;background:var(--ink);display:inline-flex;align-items:center;justify-content:center}
.mark i{width:11px;height:11px;border-radius:50%;background:var(--acc);display:block}
.top nav{display:flex;gap:18px;font-size:.88rem;font-weight:600}.top nav a{color:var(--muted)}.top nav a.on{color:var(--ink)}
main{max-width:800px;margin:0 auto;padding:56px 24px 80px}
.kicker{font-size:.78rem;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:var(--acc);margin-bottom:12px}
h1{font-size:2.1rem;line-height:1.15;letter-spacing:-1px;margin-bottom:8px}
.date{color:var(--muted);font-size:.9rem;margin-bottom:36px}
h2{font-size:1.25rem;letter-spacing:-.3px;margin:36px 0 10px}
p,li{font-size:1rem;color:#2A2F4A}p{margin:0 0 12px}ul{padding-left:22px;margin:0 0 12px}li{margin-bottom:6px}
.box{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 22px;margin:16px 0 20px}
.box p{margin:0 0 6px}.box p:last-child{margin:0}
table{width:100%;border-collapse:collapse;font-size:.93rem;margin:12px 0 20px;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
th,td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line);vertical-align:top}th{font-weight:700;background:var(--acc-soft)}tr:last-child td{border-bottom:0}
footer{border-top:1px solid var(--line);padding:24px;text-align:center;color:var(--muted);font-size:.85rem}footer a{margin:0 8px}
@media(max-width:600px){.top{flex-direction:column;align-items:flex-start}h1{font-size:1.7rem}main{padding:36px 18px 60px}}
"""


def page(slug, kicker, title, body):
    T = TITULAR
    nav = "".join(
        f'<a href="/{s}"{" class=\"on\"" if s == slug else ""}>{n}</a>'
        for s, n in (("aviso-legal", "Aviso legal"), ("privacidad", "Privacidad"), ("cookies", "Cookies"))
    )
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Cook a Robot</title>
<meta name="description" content="{html.escape(title)} de cookarobot.com. Titular: {T['nombre']}. Contacto: {T['email']}.">
<link rel="canonical" href="{T['web']}/{slug}">
<link rel="stylesheet" href="/fonts/poppins.css">
<style>{CSS}</style>
</head>
<body>
<header class="top"><a class="lockup" href="/"><span class="mark"><i></i></span>Cook a Robot</a><nav>{nav}</nav></header>
<main>
<div class="kicker">{kicker}</div>
<h1>{title}</h1>
<p class="date">Última actualización: {FECHA}</p>
{body}
</main>
<footer>© {T['nombre']} · <a href="/">Inicio</a><a href="/aviso-legal">Aviso legal</a><a href="/privacidad">Privacidad</a><a href="/cookies">Cookies</a><a href="mailto:{T['email']}">{T['email']}</a></footer>
</body>
</html>
"""


def titular_box():
    T = TITULAR
    rows = [("Titular", (T["razon_social"] + f" (titular de la marca {T['nombre']})") if T["razon_social"] else T["nombre"])]
    if T["nif"]:
        rows.append(("NIF", T["nif"]))
    if T["domicilio"]:
        rows.append(("Domicilio", T["domicilio"]))
    if T["registro"]:
        rows.append(("Datos registrales", T["registro"]))
    rows += [("Correo electrónico", f'<a href="mailto:{T["email"]}">{T["email"]}</a>'), ("Sitio web", f'<a href="{T["web"]}">{T["web"].replace("https://", "")}</a>')]
    return '<div class="box">' + "".join(f"<p><b>{k}:</b> {v}</p>" for k, v in rows) + "</div>"


AVISO = f"""
<h2>1. Identificación del titular</h2>
<p>En cumplimiento del artículo 10 de la Ley 34/2002, de 11 de julio, de servicios de la sociedad de la información y de comercio electrónico (LSSI-CE), se informa de que el titular de este sitio web es:</p>
{titular_box()}
<h2>2. Objeto</h2>
<p>Este sitio web tiene por objeto dar a conocer los productos y servicios de {TITULAR['nombre']}: agentes de inteligencia artificial, automatizaciones y servicios de tecnología para operaciones de empresas y organizaciones, y permitir que las personas interesadas soliciten una demostración o se pongan en contacto con nosotros.</p>
<h2>3. Condiciones de uso</h2>
<p>El acceso a este sitio web es libre y gratuito y atribuye la condición de usuario, lo que implica la aceptación de este aviso legal. El usuario se compromete a hacer un uso adecuado y lícito del sitio, a no realizar acciones que puedan dañarlo o sobrecargarlo y a no utilizar sus contenidos con fines contrarios a la ley o a los derechos de terceros.</p>
<p>La información publicada tiene carácter informativo y comercial. Las características, los plazos y las condiciones concretas de cada servicio se fijan en la propuesta o el contrato que se firme con cada cliente.</p>
<h2>4. Propiedad intelectual e industrial</h2>
<p>Los contenidos de este sitio (textos, diseños, ilustraciones, maquetas de producto, código, logotipos y marcas, incluidas «Cook a Robot», «LitigaPro», «DocPro» y «AnalystPro») son titularidad de {TITULAR['nombre']} o de terceros que han autorizado su uso, y están protegidos por la legislación sobre propiedad intelectual e industrial. No se permite su reproducción, distribución, comunicación pública o transformación sin autorización expresa, salvo para uso personal y privado.</p>
<p>Las capturas y maquetas de producto son demostraciones con datos ficticios; cualquier nombre de persona o empresa que aparezca en ellas es inventado.</p>
<h2>5. Exclusión de responsabilidad</h2>
<p>{TITULAR['nombre']} procura que la información del sitio sea exacta y esté actualizada, pero no garantiza la ausencia de errores ni la disponibilidad permanente del sitio. No se responsabiliza de los daños que puedan derivarse del uso del sitio, de interrupciones del servicio o de la presencia de virus u otros elementos dañinos ajenos a su control.</p>
<h2>6. Enlaces</h2>
<p>El sitio puede incluir enlaces a páginas de terceros. {TITULAR['nombre']} no controla esos sitios ni se hace responsable de sus contenidos o de sus políticas de privacidad.</p>
<h2>7. Protección de datos y cookies</h2>
<p>El tratamiento de los datos personales que nos facilites se rige por la <a href="/privacidad">política de privacidad</a>. El uso de cookies se explica en la <a href="/cookies">política de cookies</a>.</p>
<h2>8. Legislación aplicable</h2>
<p>Este aviso legal se rige por la legislación española. Para cualquier controversia, las partes se someten a los juzgados y tribunales que correspondan conforme a la ley, sin perjuicio de los derechos que la normativa de consumidores reconozca al usuario cuando proceda.</p>
<p>Para cualquier consulta sobre este aviso puedes escribirnos a <a href="mailto:{TITULAR['email']}">{TITULAR['email']}</a>.</p>
"""

PRIVACIDAD = f"""
<p>Esta política explica qué datos personales tratamos cuando visitas cookarobot.com o te pones en contacto con nosotros, para qué los usamos y qué derechos tienes, conforme al Reglamento (UE) 2016/679 (RGPD) y a la Ley Orgánica 3/2018, de Protección de Datos Personales y garantía de los derechos digitales (LOPDGDD).</p>
<h2>1. Responsable del tratamiento</h2>
{titular_box()}
<h2>2. Qué datos tratamos y de dónde salen</h2>
<p><b>Solicitudes de demostración y contacto.</b> Cuando rellenas el formulario «Solicitar demo» o nos escribes, tratamos los datos que nos facilitas: nombre, correo electrónico de trabajo, empresa y sector, y la descripción del proceso que quieres automatizar. El formulario de la web no guarda nada en ningún servidor nuestro: al enviarlo se abre tu propio programa de correo con el mensaje preparado, y los datos nos llegan por correo electrónico.</p>
<p><b>Navegación.</b> Este sitio no utiliza cookies, analítica ni herramientas de seguimiento (ver la <a href="/cookies">política de cookies</a>). Las fuentes tipográficas se sirven desde nuestro propio dominio, sin llamadas a terceros. El sitio se aloja en GitHub Pages (GitHub, Inc.), cuyo servidor registra, por motivos técnicos y de seguridad, datos de conexión como la dirección IP, conforme a su <a href="https://docs.github.com/es/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">política de privacidad</a>.</p>
<p>No tratamos categorías especiales de datos ni datos de menores de 14 años; nuestros servicios se dirigen a empresas y profesionales.</p>
<h2>3. Para qué los usamos y con qué base legal</h2>
<table>
<tr><th>Finalidad</th><th>Base jurídica</th></tr>
<tr><td>Atender tu solicitud de demostración o de información y preparar una propuesta.</td><td>Aplicación de medidas precontractuales a petición tuya (art. 6.1.b RGPD).</td></tr>
<tr><td>Gestionar la relación comercial y contractual si contratas nuestros servicios.</td><td>Ejecución del contrato (art. 6.1.b RGPD) y cumplimiento de obligaciones legales, por ejemplo fiscales (art. 6.1.c RGPD).</td></tr>
<tr><td>Enviarte información sobre nuestros productos cuando ya seas cliente o nos lo hayas pedido.</td><td>Interés legítimo (art. 6.1.f RGPD y art. 21.2 LSSI) o tu consentimiento (art. 6.1.a RGPD). Puedes oponerte en cualquier momento.</td></tr>
<tr><td>Mantener la seguridad del sitio web.</td><td>Interés legítimo en proteger nuestros sistemas (art. 6.1.f RGPD).</td></tr>
</table>
<p>No tomamos decisiones automatizadas con efectos jurídicos sobre ti ni elaboramos perfiles a partir de tus datos.</p>
<h2>4. Cuánto tiempo los conservamos</h2>
<ul>
<li>Solicitudes de demostración o información: mientras gestionamos tu petición y, como máximo, un año desde el último contacto si no se formaliza una relación comercial.</li>
<li>Datos de clientes: durante la relación contractual y, después, durante los plazos de prescripción de las obligaciones legales que apliquen (en general, entre cuatro y seis años).</li>
<li>Comunicaciones comerciales: hasta que te opongas o retires tu consentimiento.</li>
</ul>
<h2>5. A quién comunicamos los datos</h2>
<p>No vendemos ni cedemos tus datos a terceros. Solo acceden a ellos, como encargados del tratamiento y con las garantías del artículo 28 del RGPD, los proveedores que necesitamos para operar: el servicio de correo electrónico y el alojamiento web. GitHub, Inc. (alojamiento) está establecido en Estados Unidos; la transferencia se ampara en el Marco de Privacidad de Datos UE-EE. UU. y en las cláusulas contractuales tipo de la Comisión Europea. Comunicaremos datos a autoridades públicas únicamente cuando una obligación legal lo exija.</p>
<h2>6. Tus derechos</h2>
<p>Puedes ejercer en cualquier momento tus derechos de <b>acceso, rectificación, supresión, oposición, limitación del tratamiento y portabilidad</b>, así como retirar el consentimiento que nos hayas dado, escribiendo a <a href="mailto:{TITULAR['email']}">{TITULAR['email']}</a> e indicando qué derecho quieres ejercer. Podemos pedirte que acredites tu identidad. Te responderemos en el plazo máximo de un mes.</p>
<p>Si consideras que no hemos tratado tus datos correctamente, puedes presentar una reclamación ante la Agencia Española de Protección de Datos (<a href="https://www.aepd.es" rel="noopener">www.aepd.es</a>), aunque te agradeceremos que antes nos escribas para intentar resolverlo.</p>
<h2>7. Seguridad</h2>
<p>Aplicamos medidas técnicas y organizativas adecuadas al riesgo para proteger tus datos frente a accesos no autorizados, pérdida o alteración: cifrado de las comunicaciones (HTTPS), control de acceso a los buzones y a los sistemas, y la minimización de los datos que recogemos.</p>
<h2>8. Cambios en esta política</h2>
<p>Si cambiamos esta política publicaremos la versión nueva en esta misma página, con la fecha de actualización. Si el cambio afecta a cómo usamos tus datos, te lo comunicaremos por correo cuando tengamos tu dirección.</p>
"""

COOKIES = f"""
<div class="box"><p><b>En resumen: cookarobot.com no utiliza cookies.</b> Ni propias ni de terceros, ni analítica, ni píxeles de seguimiento, ni almacenamiento local en tu navegador. Por eso no verás un banner de consentimiento: no hay nada que consentir.</p></div>
<h2>1. Qué es una cookie</h2>
<p>Una cookie es un pequeño archivo que un sitio web guarda en tu navegador para recordar información entre visitas o entre páginas: una sesión iniciada, una preferencia de idioma o, en el caso de las cookies de terceros, un identificador para medir audiencias o mostrar publicidad.</p>
<h2>2. Qué hace este sitio</h2>
<ul>
<li><b>Ninguna cookie.</b> Este sitio no crea cookies ni escribe en el almacenamiento local o de sesión de tu navegador.</li>
<li><b>Sin analítica ni seguimiento.</b> No usamos Google Analytics, píxeles de redes sociales, mapas de calor ni herramientas similares.</li>
<li><b>Fuentes propias.</b> La tipografía se sirve desde nuestro dominio; tu navegador no se conecta a Google Fonts ni a otros proveedores externos.</li>
<li><b>Presentaciones.</b> Las presentaciones alojadas en el sitio recuerdan la diapositiva en la que estás únicamente en la dirección de la página (la parte tras «#»), sin guardar nada en tu dispositivo.</li>
<li><b>Alojamiento.</b> El sitio se sirve desde GitHub Pages, que no instala cookies en las páginas publicadas. Los datos técnicos de conexión que registra su servidor se explican en la <a href="/privacidad">política de privacidad</a>.</li>
</ul>
<h2>3. Si esto cambia</h2>
<p>Si en el futuro incorporamos cookies que no sean estrictamente necesarias (por ejemplo, de medición de audiencia), te lo diremos antes de instalarlas mediante un aviso de consentimiento en el que podrás aceptarlas o rechazarlas con la misma facilidad, de acuerdo con el artículo 22.2 de la LSSI y la Guía sobre el uso de las cookies de la Agencia Española de Protección de Datos, y actualizaremos esta página.</p>
<h2>4. Cómo gestionar las cookies en tu navegador</h2>
<p>Aunque este sitio no las use, puedes ver, bloquear o borrar las cookies de cualquier web desde la configuración de tu navegador: <a href="https://support.google.com/chrome/answer/95647?hl=es" rel="noopener">Chrome</a>, <a href="https://support.mozilla.org/es/kb/Borrar%20cookies" rel="noopener">Firefox</a>, <a href="https://support.apple.com/es-es/guide/safari/sfri11471/mac" rel="noopener">Safari</a> y <a href="https://support.microsoft.com/es-es/microsoft-edge/eliminar-las-cookies-en-microsoft-edge-63947406-6e4e-7dd3-a1d9-2d0d3e8e0a1a" rel="noopener">Edge</a>.</p>
<p>Para cualquier duda sobre esta política escríbenos a <a href="mailto:{TITULAR['email']}">{TITULAR['email']}</a>.</p>
"""

PAGES = [
    ("aviso-legal", "Información legal", "Aviso legal", AVISO),
    ("privacidad", "Protección de datos", "Política de privacidad", PRIVACIDAD),
    ("cookies", "Protección de datos", "Política de cookies", COOKIES),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for slug, kicker, title, body in PAGES:
        open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8", newline="\n").write(page(slug, kicker, title, body))
    faltan = [k for k in ("razon_social", "nif", "domicilio", "registro") if not TITULAR[k]]
    print(f"pages/: {', '.join(s for s, *_ in PAGES)}" + (f"  ·  AVISO: faltan en TITULAR: {', '.join(faltan)} (obligatorios por la LSSI)" if faltan else ""))


if __name__ == "__main__":
    main()
