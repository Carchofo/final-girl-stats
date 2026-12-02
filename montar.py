#!/usr/bin/env python3
"""Monta el sitio estatico a partir del cuerpo del artifact.

El artifact de claude.ai mete el contenido en el <body>, asi que ahi las
metas no cuentan. Este script envuelve el mismo cuerpo en un documento
completo con la cabecera que necesita un buscador.

Uso:  python3 montar.py
"""
import re
import json
import pathlib
import paginas
import miniaturas

# Copias pequeñas de las portadas y la cinta VHS en WebP, antes de montar nada:
# las páginas solo apuntan a una miniatura si existe. Sin PIL no hace nada.
miniaturas.generar()

AQUI = pathlib.Path(__file__).parent
DOMINIO = "https://finalgirlstats.com"

# Interruptor de indexacion.
#   False -> la pagina se puede ver y compartir, pero se pide a los buscadores
#            que NO la indexen. Para enseñarla a quien lleva la hoja de datos
#            antes de tener su confirmacion formal.
#   True  -> indexable. Cambiar SOLO cuando haya permiso explicito, y entonces
#            dar de alta el sitemap en Search Console.
INDEXAR = True

FORM = "https://docs.google.com/forms/d/e/1FAIpQLSf8Y8_bLqYdGlhHaf1VIod8FQfCH3r9qch6LXo0oyBeCJENiw/viewform"
HOJA = "https://docs.google.com/spreadsheets/d/1xSl_BhqfVdHnYIYtuiWIIzr1BjD4ToLAYvDCWebNKGY/edit"

# Llamada a registrar partidas. Va en las DOS paginas, arriba del todo: los
# datos salen de esa hoja, asi que cuanta mas gente registre, mejores son
# las cifras que mostramos. Es la parte del trato que nos toca.
CTA = """<aside class="cta-registro">
  <p><strong>Estos datos salen de partidas que registra la gente.</strong>
     Los lleva la comunidad en una hoja abierta, y cada partida que añades
     afina las cifras de esta página.</p>
  <p><a class="cta-btn" href="{form}" target="_blank" rel="noopener">Registrar una partida</a>
     <a class="cta-alt" href="{hoja}" target="_blank" rel="noopener">Ver la hoja original</a></p>
</aside>
<style>
  .cta-registro {{ border:1px solid var(--line-hi); border-left:3px solid var(--blood);
                   background:var(--surface); padding:14px 16px; margin:18px 0 6px;
                   border-radius:3px; }}
  .cta-registro p {{ margin:0 0 10px; font-size:14px; color:var(--muted); line-height:1.55; }}
  .cta-registro p:last-child {{ margin-bottom:0; }}
  .cta-registro strong {{ color:var(--ink); font-weight:600; }}
  .cta-btn {{ display:inline-block; background:var(--blood); color:#fff; text-decoration:none;
              padding:7px 14px; border-radius:3px; font-size:13px; font-weight:600;
              letter-spacing:.03em; }}
  .cta-btn:hover {{ filter:brightness(1.1); }}
  .cta-alt {{ display:inline-block; margin-left:12px; color:var(--muted); font-size:13px; }}
  .cta-alt:hover {{ color:var(--ink); }}
</style>
"""

def cifras():
    """Numeros que se repiten por los textos, sacados de los datos."""
    m = paginas.D["meta"]
    def pc(x):
        return f"{x*100:.1f}".replace(".", ",") + "%"
    c = {"partidas": f'{m["total"]:,}'.replace(",", "."),
         "jugadores": str(m.get("jugadores", "")),
         "media": pc(m["wr"])}
    for clave in ("combis", "combisOk", "top25", "top1", "unicas"):
        if m.get(clave) is not None:
            c[clave] = str(m[clave])
    for clave in ("wrTop10", "wrResto"):
        if m.get(clave) is not None:
            c[clave] = pc(m[clave])
    return c


CIFRAS = cifras()

ENLACES = {
    "https://claude.ai/artifact/9citaKuByjhsDA5S1qit6y": "salidas.html",
    "https://claude.ai/artifact/BEA6n9fvejJWTBwwzn75dp": "index.html",
}

