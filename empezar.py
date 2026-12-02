"""Página "Final Girl, el juego de mesa: qué es y por qué caja empezar".

Para quien busca "Final Girl board game" / "juego de mesa": responde qué es,
qué hace falta y por qué caja empezar, con nuestras cifras. Las cajas
recomendadas son elección editorial de Rafel; los números salen de los datos
en cada montaje.
"""
import json

import idiomas as I
import paginas as P

SALIDA = "where-to-start.html"

# Elección editorial (por orden). Si una deja de existir en los datos, se salta.
PARA_EMPEZAR = ["The Happy Trails Horror", "Once Upon a Full Moon", "Frightmare on Maple Lane"]

NIVEL = {
    "en": {"Principiante": "Beginner", "Principiante+": "Beginner+", "Medio": "Medium", "Medio+": "Medium+", "Avanzado": "Advanced", "Experto": "Expert"},
    "fr": {"Principiante": "Débutant", "Principiante+": "Débutant+", "Medio": "Moyen", "Medio+": "Moyen+", "Avanzado": "Avancé", "Experto": "Expert"},
    "de": {"Principiante": "Einsteiger", "Principiante+": "Einsteiger+", "Medio": "Mittel", "Medio+": "Mittel+", "Avanzado": "Fortgeschritten", "Experto": "Experte"},
    "it": {"Principiante": "Principiante", "Principiante+": "Principiante+", "Medio": "Medio", "Medio+": "Medio+", "Avanzado": "Avanzato", "Experto": "Esperto"},
}

