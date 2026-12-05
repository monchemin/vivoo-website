"""Solutions : hub /solutions/, pages métier (un gabarit, un fichier de données par
métier dans metiers/) et page /solutions/generer-des-leads/.

Les textes sont dans solutions.json et metiers/*.json, pas ici. Classes CSS préfixées mt-
(métier), couleurs limitées à la palette Vivoo (#0B3B61, #3B78A1, blanc).
"""
import hashlib
from html import escape

from build_common import *
from build_data import SCENARIOS
from build_modules import MODULES
from solutions_data import SOL, METIERS, menu_metiers, a_valider

POLES = [
    ("attirer", "Attirer", "acquisition"),
    ("converser", "Converser", "conversation"),
    ("convertir", "Convertir", "conversion"),
    ("vendre", "Vendre", "vente"),
    ("fideliser", "Fidéliser", "fidelisation"),
    ("automatiser", "Automatiser", "automatisation"),
]
MODMAP = {s: n for s, n, _ in MODULES}
SCENMAP = {s["id"]: s for s in SCENARIOS}


def e(t):
    return escape(t, quote=False)


def a(t):
    return escape(t, quote=True)


def actions(dark=False):
    second = "mt-btn mt-btn--ghost" if dark else "mt-btn mt-btn--line"
    return f"""<div class="mt-actions">
      <a class="mt-btn mt-btn--accent" href="{DEMO}" {EXT}>Parler à un spécialiste</a>
      <a class="{second}" href="{SIGNUP}" {EXT}>Créer mon compte</a>
    </div>"""


def final_cta(title, text):
    return f"""<section class="mt-cta">
  <div class="sy-wrap">
    <h2>{e(title)}</h2>
    <p>{e(text)}</p>
    {actions(dark=True)}
    <p class="mt-cta-sign">Attirez. Convertissez. Faites revenir.</p>
  </div>
</section>
"""