NAV = """<nav class="nav-sitio" aria-label="Secciones">
  <a href="index.html"{act_index}>Estadísticas</a>
  <a href="tops.html#comunidad">Tops</a>
  <a href="tops.html">Tier list</a>
  <a href="salidas.html"{act_salidas}>Salidas</a>
  <a href="fichas.html"{act_fichas}>Fichas</a>
  <button type="button" class="mas" aria-expanded="false" aria-controls="nav-mas"
          aria-label="Más secciones">+</button>
  <div class="nav-mas" id="nav-mas" hidden>
  <a href="where-to-start.html">Juego de mesa: por dónde empezar</a>
  <a href="halloween.html">🎃 Especial Halloween</a>
  <a href="tier-list-maker.html">Crea tu tier list</a>
  <a href="registrar.html">Registrar partida</a>
  <a href="index.html#tops">Extremos</a>
  <a href="index.html#cajas">Películas</a>
  <a href="index.html#temporadas">Temporadas</a>
  <a href="index.html#killers">Killers</a>
  <a href="index.html#mapas">Mapas</a>
  <a href="index.html#girls">Final Girls</a>
  <a href="index.html#jug">Jugadores</a>
  </div>
</nav>
<style>
  .nav-sitio {{ display:flex; gap:18px; padding:14px 0 2px; font-size:13px;
                letter-spacing:.06em; text-transform:uppercase; align-items:center;
                position:relative; }}
  /* En la home la barra va suelta en el body, no dentro de .wrap: en pantallas
     anchas se pegaba al borde izquierdo en vez de alinearse con el contenido. */
  body > .nav-sitio {{ max-width:1040px; margin-inline:auto; padding-inline:20px; }}
  .nav-sitio a {{ color:var(--muted); text-decoration:none; padding-bottom:4px;
                  border-bottom:2px solid transparent; }}
  .nav-sitio a:hover {{ color:var(--ink); }}
  .nav-sitio a[aria-current] {{ color:var(--blood); border-color:var(--blood); }}
  /* El "+" abre las secciones de dentro de Estadisticas. En el movil la
     tira de pestanas se parte en dos lineas y cuesta encontrarlas; aqui
     estan todas juntas y a un toque. */
  .nav-sitio .mas {{ border:1px solid var(--line); background:none; color:var(--muted);
                     font:inherit; line-height:1; cursor:pointer; border-radius:3px;
                     padding:3px 8px 5px; margin-left:auto; }}
  .nav-sitio .mas:hover {{ color:var(--ink); border-color:var(--muted); }}
  .nav-sitio .mas[aria-expanded="true"] {{ color:var(--blood); border-color:var(--blood); }}
  /* Flotante, no en el flujo: desplegandose en linea empujaba la portada
     y el resto de la pagina media pantalla hacia abajo. */
  .nav-mas {{ position:absolute; top:100%; right:0; z-index:40; min-width:230px;
              display:grid; grid-template-columns:1fr 1fr; gap:0 10px;
              padding:8px 14px 10px; font-size:13px;
              letter-spacing:.06em; text-transform:uppercase;
              background:var(--surface); border:1px solid var(--line);
              border-top:2px solid var(--blood); border-radius:0 0 3px 3px;
              box-shadow:0 14px 34px rgba(0,0,0,.6); }}
  /* display:grid pisa al atributo hidden, que solo vale display:none por
     defecto del navegador. Sin esto el menu nace abierto. */
  .nav-mas[hidden] {{ display:none; }}
  .nav-mas a {{ color:var(--muted); text-decoration:none; padding:7px 0; }}
  .nav-mas a:hover {{ color:var(--blood); }}
  @media (max-width:560px) {{
    /* Más prieta para que quepa en una línea en un móvil de 390 px: con 14 px
       de hueco, el "+" bajaba solo a una segunda fila (también en salidas,
       donde la barra va dentro de .wrap y tiene 350 px). */
    .nav-sitio {{ justify-content:center; gap:6px 8px; flex-wrap:wrap; font-size:12px; letter-spacing:.02em; }}
    body > .nav-sitio {{ padding-inline:12px; }}
    /* Con el menu centrado, margin-left:auto mandaria el "+" al borde y
       descuadraria el centro. */
    .nav-sitio .mas {{ margin-left:0; }}
    .nav-mas {{ left:0; right:0; min-width:0; text-align:center; }}
  }}
</style>
<script>
(function () {{
  var b = document.querySelector('.nav-sitio .mas');
  var m = document.getElementById('nav-mas');
  if (!b || !m) return;
  function pon(abierto) {{
    b.setAttribute('aria-expanded', String(abierto));
    m.hidden = !abierto;
    b.textContent = abierto ? '\u2715' : '+';
  }}
  b.addEventListener('click', function (e) {{
    e.stopPropagation();
    pon(b.getAttribute('aria-expanded') !== 'true');
  }});
  document.addEventListener('click', function (e) {{
    if (!m.hidden && !m.contains(e.target)) pon(false);
  }});
  document.addEventListener('keydown', function (e) {{
    if (e.key === 'Escape' && !m.hidden) {{ pon(false); b.focus(); }}
  }});
  /* Si el enlace apunta a esta misma pagina y la URL ya acaba en ese #hash
     (pasa al cambiar de pestana por dentro), el navegador no hace nada y el
     menu parece roto. Aqui se fuerza el cambio y se cierra el menu. */
  m.addEventListener('click', function (e) {{
    var a = e.target.closest('a');
    if (!a) return;
    var u = new URL(a.href, location.href);
    var aqui = function (p) {{ return p.replace(/\\/$/, '/index.html'); }};
    if (aqui(u.pathname) !== aqui(location.pathname)) return;
    e.preventDefault();
    pon(false);
    if (location.hash === u.hash) {{
      window.dispatchEvent(new HashChangeEvent('hashchange'));
    }} else {{
      location.hash = u.hash;
    }}
  }});
}})();
</script>
"""
import idiomas as _idiomas
NAV = _idiomas.ocultar_pestanas(NAV)  # pestañas apagadas: ver idiomas.PESTANAS_OCULTAS

# --- panel desplegable de "Fichas" ------------------------------------------
# Al pasar por "Fichas" (o tabular hasta ella) se abre debajo un panel con
# todo lo que hay: killers y películas con su ficha, temporadas y mapas. Son
# enlaces normales en el HTML: también le sirven a Google para llegar a todo.
# En el móvil no hay hover: "Fichas" lleva a su página, que tiene la lista.
def _mega():
    D = paginas.D
    ks = sorted(n for n, k in paginas.KILLERS.items() if k.get("g", 0) >= 60)
    cs = sorted(f["film"] for f in D["films"])
    ts = [t["nombre"] for t in D["temporadas"] if re.fullmatch(r"S\d+", t["id"])]
    ls = sorted({f["loc"] for f in D["films"]})
    def col(tit, items):
        return (f'<div><p class="mega-t">{tit}</p>' +
                "".join(f'<a href="{u}">{n}</a>' for n, u in items) + "</div>")
    return ('<div class="mega" role="menu">' +
            col("Killers", [(n, paginas.slug(n) + ".html") for n in ks]) +
            col("Películas", [(n, paginas.slug(n) + ".html") for n in cs]) +
            col("Temporadas", [(n, "index.html#temporadas") for n in ts]) +
            col("Mapas", [(n, "index.html#mapas") for n in ls]) + "</div>")

_MEGA_CSS = """<style>
  .nav-drop {{ position:static; display:flex; align-items:center; }}
  .nav-drop .mega {{ display:none; position:absolute; left:0; right:0; top:100%; z-index:60; padding:18px 20px;
                     grid-template-columns:2fr 2.6fr .7fr 2fr; gap:6px 24px; background:var(--surface,#151012);
                     border:1px solid var(--line); border-top:2px solid var(--blood); border-radius:0 0 4px 4px;
                     box-shadow:0 16px 40px rgba(0,0,0,.6); text-transform:none; letter-spacing:0; }}
  .nav-drop:hover .mega, .nav-drop:focus-within .mega {{ display:grid; }}
  .mega div {{ display:flex; flex-direction:column; }}
  .mega div:not(:nth-child(3)) {{ display:block; column-count:2; column-gap:18px; }}
  .mega div:not(:nth-child(3)) a {{ display:block; break-inside:avoid; }}
  .mega div:not(:nth-child(3)) .mega-t {{ column-span:all; }}
  .mega .mega-t {{ margin:0 0 8px; font-family:var(--f-mono); font-size:11px; letter-spacing:.1em; text-transform:uppercase; color:var(--blood); }}
  .nav-sitio .mega a {{ padding:3px 0; border:0; font-size:13.5px; color:var(--ink); }}
  .nav-sitio .mega a:hover {{ color:var(--blood); }}
  @media (max-width:760px), (hover:none) {{ .nav-drop .mega {{ display:none !important; }} }}
</style>"""
_a = '<a href="fichas.html"{act_fichas}>Fichas</a>'
assert _a in NAV
NAV = NAV.replace(_a, '<span class="nav-drop">' + _a + _mega() + '</span>', 1).replace("</nav>", "</nav>" + _MEGA_CSS, 1)