T = {
    "es": {
        "title": "Final Girl, el juego de mesa: qué es y por qué caja empezar",
        "desc": "Qué es Final Girl, qué necesitas para jugar y por qué caja empezar, según {n} partidas reales de la comunidad.",
        "eb": "Juego de mesa · por dónde empezar",
        "h1": "Final Girl,<span class=\"roja\">el juego de mesa</span>",
        "que_h": "Qué es Final Girl",
        "que": "Final Girl es un juego de mesa inspirado en las películas de terror clásicas. Una experiencia en solitario muy pulida y variada, porque cada película tiene sus propias mecánicas. Y un solo objetivo: sobrevivir.",
        "nec_h": "Qué necesitas para jugar",
        "nec": ["<b>La caja básica (Core Box):</b> las chicas, los dados y las reglas.",
                "<b>Al menos una película (Feature Film):</b> cada una trae un killer y un mapa."],
        "nec_p": "Con la caja básica sola no se puede jugar.",
        "emp_h": "Por qué caja empezar, según {n} partidas reales",
        "emp": {"The Happy Trails Horror": "sin reglas propias, solo el reglamento básico. La mejor para aprender.",
                "Once Upon a Full Moon": "fácil de aprender y de las que más se ganan.",
                "Frightmare on Maple Lane": "dificultad media y de las más ganables."},
        "gana": "se gana el {wr} ({g} partidas)",
        "dur_h": "Para más adelante",
        "ojo": "Ojo: ganar mucho no significa que sea sencilla. {c} es la que más se gana ({wr}), pero sus reglas son de las más complicadas.",
        "tabla_h": "Todas las cajas",
        "th": ["Caja", "Victorias", "Partidas", "Nivel"],
        "sig": "Cada caja tiene su ficha con guía, victorias por mapa y consejos: pulsa su nombre. También tienes la <a href=\"tops.html\">tier list</a> y <a href=\"index.html\">todas las estadísticas</a>.",
        "faq": [("¿Qué necesito para jugar a Final Girl?", "La caja básica (Core Box) y al menos una película (Feature Film). Con la básica sola no se puede jugar."),
                ("¿Por qué caja de Final Girl empiezo?", "{e0}: no tiene reglas propias y se gana el {e0w}. Después, {e1} ({e1w}) o {e2} ({e2w})."),
                ("¿Cuál es la caja más difícil de Final Girl?", "{d0}: se gana solo el {d0w} de {d0g} partidas registradas por la comunidad.")],
    },
    "en": {
        "title": "Final Girl board game: what it is and which box to start with",
        "desc": "What Final Girl is, what you need to play and which box to start with, based on {n} real games logged by the community.",
        "eb": "Board game · where to start",
        "h1": "Final Girl,<span class=\"roja\">the board game</span>",
        "que_h": "What is Final Girl",
        "que": "Final Girl is a board game inspired by classic horror movies. A very polished and varied solo experience, because every film has its own mechanics. And just one goal: survive.",
        "nec_h": "What you need to play",
        "nec": ["<b>The Core Box:</b> the final girls, the dice and the rules.",
                "<b>At least one Feature Film:</b> each one brings a killer and a map."],
        "nec_p": "You can't play with the Core Box alone.",
        "emp_h": "Which box to start with, based on {n} real games",
        "emp": {"The Happy Trails Horror": "no special rules, just the core rules. The best one to learn.",
                "Once Upon a Full Moon": "easy to learn and one of the most winnable.",
                "Frightmare on Maple Lane": "medium difficulty and one of the most winnable."},
        "gana": "{wr} win rate ({g} games)",
        "dur_h": "For later",
        "ojo": "Careful: a high win rate doesn't mean simple. {c} has the highest win rate ({wr}), but its rules are among the most complex.",
        "tabla_h": "Every box",
        "th": ["Box", "Win rate", "Games", "Level"],
        "sig": "Every box has its own page with a guide, win rate by map and tips: click its name. There's also the <a href=\"tops.html\">tier list</a> and <a href=\"index.html\">all the stats</a>.",
        "faq": [("What do I need to play Final Girl?", "The Core Box and at least one Feature Film. You can't play with the Core Box alone."),
                ("Which Final Girl box should I start with?", "{e0}: it has no special rules and a {e0w} win rate. Then {e1} ({e1w}) or {e2} ({e2w})."),
                ("What is the hardest Final Girl box?", "{d0}: only {d0w} of {d0g} games logged by the community are won.")],
    },
    "fr": {
        "title": "Final Girl, le jeu de société : c'est quoi et par quelle boîte commencer",
        "desc": "Ce qu'est Final Girl, ce qu'il faut pour jouer et par quelle boîte commencer, d'après {n} vraies parties de la communauté.",
        "eb": "Jeu de société · par où commencer",
        "h1": "Final Girl,<span class=\"roja\">le jeu de société</span>",
        "que_h": "Qu'est-ce que Final Girl",
        "que": "Final Girl est un jeu de société inspiré des films d'horreur classiques. Une expérience en solo très soignée et variée, car chaque film a ses propres mécaniques. Et un seul objectif : survivre.",
        "nec_h": "Ce qu'il faut pour jouer",
        "nec": ["<b>La boîte de base (Core Box) :</b> les final girls, les dés et les règles.",
                "<b>Au moins un film (Feature Film) :</b> chacun apporte un killer et une carte."],
        "nec_p": "On ne peut pas jouer avec la boîte de base seule.",
        "emp_h": "Par quelle boîte commencer, d'après {n} vraies parties",
        "emp": {"The Happy Trails Horror": "pas de règles spéciales, seulement les règles de base. La meilleure pour apprendre.",
                "Once Upon a Full Moon": "facile à apprendre et parmi les plus gagnables.",
                "Frightmare on Maple Lane": "difficulté moyenne et parmi les plus gagnables."},
        "gana": "{wr} de victoires ({g} parties)",
        "dur_h": "Pour plus tard",
        "ojo": "Attention : gagner souvent ne veut pas dire simple. {c} a le meilleur taux de victoire ({wr}), mais ses règles sont parmi les plus complexes.",
        "tabla_h": "Toutes les boîtes",
        "th": ["Boîte", "Victoires", "Parties", "Niveau"],
        "sig": "Chaque boîte a sa page avec guide, victoires par carte et conseils : cliquez sur son nom. Voir aussi la <a href=\"tops.html\">tier list</a> et <a href=\"index.html\">toutes les stats</a>.",
        "faq": [("Que faut-il pour jouer à Final Girl ?", "La boîte de base (Core Box) et au moins un film (Feature Film). On ne peut pas jouer avec la boîte de base seule."),
                ("Par quelle boîte de Final Girl commencer ?", "{e0} : pas de règles spéciales et {e0w} de victoires. Ensuite {e1} ({e1w}) ou {e2} ({e2w})."),
                ("Quelle est la boîte la plus difficile de Final Girl ?", "{d0} : seulement {d0w} de victoires sur {d0g} parties enregistrées par la communauté.")],
    },
    "de": {
        "title": "Final Girl Brettspiel: was es ist und mit welcher Box man anfängt",
        "desc": "Was Final Girl ist, was man zum Spielen braucht und mit welcher Box man anfängt, basierend auf {n} echten Partien der Community.",
        "eb": "Brettspiel · wo anfangen",
        "h1": "Final Girl,<span class=\"roja\">das Brettspiel</span>",
        "que_h": "Was ist Final Girl",
        "que": "Final Girl ist ein Brettspiel, inspiriert von klassischen Horrorfilmen. Ein sehr ausgefeiltes und abwechslungsreiches Solo-Erlebnis, denn jeder Film hat eigene Mechaniken. Und nur ein Ziel: überleben.",
        "nec_h": "Was du zum Spielen brauchst",
        "nec": ["<b>Die Grundbox (Core Box):</b> die Final Girls, die Würfel und die Regeln.",
                "<b>Mindestens einen Film (Feature Film):</b> jeder bringt einen Killer und eine Karte mit."],
        "nec_p": "Mit der Grundbox allein kann man nicht spielen.",
        "emp_h": "Mit welcher Box anfangen, basierend auf {n} echten Partien",
        "emp": {"The Happy Trails Horror": "keine Sonderregeln, nur die Grundregeln. Die beste zum Lernen.",
                "Once Upon a Full Moon": "leicht zu lernen und eine der am häufigsten gewonnenen.",
                "Frightmare on Maple Lane": "mittlere Schwierigkeit und eine der am häufigsten gewonnenen."},
        "gana": "{wr} Siegquote ({g} Partien)",
        "dur_h": "Für später",
        "ojo": "Achtung: eine hohe Siegquote heißt nicht einfach. {c} hat die höchste Siegquote ({wr}), aber ihre Regeln gehören zu den kompliziertesten.",
        "tabla_h": "Alle Boxen",
        "th": ["Box", "Siege", "Partien", "Niveau"],
        "sig": "Jede Box hat eine eigene Seite mit Guide, Siegquote pro Karte und Tipps: klick auf den Namen. Außerdem gibt es die <a href=\"tops.html\">Tier List</a> und <a href=\"index.html\">alle Statistiken</a>.",
        "faq": [("Was brauche ich, um Final Girl zu spielen?", "Die Grundbox (Core Box) und mindestens einen Film (Feature Film). Mit der Grundbox allein kann man nicht spielen."),
                ("Mit welcher Final-Girl-Box fange ich an?", "{e0}: keine Sonderregeln und {e0w} Siegquote. Danach {e1} ({e1w}) oder {e2} ({e2w})."),
                ("Was ist die schwerste Final-Girl-Box?", "{d0}: nur {d0w} von {d0g} Partien der Community werden gewonnen.")],
    },
    "it": {
        "title": "Final Girl, il gioco da tavolo: cos'è e da quale scatola iniziare",
        "desc": "Cos'è Final Girl, cosa serve per giocare e da quale scatola iniziare, secondo {n} partite reali della community.",
        "eb": "Gioco da tavolo · da dove iniziare",
        "h1": "Final Girl,<span class=\"roja\">il gioco da tavolo</span>",
        "que_h": "Cos'è Final Girl",
        "que": "Final Girl è un gioco da tavolo ispirato ai classici film horror. Un'esperienza in solitario molto curata e varia, perché ogni film ha le sue meccaniche. E un solo obiettivo: sopravvivere.",
        "nec_h": "Cosa serve per giocare",
        "nec": ["<b>La scatola base (Core Box):</b> le final girl, i dadi e le regole.",
                "<b>Almeno un film (Feature Film):</b> ognuno porta un killer e una mappa."],
        "nec_p": "Con la sola scatola base non si può giocare.",
        "emp_h": "Da quale scatola iniziare, secondo {n} partite reali",
        "emp": {"The Happy Trails Horror": "nessuna regola speciale, solo il regolamento base. La migliore per imparare.",
                "Once Upon a Full Moon": "facile da imparare e tra le più vincibili.",
                "Frightmare on Maple Lane": "difficoltà media e tra le più vincibili."},
        "gana": "{wr} di vittorie ({g} partite)",
        "dur_h": "Per dopo",
        "ojo": "Attenzione: vincere spesso non vuol dire semplice. {c} ha la percentuale di vittorie più alta ({wr}), ma le sue regole sono tra le più complesse.",
        "tabla_h": "Tutte le scatole",
        "th": ["Scatola", "Vittorie", "Partite", "Livello"],
        "sig": "Ogni scatola ha la sua pagina con guida, vittorie per mappa e consigli: clicca sul nome. C'è anche la <a href=\"tops.html\">tier list</a> e <a href=\"index.html\">tutte le statistiche</a>.",
        "faq": [("Cosa serve per giocare a Final Girl?", "La scatola base (Core Box) e almeno un film (Feature Film). Con la sola scatola base non si può giocare."),
                ("Da quale scatola di Final Girl inizio?", "{e0}: nessuna regola speciale e {e0w} di vittorie. Poi {e1} ({e1w}) o {e2} ({e2w})."),
                ("Qual è la scatola più difficile di Final Girl?", "{d0}: si vince solo il {d0w} di {d0g} partite registrate dalla community.")],
    },
}