def qr_svg(seed):
    """Motif de code QR (décoratif) propre à chaque métier : 21 × 21 modules."""
    h = hashlib.sha256(seed.encode()).digest() * 4
    n, cells, k = 21, [], 0
    for y in range(n):
        for x in range(n):
            finder = any(x0 <= x < x0 + 7 and y0 <= y < y0 + 7 for x0, y0 in ((0, 0), (14, 0), (0, 14)))
            if finder:
                fx, fy = x % 14 if x >= 14 else x, y % 14 if y >= 14 else y
                on = fx in (0, 6) or fy in (0, 6) or (2 <= fx <= 4 and 2 <= fy <= 4)
            else:
                on = (h[k // 8] >> (k % 8)) & 1
                k += 1
            if on:
                cells.append(f'<rect x="{x}" y="{y}" width="1" height="1"/>')
    return f'<svg class="mt-qr" viewBox="0 0 {n} {n}" aria-hidden="true" focusable="false">{"".join(cells)}</svg>'


def signature_flow(slug, flux):
    """Élément signature : un lead propre au métier devient une fiche qualifiée puis un message."""
    src, fiche, msg = flux["source"], flux["fiche"], flux["message"]
    visual = qr_svg(slug) if src["type"] in ("visite", "qr") else ""
    rows = "".join(f'<div class="mt-card-row"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in fiche["champs"])
    return f"""<ol class="mt-flow" aria-label="Du lead au message">
  <li class="mt-flow-step mt-flow-step--src">
    <p class="mt-flow-k">Le lead arrive</p>
    <div class="mt-src">
      <span class="mt-src-tag">{e(src['etiquette'])}</span>
      {visual}
      <p class="mt-src-title">{e(src['titre'])}</p>
      <p class="mt-src-who">{e(src['personne'])}</p>
      <p class="mt-src-meta">{e(src['detail'])}</p>
    </div>
  </li>
  <li class="mt-flow-step mt-flow-step--card">
    <p class="mt-flow-k">{e(fiche['titre'])}</p>
    <div class="mt-card">
      <p class="mt-card-head">{e(src['personne'])}<span>Qualifiée par l'Agent IA</span></p>
      <dl>{rows}</dl>
    </div>
  </li>
  <li class="mt-flow-step mt-flow-step--msg">
    <p class="mt-flow-k">Message envoyé · {e(msg['canal'])}</p>
    <div class="mt-bubble mt-bubble--out">{e(msg['texte'])}<span class="mt-bubble-meta">Envoyé</span></div>
  </li>
</ol>"""


def versions(texts, canal, winner=None, winner_label=""):
    out = ""
    for i, t in enumerate(texts):
        win = i == winner
        tag = f'<span class="mt-version-win">{e(winner_label)}</span>' if win else ""
        out += f"""<figure class="mt-version{' is-winner' if win else ''}">
  <figcaption>Version {'ABCD'[i]}{tag}</figcaption>
  <div class="mt-phone"><p class="mt-phone-canal">{e(canal)}</p><div class="mt-bubble mt-bubble--out">{e(t)}</div></div>
</figure>"""
    return f'<div class="mt-versions">{out}</div>'


def section(cls, head, body, sub=""):
    sub_html = f'<p class="mt-lead">{e(sub)}</p>' if sub else ""
    return f"""<section class="mt-section {cls} sy-reveal">
  <div class="sy-wrap">
    <div class="mt-head"><h2 class="mt-h2">{e(head)}</h2>{sub_html}</div>
    {body}
  </div>
</section>
"""


# ---------------------------------------------------------------- Page métier

def build_metier(d):
    slug = d["slug"]
    L = d["leads"]

    sources = "".join(f"<li>{e(s)}</li>" for s in L["sources"])
    steps = "".join(f'<div><h3>{e(t)}</h3><p>{e(x)}</p></div>' for t, x in L["etapes"])
    leads_body = f"""<div class="mt-leads">
      <div class="mt-leads-intro">
        <p class="mt-lead">{e(L['texte'])}</p>
        <p class="mt-label">D'où viennent vos leads</p>
        <ul class="mt-sources">{sources}</ul>
      </div>
      {signature_flow(slug, L['flux'])}
    </div>
    <div class="mt-how">{steps}</div>"""

    week = "".join(f"""<li>
  <p class="mt-week-before"><span class="mt-week-k">Aujourd'hui</span>{e(r['aujourdhui'])}</p>
  <p class="mt-week-after"><span class="mt-week-k">Avec Vivoo</span>{e(r['avec_vivoo'])}</p>
</li>""" for r in d["semaine"])
    week_body = f'<div class="mt-week-cols" aria-hidden="true"><span>Aujourd\'hui</span><span>Avec Vivoo</span></div><ul class="mt-week">{week}</ul>'

    poles = "".join(
        f'<li><a href="/solution/{p}/"><span class="mt-pole-verb">{v}</span><span class="mt-pole-act">{e(d["parcours"][k])}</span></a></li>'
        for k, v, p in POLES)
    poles_body = f'<ul class="mt-poles">{poles}</ul>'

    optional = ""
    if d["drapeaux"].get("fiche_contact"):
        f = d["fiche_contact"]
        optional += section("mt-section--alt", f["titre"],
                            '<ul class="mt-fields">' + "".join(f"<li>{e(c)}</li>" for c in f["champs"]) + "</ul>", f["texte"])
    if d["drapeaux"].get("moments_declencheurs"):
        m = d["moments"]
        optional += section("", m["titre"],
                            '<dl class="mt-moments">' + "".join(f"<div><dt>{e(t)}</dt><dd>{e(x)}</dd></div>" for t, x in m["items"]) + "</dl>")

    mt = d["message_type"]
    ai = d["agent_ia"]
    ai_body = f"""<dl class="mt-ai">
      <div><dt>Répond</dt><dd>{e(ai['repond'])}</dd></div>
      <div><dt>Qualifie</dt><dd>{e(ai['qualifie'])}</dd></div>
      <div><dt>Passe la main</dt><dd>{e(ai['passe_la_main'])}</dd></div>
    </dl>"""

    need = d["il_vous_faut"]
    need_body = f"""<div class="mt-need">
      <div><p class="mt-label">Modules conseillés</p><ul class="mt-modules">{''.join(f'<li><a href="/produit/{m}/">{e(MODMAP[m])}</a></li>' for m in need['modules'])}</ul></div>
      <div><p class="mt-label">Canaux</p><ul class="mt-channels">{''.join(f'<li>{e(c)}</li>' for c in need['canaux'])}</ul>
        <p class="mt-note">Le premier message WhatsApp passe par un modèle approuvé par Meta.</p></div>
    </div>"""

    t = d["terrain"]
    if t.get("cas"):
        c = t["cas"]
        field_body = f'<div class="mt-case"><h3>{e(c["nom"])}</h3><p class="mt-label">{e(c["lieu"])}</p><p class="mt-lead">{e(c["texte"])}</p></div>'
        field_sub = ""
    else:
        field_body = '<ul class="mt-scen">' + "".join(
            f'<li><a href="/scenarios/#{s}"><span class="mt-scen-k">Scénario</span><h3>{e(SCENMAP[s]["home"])}</h3><p>{e(SCENMAP[s]["desc"])}</p></a></li>'
            for s in t["scenarios"]) + "</ul>"
        field_sub = "Des scénarios Vivoo à reprendre pour votre pratique."

    faq = "".join(f'<details class="mt-faq"><summary>{e(q)}</summary><p>{e(r)}</p></details>' for q, r in d["questions"])

    body = f"""
<section class="mt-hero">
  <div class="sy-wrap">
    <p class="mt-kicker">{e(d['libelle'])}<span>{e(d['sous_libelle'])}</span></p>
    <h1 class="mt-display">{e(d['accroche']['titre'])}</h1>
    <p class="mt-lead mt-lead--hero">{e(d['accroche']['texte'])}</p>
    {actions()}
  </div>
</section>
{section("mt-section--leads", L['titre'], leads_body)}
{section("mt-section--alt", "Votre semaine, aujourd'hui et avec Vivoo.", week_body)}
{section("", "Votre parcours, sur les six pôles.", poles_body, "Une action concrète par pôle, pensée pour votre métier.")}
{optional}{section("mt-section--alt", mt['titre'], versions(mt['versions'], mt['canal']), mt['texte'])}
{section("mt-section--dark", "Ce que fait l'Agent IA.", ai_body)}
{section("", "Ce qu'il vous faut.", need_body)}
{section("mt-section--alt", "Sur le terrain.", field_body, field_sub)}
{section("", "Questions du métier.", f'<div class="mt-faqs">{faq}</div>')}
{final_cta(d['cta']['titre'], d['cta']['texte'])}"""

    ld = [
        {"@context": "https://schema.org", "@type": "WebPage", "name": d["meta"]["title"],
         "description": d["meta"]["description"], "url": f"{BASE}/solutions/{slug}/",
         "keywords": ", ".join([d["libelle"]] + d["synonymes"]),
         "audience": {"@type": "BusinessAudience", "audienceType": ", ".join(d["synonymes"])}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in d["questions"]]},
    ]
    page(f"/solutions/{slug}/", a(d["meta"]["title"]), a(d["meta"]["description"]), "solutions/" + slug, body,
         trail=[("Accueil", "/"), ("Solutions", "/solutions/"), (d["libelle"], None)], extra_ld=ld)


# ---------------------------------------------------------------- Hub /solutions/

def metier_directory():
    rows = "".join(
        f'<li><a href="/solutions/{s}/"><span class="mt-dir-name">{e(n)}</span><span class="mt-dir-sub">{e(sub)}</span><span class="mt-dir-arrow" aria-hidden="true">→</span></a></li>'
        for s, n, sub, _ in menu_metiers())
    return f'<ul class="mt-dir">{rows}</ul>'


def goals_list():
    rows = "".join(
        f'<li><a href="{o["url"]}"><span class="mt-goal-name">{e(o["libelle"])}</span><span class="mt-goal-text">{e(o["texte"])}</span></a></li>'
        for o in SOL["objectifs"])
    return f'<ul class="mt-goals">{rows}</ul>'


def build_hub():
    h = SOL["hub"]
    body = f"""
<section class="mt-hero mt-hero--dark">
  <div class="sy-wrap">
    <p class="mt-kicker">{e(h['surtitre'])}</p>
    <h1 class="mt-display">{e(h['titre'])}</h1>
    <p class="mt-lead mt-lead--hero">{e(h['texte'])}</p>
  </div>
</section>
{section("", h['titre_metiers'], metier_directory())}
{section("mt-section--alt", h['titre_objectifs'], goals_list())}
<section class="mt-section sy-reveal">
  <div class="sy-wrap mt-other">
    <h2 class="mt-h2">{e(h['autre_titre'])}</h2>
    <div><p class="mt-lead">{e(h['autre_texte'])}</p>{actions()}</div>
  </div>
</section>
{final_cta("Construisons votre système commercial.", "Créez votre compte et activez les premiers modules, ou parlez à un spécialiste pour dessiner le parcours de votre métier.")}"""
    page("/solutions/", a(h["title"]), a(h["desc"]), "solutions", body,
         trail=[("Accueil", "/"), ("Solutions", None)])


# ---------------------------------------------------------------- Générer des leads

def build_leads():
    L = SOL["leads"]
    st = {s["cle"]: s for s in L["etapes"]}
    capt = st["capter"]
    visuals = {
        "capter": '<ul class="mt-sources mt-sources--inline">' + "".join(
            f"<li>{x}</li>" for x in ["Codes QR", "Pages", "Formulaires", "WhatsApp", "Instagram", "Messenger", "Prospection"]) + "</ul>"
            + f'<p class="mt-note">{e(capt["plus"])}</p>',
        "qualifier": """<div class="mt-card mt-card--static">
      <p class="mt-card-head">Nouveau lead<span>Qualifié par l'Agent IA</span></p>
      <dl><div class="mt-card-row"><dt>Besoin</dt><dd>Indiqué</dd></div><div class="mt-card-row"><dt>Budget</dt><dd>Indiqué</dd></div><div class="mt-card-row"><dt>Échéance</dt><dd>Indiquée</dd></div><div class="mt-card-row"><dt>Statut</dt><dd>Prêt pour vous</dd></div></dl>
    </div>""",
        "ecrire": versions(st["ecrire"]["versions"], "WhatsApp", st["ecrire"]["retenue"], st["ecrire"]["retenue_libelle"]),
        "relancer": '<ol class="mt-seq">' + "".join(
            f'<li><span class="mt-seq-k">{e(k)}</span>{e(v)}</li>' for k, v in st["relancer"]["sequence"]) + "</ol>",
    }
    steps = ""
    for i, s in enumerate(L["etapes"], 1):
        steps += f"""<li class="mt-step mt-step--{s['cle']} sy-reveal">
  <div class="mt-step-text"><span class="mt-step-num">{i:02d}</span><h3>{e(s['titre'])}</h3><p>{e(s['texte'])}</p></div>
  <div class="mt-step-visual">{visuals[s['cle']]}</div>
</li>"""
    table = "".join(f'<tr><th scope="row">{e(c)}</th><td data-label="Pour quoi faire">{e(u)}</td><td data-label="Condition">{e(r)}</td></tr>' for c, u, r in L["canaux"])
    examples = "".join(
        f'<li><a href="/solutions/{s}/"><span class="mt-dir-name">{e(n)}</span><span class="mt-dir-sub">{e(m)}</span><span class="mt-dir-arrow" aria-hidden="true">→</span></a></li>'
        for s, n, _, m in menu_metiers())
    body = f"""
<section class="mt-hero">
  <div class="sy-wrap">
    <p class="mt-kicker">{e(L['surtitre'])}</p>
    <h1 class="mt-display">{e(L['titre'])}</h1>
    <p class="mt-lead mt-lead--hero">{e(L['texte'])}</p>
    {actions()}
  </div>
</section>
<section class="mt-section">
  <div class="sy-wrap">
    <div class="mt-head"><h2 class="mt-h2">{e(L['etapes_titre'])}</h2></div>
    <ol class="mt-steps">{steps}</ol>
  </div>
</section>
{section("mt-section--alt", L['canaux_titre'], f'''<div class="mt-table-wrap"><table class="mt-table">
      <caption class="mt-visually-hidden">Canaux et conditions d'utilisation</caption>
      <thead><tr><th scope="col">Canal</th><th scope="col">Pour quoi faire</th><th scope="col">Condition</th></tr></thead>
      <tbody>{table}</tbody></table></div>''', L['canaux_texte'])}
{section("", L['exemples_titre'], f'<ul class="mt-dir mt-dir--examples">{examples}</ul>')}
{final_cta(L['cta_titre'], L['cta_texte'])}"""
    page("/solutions/generer-des-leads/", a(L["title"]), a(L["desc"]), "solutions/generer-des-leads", body,
         trail=[("Accueil", "/"), ("Solutions", "/solutions/"), ("Générer des leads", None)])


if __name__ == "__main__":
    build_hub()
    build_leads()
    for d in METIERS.values():
        build_metier(d)
    pending = a_valider()
    if pending:
        print("Textes à valider : " + ", ".join(pending))
    print("ok")