# La estrategias de salida viene del artifact anterior al rediseño: tema claro,
# Big Shoulders y Newsreader. La de estadisticas es oscura con Jost. Dos
# paginas del mismo sitio no pueden verse de dos sitios distintos.
#
# Se arregla al montar, no editando el cuerpo, para que siga siendo un
# export limpio del artifact y se pueda volver a exportar sin perder esto.
#
# El selector repite las tres formas que usa el cuerpo original porque
# ":root:not([data-theme=light])" pesa mas que ":root" a secas: con un
# ":root" normal, las reglas del modo oscuro de abajo seguirian ganando.
UNIFICAR_ESTILO = """
<style>
  /* Identidad unica del sitio, aplicada sobre el tema antiguo. */
  :root,
  :root:not([data-theme="light"]),
  :root[data-theme="dark"] {
    color-scheme: dark;
    --paper:#0b0a0b; --surface:#151315; --sunk:#1d1a1d; --ink:#f2ecec;
    --muted:#9c8f93; --line:#262227; --line-hi:#3a333a;
    --blood:#e0454f; --blood-s:#2a1216; --mid:#3a3438;
    --verde:#4caf7d; --ambar:#d7a43a; --rojo:#e0454f;
    --glow:rgba(224,69,79,.30);
    --shadow:0 1px 2px rgba(0,0,0,.6), 0 10px 34px rgba(0,0,0,.45);
    --f-disp:"Jost","Futura","Century Gothic",sans-serif;
    --f-body:"Jost","Futura","Century Gothic",Helvetica,sans-serif;
    --f-mono:"IBM Plex Mono",ui-monospace,Menlo,monospace;
  }
  body { background:var(--paper); color:var(--ink); font-family:var(--f-body); }
  /* El cuerpo viejo da por hecho fondo claro en algunos sitios. */
  table, th, td { border-color:var(--line); }
  th { background:var(--sunk); color:var(--ink); }
</style>
"""

PAGINAS = [
    {
        "fuente": "src/cuerpo.html",
        "salida": "index.html",
        "title": f'Estadísticas de Final Girl, el juego de mesa: {CIFRAS["partidas"]} partidas reales',
        # Google corta la descripcion sobre los 155 caracteres: lo que
        # importa va delante.
        "desc": (
            f'Victorias de cada killer en cada mapa de Final Girl, sobre {CIFRAS["partidas"]} '
            "partidas de la comunidad. Qué caja es más dura y dónde pierde cada asesino."
        ),
        "img": "img/vhs-final-girl.jpg",
        "ogtitle": "La página que todo fan de Final Girl necesitaba",
        "ogdesc": f'{CIFRAS["partidas"]} partidas reales de la comunidad: qué killer castiga en qué mapa, qué caja es más dura y cómo salir en el turno 1.',
        "prioridad": "1.0",
        "act_index": ' aria-current="page"',
        "act_salidas": "", "act_fichas": "",
        "reemplazos": {
            "<h1>Laboratorio<span class=\"roja\">Final Girl</span></h1>":
                "<h1>Estadísticas<span class=\"roja\">Final Girl</span></h1>",
        },
    },
    {
        "fuente": "src/salidas-cuerpo.html",
        "salida": "salidas.html",
        "title": "Salidas de Final Girl: las 4 aperturas y cuándo usar cada una",
        "desc": (
            "Las 4 aperturas de Final Girl turno a turno: cuál usar según tengas "
            "armas a la vista o víctimas cerca, dados y errores de reglas comunes."
        ),
        "img": "img/the-happy-trails-horror.jpg",
        "prioridad": "0.8",
        "act_index": "",
        "act_salidas": ' aria-current="page"', "act_fichas": "",
        "unificar_estilo": True,
    },
]

CABECERA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0b0a0b">
<meta name="robots" content="{robots}">

<!-- Open Graph: lo que se ve al pegar el enlace en Reddit, Discord o BGG.
     Es de donde va a venir casi todo el trafico al principio, mucho antes
     que de Google. -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="La página que todo fan de Final Girl necesitaba">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="{ogtitle}">
<meta property="og:description" content="{ogdesc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{imgurl}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{ogtitle}">
<meta name="twitter:description" content="{ogdesc}">
<meta name="twitter:image" content="{imgurl}">