def _nivel(film, lang):
    n = (P.D.get("consejos", {}).get(film) or {}).get("nivel", "")
    return n if lang == "es" else NIVEL[lang].get(n, n)


def pagina(lang):
    t = T[lang]
    D = P.D
    n = I.num(D["meta"]["total"], lang)
    films = {f["film"]: f for f in D["films"]}
    pc = lambda x: I.pc(x, lang, 0)
    link = lambda f: f'<a href="{P.slug(f["film"])}.html">{f["film"]}</a> ({f["killer"]})'
    emp = [films[c] for c in PARA_EMPEZAR if c in films]
    duras = sorted(D["films"], key=lambda f: f["wr"])[:3]
    top = max(D["films"], key=lambda f: f["wr"])
    h = [f'<p class="eyebrow">{t["eb"]}</p>', f'<h1>{t["h1"]}</h1>', "</header>",
         f'<h2>{t["que_h"]}</h2><p>{t["que"]}</p>',
         f'<h2>{t["nec_h"]}</h2><ul>' + "".join(f"<li>{x}</li>" for x in t["nec"]) + f'</ul><p>{t["nec_p"]}</p>',
         f'<h2>{t["emp_h"].format(n=n)}</h2><ul>'
         + "".join(f'<li><b>{link(f)}</b>: {t["emp"][f["film"]].rstrip(".")}; {t["gana"].format(wr=pc(f["wr"]), g=I.num(f["plays"], lang))}.</li>' for f in emp)
         + "</ul>",
         f'<h2>{t["dur_h"]}</h2><ul>'
         + "".join(f'<li><b>{link(f)}</b>: {t["gana"].format(wr=pc(f["wr"]), g=I.num(f["plays"], lang))}.</li>' for f in duras)
         + "</ul>"]
    if (D.get("consejos", {}).get(top["film"]) or {}).get("nivel") == "Experto":
        h.append(f'<div class="aviso"><p>{t["ojo"].format(c=link(top), wr=pc(top["wr"]))}</p></div>')
    h.append(f'<h2>{t["tabla_h"]}</h2>')
    h.append(P.tabla(t["th"], [[link(f), pc(f["wr"]), I.num(f["plays"], lang), _nivel(f["film"], lang)]
                               for f in sorted(D["films"], key=lambda f: -f["wr"])]))
    h.append(f'<p>{t["sig"]}</p>')
    v = {}
    for i, f in enumerate(emp[:3]):
        v[f"e{i}"], v[f"e{i}w"] = f["film"], pc(f["wr"])
    v["d0"], v["d0w"], v["d0g"] = duras[0]["film"], pc(duras[0]["wr"]), I.num(duras[0]["plays"], lang)
    pares = [(q, a.format(**v)) for q, a in t["faq"]]
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang,
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pares]}
    h.append('<div class="tl-faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in pares) + "</div>")
    h.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>")
    return t["title"], t["desc"].format(n=n)[:158], "\n".join(h)