<script type="application/ld+json">{jsonld}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Nosifer&family=Jost:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,300;1,500&family=IBM+Plex+Mono:wght@400;500;600;700&display=swap">
<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
</head>
<body>
"""

# Contador de visitas sin cuenta ni cookies (hits.sh). Ver el total:
# https://hits.sh/finalgirlstats.com.svg?view=today-total (cada vista suma 1).
CONTADOR = '<img src="https://hits.sh/finalgirlstats.com.svg" alt="" width="1" height="1" style="position:absolute;opacity:0" loading="lazy">'
# "Mis cajas": la página grande guarda en el navegador las cajas que tiene
# cada uno (fg-mis-cajas). Aquí se leen para resaltarlas también en las
# fichas sueltas: todo en el navegador, no se envía nada.
MIS_CAJAS_JS = """<style>.fg-tuya{font-family:var(--f-mono);font-size:10px;letter-spacing:.08em;text-transform:uppercase;
background:var(--blood);color:#fff;padding:2px 6px;border-radius:2px;margin-left:8px;vertical-align:3px;white-space:nowrap}
h1 .fg-tuya{font-size:12px;vertical-align:middle}a.fg-mia{color:var(--blood)}</style>
<script>(function(){var m=[];try{m=JSON.parse(localStorage.getItem('fg-mis-cajas'))||[]}catch(e){}
if(!m.length)return;var L={es:'Tuya',en:'Yours',fr:'À vous',de:'Deine',it:'Tua'};
var t=L[document.documentElement.lang]||L.en;
document.querySelectorAll('[data-caja]').forEach(function(e){var c=e.getAttribute('data-caja');
if(!c||m.indexOf(c)<0)return;var b=document.createElement('span');b.className='fg-tuya';b.textContent=t;
if(e.tagName==='A'){e.classList.add('fg-mia');e.after(b)}else{var r=e.querySelector('.roja');e.insertBefore(b,r)}})})();</script>"""
# Aviso de idioma: si el navegador pide otro idioma que la página tiene
# traducido, se ofrece arriba (sin redirigir: Google entra como EE. UU. y
# dejaría de ver el español). Cerrarlo o elegir se recuerda.
AVISO_IDIOMA_JS = """<script>(function(){try{
var ok={es:1,en:1,fr:1,de:1,it:1},cur=document.documentElement.lang;document.addEventListener('click',function(e){var x=e.target.closest('.idiomas a[hreflang]');if(x)try{localStorage.setItem('fg-idioma',x.getAttribute('hreflang'))}catch(e){}});

var pref=(localStorage.getItem('fg-idioma')||'');if(pref==='no'||pref===cur)return;
var want=pref||(navigator.languages||[navigator.language]).map(function(l){return(l||'').slice(0,2).toLowerCase()}).filter(function(l){return ok[l]})[0];
if(!want&&!pref)want='en';
if(!want||want===cur)return;
var l=document.querySelector('link[rel=alternate][hreflang="'+want+'"]');if(!l)return;
// Primera visita sin preferencia a una página en español con navegador en
// otro idioma: se lleva a la traducción. Los robots se quedan (indexan el ES).
if(!pref&&cur==='es'&&!/bot|crawl|spider|slurp|lighthouse|headless/i.test(navigator.userAgent)){
try{localStorage.setItem('fg-idioma',want)}catch(e){}location.replace(l.href+location.hash);return}
var F={es:'🇪🇸',en:'🇬🇧',fr:'🇫🇷',de:'🇩🇪',it:'🇮🇹'};var T={es:'Esta página también está en español',en:'This page is also available in English',fr:'Cette page existe aussi en français',de:'Diese Seite gibt es auch auf Deutsch',it:'Questa pagina è disponibile anche in italiano'};
var d=document.createElement('div');d.className='fg-lang';
d.innerHTML='<a href="'+l.href+'">'+F[want]+' '+T[want]+' →</a><button type="button" aria-label="×">×</button>';
d.querySelector('a').onclick=function(){try{localStorage.setItem('fg-idioma',want)}catch(e){}};
d.querySelector('button').onclick=function(){try{localStorage.setItem('fg-idioma','no')}catch(e){}d.remove()};
document.body.insertBefore(d,document.body.firstChild);
}catch(e){}})();</script>
<style>.fg-lang{display:flex;justify-content:center;align-items:center;gap:14px;padding:8px 16px;background:var(--blood);font-size:14px;font-weight:600}
.fg-lang a{color:#fff;text-decoration:none}.fg-lang button{background:none;border:0;color:#fff;font-size:18px;cursor:pointer;line-height:1}</style>"""

# Invitación a votar: un aviso pequeño abajo, una sola vez por visitante,
# a los pocos segundos. No a quien ya votó ni en la propia página de tops.
AVISO_VOTAR_JS = """<script>(function(){try{
if(localStorage.getItem('fg-pop-votar'))return;
for(var i=0;i<localStorage.length;i++){if((localStorage.key(i)||'').indexOf('fg-top-')===0)return}
if(/tops\\.html$/.test(location.pathname))return;
var L=document.documentElement.lang||'es';
var T={es:['🗳️ Vota tus tops de Final Girl','son 10 segundos →'],en:['🗳️ Vote your Final Girl tops','takes 10 seconds →'],fr:['🗳️ Votez vos tops Final Girl','10 secondes →'],de:['🗳️ Stimm für deine Final-Girl-Tops ab','dauert 10 Sekunden →'],it:['🗳️ Vota i tuoi top di Final Girl','bastano 10 secondi →']}[L]||0;if(!T)return;
var href=(L==='es'?'/':'/'+L+'/')+'tops.html#comunidad';
setTimeout(function(){
if(location.hash==='#tops')return;
var d=document.createElement('div');d.className='fg-pop';
d.innerHTML='<a href="'+href+'"><b>'+T[0]+'</b> '+T[1]+'</a><button type="button" aria-label="×">×</button>';
function fin(){try{localStorage.setItem('fg-pop-votar','1')}catch(e){}}
d.querySelector('a').onclick=fin;d.querySelector('button').onclick=function(){fin();d.remove()};
document.body.appendChild(d);fin();
},7000);
}catch(e){}})();</script>
<style>.fg-pop{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:50;display:flex;align-items:center;gap:12px;
max-width:calc(100% - 32px);padding:12px 16px;background:var(--surface,#151012);border:1px solid var(--blood,#e03b48);border-radius:4px;
box-shadow:0 8px 30px rgba(0,0,0,.6);font-size:14px;animation:fgpop .4s ease-out}
.fg-pop a{color:var(--ink,#eee);text-decoration:none}.fg-pop b{color:var(--blood,#e03b48)}
.fg-pop button{background:none;border:0;color:var(--muted,#999);font-size:20px;cursor:pointer;line-height:1}
@keyframes fgpop{from{opacity:0;transform:translate(-50%,12px)}to{opacity:1;transform:translate(-50%,0)}}</style>"""

PIE = "\n" + MIS_CAJAS_JS + "\n" + AVISO_IDIOMA_JS + "\n" + AVISO_VOTAR_JS + "\n" + CONTADOR + "\n</body>\n</html>\n"


def estilos():
    """El CSS vive dentro de cuerpo.html. Las páginas generadas lo reutilizan
    tal cual: duplicarlo a mano sería otra copia que mantener sincronizada,
    que es la enfermedad que este proyecto ya ha tenido una vez."""
    s = (AQUI / "src" / "cuerpo.html").read_text(encoding="utf-8")
    bloques = re.findall(r"<style>.*?</style>", s, re.S)
    return "\n".join(bloques)


def datos():
    s = (AQUI / "src" / "cuerpo.html").read_text(encoding="utf-8")
    m = re.search(r"var D = (\{.*?\});\n", s, re.S)
    return json.loads(m.group(1))


D = datos()
META = D["meta"]


def jsonld_de(pagina, url):
    """Datos estructurados: tipo (datos, artículo, herramienta), fecha ISO y
    la entidad del juego. Lo comparte con idiomas.py (paginas.ld)."""
    salida = url[len(DOMINIO) + 1:] or "index.html"
    return paginas.ld(pagina["title"], pagina["desc"], url, "es", salida, DOMINIO)


for p in PAGINAS:
    url = f"{DOMINIO}/{p['salida']}" if p["salida"] != "index.html" else f"{DOMINIO}/"
    cuerpo = (AQUI / p["fuente"]).read_text(encoding="utf-8")
    # El cuerpo viene del artifact, que lleva su propio <title> porque alli
    # va dentro del <body>. Aqui ya hay uno en el <head>: dejar los dos
    # confunde al buscador sobre cual es el bueno.
    cuerpo = re.sub(r"^\s*<title>.*?</title>\s*", "", cuerpo, count=1, flags=re.S)
    if p["salida"] == "index.html":
        import idiomas
        cuerpo = idiomas.separar_jugadores(idiomas.filtrar_jugadores(cuerpo, "es"))

    # Las cifras que van en el HTML servido (y no pintadas por JavaScript,
    # que el buscador no las veria) se rellenan aqui desde los datos. Antes
    # estaban escritas a mano en cinco sitios y se quedaban viejas.
    for clave, valor in CIFRAS.items():
        cuerpo = re.sub(r'(<span data-dato="%s">)[^<]*(</span>)' % clave,
                        r'\g<1>' + valor + r'\g<2>', cuerpo)

    # Las descripciones de los killers viven en killers_desc.json para que
    # paginas.py y la pagina grande usen exactamente el mismo texto.
    desc = AQUI / "killers_desc.json"
    if desc.exists() and "var DESC = {};" in cuerpo:
        cuerpo = cuerpo.replace("var DESC = {};",
                                "var DESC = " + desc.read_text(encoding="utf-8").strip() + ";", 1)

    # Los enlaces entre las dos paginas apuntaban al artifact de claude.ai:
    # en el sitio tienen que quedarse dentro. Ademas de ser lo correcto para
    # el visitante, los enlaces internos son como el buscador entiende que
    # las dos paginas son del mismo sitio y se refuerzan.
    for viejo, nuevo in ENLACES.items():
        cuerpo = cuerpo.replace(viejo, nuevo)

    # El pie citaba la fuente sin enlazarla. Si usas los datos de alguien,
    # el enlace es lo minimo, y ademas invita a registrar partidas desde
    # el unico sitio donde todo el mundo llega al final: abajo del todo.
    cuerpo = cuerpo.replace(
        "<p>Fuente: hoja pública de seguimiento de la comunidad de Final Girl,",
        f'<p>Fuente: <a href="{HOJA}" target="_blank" rel="noopener">hoja pública de '
        f'seguimiento</a> de la comunidad de Final Girl, mantenida por sus jugadores '
        f'(<a href="{FORM}" target="_blank" rel="noopener">registra las tuyas</a>),',
        1,
    )

    # El <h1> manda mas que el <title> para entender de que va la pagina.
    # "Laboratorio Final Girl" no lo busca nadie.
    for viejo, nuevo in p.get("reemplazos", {}).items():
        cuerpo = cuerpo.replace(viejo, nuevo)

    # Barra de navegacion: dos paginas sueltas sin enlaces entre si valen
    # menos que dos enlazadas, y al visitante le hace falta igual.
    # El cuerpo de salidas ya trae su propia barra (se añadió al artifact,
    # que no pasa por aquí). Meter otra dejaba dos seguidas.
    if "nav-sitio" not in cuerpo:
        for ancla in ('<header class="hero">', '<header class="top">'):
            if ancla in cuerpo:
                cuerpo = cuerpo.replace(ancla, NAV.format(**p) + ancla, 1)
                break
    # El aviso de registro ya NO va arriba de cada página: quien llega
    # buscando consejos se comía una petición antes de leer nada, y repetida
    # en 50 páginas se lee como insistencia. Queda solo en el pie, donde se
    # ha ganado el derecho a pedir.

    import idiomas
    cuerpo = idiomas.poner_aviso_movil(cuerpo, "es")
    if p["salida"] == "index.html":
        import tops
        cuerpo = tops.poner(cuerpo, "es")
        import reto
        cuerpo = reto.poner(cuerpo, "es")
        cuerpo = idiomas.sin_snippet(idiomas.ocultar_pestanas(cuerpo))
    if p.get("unificar_estilo"):
        # DESPUES del cuerpo: a igual especificidad gana la ultima regla, y
        # el cuerpo trae las suyas.
        cuerpo = cuerpo + UNIFICAR_ESTILO
    html = CABECERA.format(
        title=p["title"],
        desc=p["desc"],
        url=url,
        imgurl=f"{DOMINIO}/{p['img']}",
        ogtitle=p.get("ogtitle", p["title"]),
        ogdesc=p.get("ogdesc", p["desc"]),
        jsonld=jsonld_de(p, url),
        robots="index,follow,max-image-preview:large" if INDEXAR
               else "noindex,nofollow",
    ) + cuerpo + PIE
    (AQUI / p["salida"]).write_text(html, encoding="utf-8")
    print(f"{p['salida']}  {len(html)//1024} KB")

# --- páginas por killer y por caja -----------------------------------------
# Una URL solo posiciona para una cosa. Las búsquedas son concretas
# ("consejos Hans Final Girl"), así que cada killer y cada caja necesita su
# propia página, con el texto en el HTML y no pintado por JavaScript.
# El CSS a un fichero aparte: repetido en 47 páginas son 1,6 MB y el
# navegador lo baja una vez por página. En un .css lo baja una sola vez y
# lo cachea para todas.
CSS = estilos()
# Tablas de las fichas (paginas.tabla): con el mismo aire que table.mini de la portada.
CSS += """<style>
  .tabla-wrap { overflow-x:auto; }
  .tabla-wrap table { width:100%; max-width:640px; border-collapse:collapse; font-size:14.5px; }
  .tabla-wrap th { font-family:var(--f-mono); font-size:10px; letter-spacing:.09em; text-transform:uppercase;
                   color:var(--muted); text-align:left; padding:5px 0; border-bottom:2px solid var(--line-hi); }
  .tabla-wrap td { padding:6px 0; border-bottom:1px solid var(--line); }
  .tabla-wrap td.n, .tabla-wrap th.n { text-align:right; font-family:var(--f-mono);
                   font-variant-numeric:tabular-nums; white-space:nowrap; padding-left:12px; }
  .tabla-wrap th.n { font-size:10px; }
  .tabla-wrap tr:last-child td { border-bottom:0; }
  .tabla-wrap td a { color:var(--ink); text-decoration-color:var(--line-hi); text-underline-offset:3px; }
  .tabla-wrap td a:hover { color:var(--blood); }
</style>"""
(AQUI / "estilos.css").write_text(
    re.sub(r"</?style>", "", CSS), encoding="utf-8")
# Version en el enlace: GitHub Pages cachea el CSS 10 min y sin ella
# las paginas nuevas se ven con el estilo viejo.
import hashlib
CSS_V = hashlib.md5(CSS.encode()).hexdigest()[:8]
print("estilos.css")

generadas = paginas.generar()
for g in generadas:
    url = f"{DOMINIO}/{g['salida']}"
    cuerpo = (
        NAV.format(act_index="", act_salidas="", act_fichas="")
        + '<div class="wrap"><header class="top">'
        + g["cuerpo"].split("</h1>", 1)[0] + "</h1>"
        + (g["cuerpo"].split("</h1>", 1)[1] if "</h1>" in g["cuerpo"] else "")
        + '<footer><p>Datos de la <a href="' + HOJA + '" target="_blank" rel="noopener">hoja '
          'pública de seguimiento</a> de la comunidad de Final Girl '
          '(<a href="' + FORM + '" target="_blank" rel="noopener">registra tus partidas</a>). '
          'Vuelve a <a href="index.html">todas las estadísticas</a>.</p></footer>'
        + "</div>"
    )
    html = CABECERA.format(
        title=g["title"], desc=g["desc"], url=url,
        imgurl=f"{DOMINIO}/{g.get('img') or 'img/vhs-final-girl.jpg'}",
        ogtitle=g["title"],
        ogdesc=g["desc"],
        jsonld=jsonld_de(g, url),
        robots="index,follow,max-image-preview:large" if INDEXAR else "noindex,nofollow",
    ).replace("</head>", '<link rel="stylesheet" href="estilos.css?v=' + CSS_V + '"></head>') + cuerpo + PIE
    (AQUI / g["salida"]).write_text(html, encoding="utf-8")
print(f"{len(generadas)} páginas de killer y caja")

# --- índice de fichas ------------------------------------------------------
# Sin esto las 47 páginas quedan huérfanas: nadie llega a ellas y un
# buscador tampoco, porque no hay ningún enlace que seguir. El sitemap las
# declara, pero los enlaces internos son lo que de verdad las sostiene.
def enlaces(tipo, titulo, nota):
    items = [g for g in generadas if g["tipo"] == tipo]
    items.sort(key=lambda g: g["title"])
    li = "".join(
        f'<li><a href="{g["salida"]}" data-caja="{g.get("caja", "")}">{g["title"].split(":")[0].split(" en Final Girl")[0]}</a></li>'
        for g in items)
    return f'<h2>{titulo}</h2><p class="sub">{nota}</p><ul class="indice">{li}</ul>'
# Las versiones traducidas ya traían estas tablas; la española solo tenía
# listas de enlaces, sin un solo porcentaje que un buscador pudiera citar.
def _tablas_es():
    ks = sorted(((nm, k) for nm, k in paginas.KILLERS.items() if k.get("g", 0) >= 60), key=lambda x: x[1]["wr"])
    cs = sorted(paginas.D["films"], key=lambda f: f["wr"])
    fmt = lambda n: f"{n:,}".replace(",", ".")
    return ('<p>Media de victorias: <b>' + paginas.pc(META["wr"]) + '</b> sobre ' + fmt(META["total"]) + ' partidas.</p>'
            + '<h2>Killers, del más duro al más fácil</h2>'
            + paginas.tabla(["Killer", "Victorias", "Partidas"],
                            [[f'<a href="{paginas.slug(nm)}.html">{nm}</a>', paginas.pc(k["wr"]), fmt(k["g"])] for nm, k in ks])
            + '<h2>Cajas, de la más dura a la más fácil</h2>'
            + paginas.tabla(["Caja", "Victorias", "Partidas"],
                            [[f'<a href="{paginas.slug(f["film"])}.html">{f["film"]}</a>', paginas.pc(f["wr"]), fmt(f["plays"])] for f in cs]))

TABLAS_ES = _tablas_es()

fichas = (
    NAV.format(act_index="", act_salidas="", act_fichas="")
    + '<div class="wrap"><header class="top">'
      '<p class="eyebrow">Índice · ' + str(len(generadas)) + ' fichas</p>'
      '<h1>Todas las<span class="roja">fichas</span></h1>'
      '<p class="dek">Una página por killer y por caja, con sus porcentajes de victoria, '
      'sus cartas más duras y los consejos de quien las ha jugado.</p></header>'
    + TABLAS_ES
    + '<nav class="chips" aria-label="Tipos de ficha">'
      '<a href="#killers">Killers</a><a href="#peliculas">Películas</a>'
      '<a href="#temporadas">Temporadas</a><a href="#localizaciones">Localizaciones</a></nav>'
    + enlaces("killer", "Killers", "Dónde gana y dónde pierde cada uno, y qué Dark Powers y Finales castigan más.").replace("<h2>", '<h2 id="killers">', 1)
    + enlaces("caja", "Películas", "Cada película (caja) con su killer y su mapa, hojas de preparación y qué tiene de particular.").replace("<h2>", '<h2 id="peliculas">', 1)
    + '<h2 id="temporadas">Temporadas</h2><p class="sub">Aún sin ficha propia. Mira sus cifras en <a href="index.html#temporadas">estadísticas de temporadas</a>.</p>'
    + '<h2 id="localizaciones">Localizaciones</h2><p class="sub">Aún sin ficha propia. Mira sus cifras en <a href="index.html#mapas">estadísticas de mapas</a>.</p>'
    + '<footer><p>Vuelve a <a href="index.html">todas las estadísticas</a> '
      'o a la <a href="salidas.html">estrategias de salida</a>.</p></footer></div>'
    + '''<style>
  .indice { list-style:none; margin:0 0 26px; padding:0;
            display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:1px;
            background:var(--line); border:1px solid var(--line); border-radius:3px; overflow:hidden; }
  .indice li { background:var(--surface); }
  .indice a { display:block; padding:11px 14px; color:var(--ink); text-decoration:none; font-size:14.5px; }
  .indice a:hover { background:var(--blood-s); color:var(--blood); }
  .chips { display:flex; gap:8px; overflow-x:auto; padding:4px 0 18px; -webkit-overflow-scrolling:touch; }
  .chips a { flex:none; border:1px solid var(--line); border-radius:999px; padding:7px 14px; font-size:13px;
             letter-spacing:.04em; text-transform:uppercase; color:var(--muted); text-decoration:none; }
  .chips a:hover { color:var(--blood); border-color:var(--blood); }
  h2[id] { scroll-margin-top:12px; }
</style>'''
)
url_fichas = f"{DOMINIO}/fichas.html"
(AQUI / "fichas.html").write_text(
    CABECERA.format(
        title="Fichas de Final Girl: todos los killers y todas las cajas",
        desc="Una página por cada killer y cada caja de Final Girl, con victorias por mapa, cartas más duras y consejos.",
        url=url_fichas, imgurl=f"{DOMINIO}/img/vhs-final-girl.jpg",
        ogtitle="Fichas de Final Girl: todos los killers y todas las cajas",
        ogdesc="Una página por cada killer y cada caja, con victorias por mapa y consejos.",
        jsonld=jsonld_de({"title": "Fichas de Final Girl", "desc": "Índice de killers y cajas."}, url_fichas),
        robots="index,follow,max-image-preview:large" if INDEXAR else "noindex,nofollow",
    ).replace("</head>", '<link rel="stylesheet" href="estilos.css?v=' + CSS_V + '"></head>') + fichas + PIE, encoding="utf-8")
print("fichas.html (índice de las", len(generadas), "páginas)")

# --- tier list ---------------------------------------------------------------
# Para quien busca "tier list", "ranking" o "tops": la tier list por datos va
# escrita en el HTML (el ranking de la pestaña Tops se carga con JS y un
# buscador apenas lo ve), y debajo los tops que vota la comunidad.
import tierlist
tl_title, tl_desc, tl_cuerpo = tierlist.pagina("es")
url_tl = f"{DOMINIO}/tops.html"
(AQUI / "tops.html").write_text(
    CABECERA.format(
        title=tl_title, desc=tl_desc, url=url_tl, imgurl=f"{DOMINIO}/img/vhs-final-girl.jpg",
        ogtitle=tl_title, ogdesc=tl_desc,
        jsonld=jsonld_de({"title": tl_title, "desc": tl_desc}, url_tl),
        robots="index,follow,max-image-preview:large" if INDEXAR else "noindex,nofollow",
    ).replace("</head>", '<link rel="stylesheet" href="estilos.css?v=' + CSS_V + '"></head>')
    + NAV.format(act_index="", act_salidas="", act_fichas="").replace('href="tops.html">', 'href="tops.html" aria-current="page">', 1)
    + '<div class="wrap"><header class="top">' + tl_cuerpo
    + '<footer><p>Datos de la <a href="' + HOJA + '" target="_blank" rel="noopener">hoja pública</a> de la comunidad. '
      'Vuelve a <a href="index.html">todas las estadísticas</a> o a las <a href="fichas.html">fichas</a>.</p></footer></div>'
    + PIE, encoding="utf-8")
print("tops.html (tier list)")

PAGINAS += [{"salida": "fichas.html", "prioridad": "0.9"}]
PAGINAS += [{"salida": "tops.html", "prioridad": "0.9"}]

# --- por dónde empezar (juego de mesa) ---------------------------------------
import empezar
em_title, em_desc, em_cuerpo = empezar.pagina("es")
url_em = f"{DOMINIO}/{empezar.SALIDA}"
(AQUI / empezar.SALIDA).write_text(
    CABECERA.format(
        title=em_title, desc=em_desc, url=url_em, imgurl=f"{DOMINIO}/img/vhs-final-girl.jpg",
        ogtitle=em_title, ogdesc=em_desc,
        jsonld=jsonld_de({"title": em_title, "desc": em_desc}, url_em),
        robots="index,follow,max-image-preview:large" if INDEXAR else "noindex,nofollow",
    ).replace("</head>", '<link rel="stylesheet" href="estilos.css?v=' + CSS_V + '"></head>')
    + NAV.format(act_index="", act_salidas="", act_fichas="")
    + '<div class="wrap"><header class="top">' + em_cuerpo
    + '<footer><p>Vuelve a <a href="index.html">todas las estadísticas</a> o a las <a href="fichas.html">fichas</a>.</p></footer></div>'
    + PIE, encoding="utf-8")
print(empezar.SALIDA)
PAGINAS += [{"salida": empezar.SALIDA, "prioridad": "0.9"}]

# --- crear tier list ---------------------------------------------------------
import tiermaker
tm_title, tm_desc, tm_cuerpo = tiermaker.pagina("es")
url_tm = f"{DOMINIO}/tier-list-maker.html"
(AQUI / "tier-list-maker.html").write_text(
    CABECERA.format(
        title=tm_title, desc=tm_desc, url=url_tm, imgurl=f"{DOMINIO}/img/vhs-final-girl.jpg",
        ogtitle=tm_title, ogdesc=tm_desc,
        jsonld=jsonld_de({"title": tm_title, "desc": tm_desc}, url_tm),
        robots="index,follow,max-image-preview:large" if INDEXAR else "noindex,nofollow",
    ).replace("</head>", '<link rel="stylesheet" href="estilos.css?v=' + CSS_V + '"></head>')
    + NAV.format(act_index="", act_salidas="", act_fichas="")
    + '<div class="wrap"><header class="top">' + tm_cuerpo
    + '<footer><p>Vuelve a <a href="index.html">todas las estadísticas</a> o a los <a href="tops.html">tops y la tier list</a>.</p></footer></div>'
    + PIE, encoding="utf-8")
print("tier-list-maker.html")
PAGINAS += [{"salida": "tier-list-maker.html", "prioridad": "0.8"}]

# --- especial Halloween ---------------------------------------------------------
import halloween
hw_title, hw_desc, hw_cuerpo = halloween.pagina("es")
url_hw = f"{DOMINIO}/{halloween.SALIDA}"
(AQUI / halloween.SALIDA).write_text(
    CABECERA.format(
        title=hw_title, desc=hw_desc, url=url_hw, imgurl=f"{DOMINIO}/img/vhs-final-girl.jpg",
        ogtitle=hw_title, ogdesc=hw_desc,
        jsonld=jsonld_de({"title": hw_title, "desc": hw_desc}, url_hw),
        robots="index,follow,max-image-preview:large" if INDEXAR else "noindex,nofollow",
    ).replace("</head>", '<link rel="stylesheet" href="estilos.css?v=' + CSS_V + '"></head>')
    + NAV.format(act_index="", act_salidas="", act_fichas="")
    + '<div class="wrap"><header class="top">' + hw_cuerpo
    + '<footer><p>Vuelve a <a href="index.html">todas las estadísticas</a>.</p></footer></div>'
    + PIE, encoding="utf-8")
print(halloween.SALIDA)
PAGINAS += [{"salida": halloween.SALIDA, "prioridad": "0.8"}]

# --- guías: van dentro de la ficha de la caja (guia.secciones). Las direcciones
# sueltas que estuvieron publicadas unas horas llevan a su sección.
import guia
for _pre in ("", "en/"):
    for _vieja, _ancla in (("guia-a-rotten-harvest.html", ""), (guia.SAL_K, "#" + guia.ANCLA["k"]), (guia.SAL_M, "#" + guia.ANCLA["m"])):
        _dest = paginas.slug(guia.CAJA) + ".html" + _ancla
        (AQUI / (_pre + _vieja)).write_text(
            '<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex,follow">'
            f'<link rel="canonical" href="{DOMINIO}/{_pre}{paginas.slug(guia.CAJA)}.html">'
            f'<meta http-equiv="refresh" content="0;url={_dest}"><title>A Rotten Harvest</title></head>'
            f'<body><a href="{_dest}">A Rotten Harvest →</a></body></html>', encoding="utf-8")
PAGINAS += [{"salida": g["salida"], "prioridad": g["prioridad"]} for g in generadas]

# --- borrador de registro de partidas --------------------------------------
# Pagina a proposito SUELTA: no entra en la navegacion, ni en fichas.html,
# ni en el sitemap, y lleva noindex pase lo que pase. Existe solo para
# enseñarsela a quien lleva la hoja por enlace directo. Si dicen que no,
# se borra el fichero y no lo vio nadie.
#
# No escribe en su hoja: construye un enlace prerrellenado de Google Forms,
# que es una funcion publica del propio formulario. Nada entra hasta que una
# persona pulsa Submit alli.
plantilla = (AQUI / "registrar_plantilla.html").read_text(encoding="utf-8")
campos = json.loads((AQUI / "fg_form.json").read_text(encoding="utf-8"))
parejas = {f["killer"]: f["loc"] for f in D["films"]}
plantilla = plantilla.replace("__FORMJSON__", json.dumps(campos, ensure_ascii=False))
chicas = {f["killer"]: D.get("cajaGirls", {}).get(f["film"], []) for f in D["films"]}
plantilla = plantilla.replace(
    "var FORM =",
    "var PAREJAS = " + json.dumps(parejas, ensure_ascii=False) + ";\n"
    "  var CHICAS = " + json.dumps(chicas, ensure_ascii=False) + ";\n  var FORM =")

url_reg = f"{DOMINIO}/registrar.html"
(AQUI / "registrar.html").write_text(
    CABECERA.format(
        title="Registrar una partida de Final Girl",
        desc="Atajo para registrar una partida en la hoja comunitaria: tres pasos con desplegables en vez de ciento noventa campos.",
        url=url_reg, imgurl=f"{DOMINIO}/img/vhs-final-girl.jpg",
        ogtitle="Registrar una partida de Final Girl",
        ogdesc="Tres pasos con desplegables, 30 segundos.",
        jsonld=jsonld_de({"title": "Registrar una partida", "desc": "Borrador."}, url_reg),
        robots="index,follow" if INDEXAR else "noindex,nofollow",
    ).replace("</head>", '<link rel="stylesheet" href="estilos.css?v=' + CSS_V + '"></head>')
    + NAV.format(act_index="", act_salidas="", act_fichas="")
    + plantilla + PIE, encoding="utf-8")
print("registrar.html")
PAGINAS += [{"salida": "registrar.html", "prioridad": "0.6"}]

# --- otros idiomas --------------------------------------------------------
# EN, FR, DE, IT de las fichas y una portada por idioma. Las españolas
# reciben despues sus hreflang apuntando a las traducciones.
import idiomas
import sys
otras, existe_en = idiomas.generar(sys.modules[__name__])
for p in PAGINAS:
    idiomas.parchear_es(AQUI / p["salida"], p["salida"], DOMINIO, existe_en(p["salida"]))

# --- 404 -------------------------------------------------------------------
# GitHub Pages sirve 404.html para cualquier URL que no exista. Sin ella el
# visitante ve la pagina generica de GitHub y se va.
(AQUI / "404.html").write_text(
    CABECERA.format(
        title="Página no encontrada · Final Girl Stats", desc="Esta página no existe.",
        url=f"{DOMINIO}/404.html", imgurl=f"{DOMINIO}/img/vhs-final-girl.jpg",
        ogtitle="Final Girl Stats", ogdesc="", jsonld="{}", robots="noindex,follow",
    ).replace("</head>", '<link rel="stylesheet" href="/estilos.css?v=' + CSS_V + '"></head>')
    + '<div class="wrap"><header class="top"><p class="eyebrow">404</p>'
      '<h1>Aquí no hay<span class="roja">nadie</span></h1>'
      '<p class="dek">Esta página no existe. Nothing here.</p></header>'
      '<p><a href="/">Estadísticas</a> · <a href="/fichas.html">Fichas</a> · '
      '<a href="/en/">English</a> · <a href="/fr/">Français</a> · '
      '<a href="/de/">Deutsch</a> · <a href="/it/">Italiano</a></p></div>' + PIE,
    encoding="utf-8")

# --- sitemap y robots -----------------------------------------------------
# Cada URL lleva sus alternativas de idioma y la fecha de los datos: es lo
# que Google usa para decidir cuando volver.
import datetime
HOY = datetime.date.today().isoformat()

def _alt(salida):
    base = "" if salida == "index.html" else salida
    ex = existe_en(salida)
    if not any(ex(l) for l in idiomas.IDIOMAS):
        return ""
    r = f'<xhtml:link rel="alternate" hreflang="es" href="{DOMINIO}/{base}"/>'
    for l in idiomas.IDIOMAS:
        if ex(l):
            r += f'<xhtml:link rel="alternate" hreflang="{l}" href="{DOMINIO}/{l}/{base}"/>'
    return r

def _fechas_git():
    # Fecha del ultimo commit que toco cada archivo: lastmod real, no la del build.
    import subprocess
    r = subprocess.run(["git", "log", "--name-only", "--format=@%cs"], cwd=AQUI,
                       capture_output=True, text=True).stdout
    f, fecha = {}, HOY
    for linea in r.splitlines():
        if linea.startswith("@"):
            fecha = linea[1:]
        elif linea:
            f.setdefault(linea, fecha)
    return f

_FECHAS = _fechas_git()

def _mod(ruta):
    return _FECHAS.get(ruta, HOY)

urls = "".join(
    f"<url><loc>{DOMINIO}/{'' if p['salida']=='index.html' else p['salida']}</loc>"
    f"<lastmod>{_mod(p['salida'])}</lastmod><priority>{p['prioridad']}</priority>{_alt(p['salida'])}</url>"
    for p in PAGINAS
) + "".join(
    f"<url><loc>{DOMINIO}/{l}/{'' if s=='index.html' else s}</loc>"
    f"<lastmod>{_mod(l + '/' + s)}</lastmod><priority>{'0.9' if s=='index.html' else '0.7'}</priority>{_alt(s)}</url>"
    for l, s in otras
)
if INDEXAR:
    (AQUI / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}</urlset>\n'
    , encoding="utf-8")
    (AQUI / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf-8")
    print("sitemap.xml y robots.txt  -- INDEXABLE")
else:
    # Dos capas: robots.txt pide no rastrear, y cada pagina lleva noindex por
    # si llegan por un enlace directo sin pasar por robots.txt.
    (AQUI / "sitemap.xml").unlink(missing_ok=True)
    (AQUI / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    print("robots.txt  -- NO INDEXABLE (INDEXAR = False)")
    print("   La pagina se ve y se comparte, pero no entra en Google.")
    print("   Pon INDEXAR = True cuando tengas el permiso por escrito.")

# --- buscador: índice por idioma y lupa en el menú (al final: lee las páginas ya escritas)
import buscador
buscador.montar()

# --- sello en texto plano: fecha de los datos y qué es Final Girl (para bots sin JS)
print("sello en", paginas.sellar(AQUI), "páginas")
paginas.resumir_portadas(AQUI)

# --- URLs viejas -> nuevas (dic 2026): página mínima que redirige, canonical a la nueva
VIEJAS = {"crear-tier-list.html": "tier-list-maker.html", "empezar.html": "where-to-start.html"}
for _pre in ["", "en/", "fr/", "de/", "it/"]:
    for _v, _n in VIEJAS.items():
        (AQUI / _pre / _v).write_text(
            f'<!doctype html><html><head><meta charset="utf-8"><title>Final Girl Stats</title>'
            f'<link rel="canonical" href="{DOMINIO}/{_pre}{_n}"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0;url={_n}"></head>'
            f'<body><a href="{_n}">{_n}</a><script>location.replace("{_n}"+location.hash)</script></body></html>\n',
            encoding="utf-8")
print("redirecciones viejas:", len(VIEJAS) * 5)
