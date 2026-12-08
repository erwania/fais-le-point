#!/usr/bin/env python3
"""Version légère sans JavaScript d'une page « Fais le point » (lecture mobile ou aperçu statique).

Usage direct : python3 telephone.py donnees.json sortie-telephone.html
"""
import html
import json
import pathlib
import re
import sys

RE_CASE = re.compile(
    r'<g class="nd (ok|bad|neu)"[^>]*>.*?<text class="t1"[^>]*>(.*?)</text>\s*(?:<text class="t2"[^>]*>(.*?)</text>)?',
    re.S,
)


def numero(d, rang):
    m = re.fullmatch(r"[A-Za-z]*(\d+)", str(d.get("id", "")))
    return m.group(1) if m else str(rang)


def _ligne(texte):
    return " ".join(str(texte or "").split())


def markdown(data):
    R = data.get("resume") or {}
    ctx = data.get("contexte") or R.get("contexte")
    rep = data.get("verdict") or R.get("reponse")
    pts = data.get("points") or R.get("points") or []
    prem = data.get("premiere") or R.get("premiere")
    etats = data.get("etats") or {"on": "À appliquer", "off": "On garde"}
    decisions = data.get("decisions") or []
    numeros = {d["id"]: numero(d, i) for i, d in enumerate(decisions, 1)}
    if len(set(numeros.values())) != len(numeros):
        numeros = {d["id"]: str(i) for i, d in enumerate(decisions, 1)}

    md = [
        f"# {_ligne(data['title'])}",
        _ligne(data.get("sous_titre") or "version légère sans JavaScript"),
        "",
    ]
    if ctx:
        md += ["> [!CONTEXTE]", f"> {_ligne(ctx)}", ""]
    verdict = " ".join(x for x in (_ligne(rep), _ligne(prem)) if x)
    if verdict:
        md += ["> [!VERDICT]", f"> {verdict}", ""]
    if pts:
        md += ["## L'essentiel"] + [f"- {_ligne(p)}" for p in pts] + [""]

    for sec in data.get("sections", []):
        md.append(f"## {_ligne(sec.get('t'))}")
        if sec.get("intro"):
            md += [_ligne(sec["intro"]), ""]
        for c in sec.get("cartes", []):
            md.append(f"### {_ligne(c.get('t'))}")
            if c.get("texte"):
                md += [_ligne(c["texte"]), ""]
        for p in sec.get("puces", []):
            if isinstance(p, str):
                md.append(f"- {_ligne(p)}")
            else:
                detail = f" {_ligne(p.get('detail'))}" if p.get("detail") else ""
                md.append(f"- **{_ligne(p.get('titre'))}**{detail}")
        if sec.get("puces"):
            md.append("")
        for f in sec.get("frise", []):
            md.append(f"- **{_ligne(f.get('quand'))}** : {_ligne(f.get('quoi'))}")
        if sec.get("frise"):
            md.append("")
        if sec.get("comparer"):
            c = sec["comparer"]
            cols = c.get("colonnes") or []
            if cols:
                md.append("| | " + " | ".join(_ligne(x) for x in cols) + " |")
                md.append("|" + "---|" * (len(cols) + 1))
                for l in c.get("lignes", []):
                    vals = [_ligne(v) for v in l.get("valeurs", [])]
                    md.append(f"| {_ligne(l.get('critere'))} | " + " | ".join(vals) + " |")
                md.append("")
        if sec.get("tableau"):
            tb = sec["tableau"]
            cols = tb.get("colonnes") or []
            if cols:
                md.append("| " + " | ".join(_ligne(x) for x in cols) + " |")
                md.append("|" + "---|" * len(cols))
                for r in tb.get("lignes", []):
                    md.append("| " + " | ".join(_ligne(v) for v in r) + " |")
                md.append("")

    if decisions:
        exemple = ", ".join(list(numeros.values())[:3]) or "1, 2"
        a_options = next((d for d in decisions if d.get("options")), None)
        md += [
            "## Comment répondre",
            f"Réponds avec les numéros que tu choisis « {etats['on']} », par exemple « {exemple} ». "
            f"Un numéro absent reste « {etats['off']} ».",
        ]
        if a_options:
            n, lettre = numeros[a_options["id"]], a_options["options"][-1].get("id", "b")
            md.append(f"Pour une option, ajoute sa lettre : « {n}{lettre} ». Sans lettre, l'option conseillée est prise.")
        md += ["Rien ne change avant ta réponse.", ""]

        piles = data.get("piles") or [{"id": None, "t": data.get("decisions_titre") or "À trancher", "intro": ""}]
        for pile in piles:
            du_tas = decisions if pile["id"] is None else [d for d in decisions if d.get("pile") == pile["id"]]
            if not du_tas:
                continue
            md.append(f"## {_ligne(pile['t'])}")
            if pile.get("intro"):
                md += [_ligne(pile["intro"]), ""]
            for d in du_tas:
                md.append(
                    f"- **{numeros[d['id']]}. {_ligne(d['t'])}**"
                    + (" (prioritaire)" if d.get("top") else "")
                )
            md.append("")

        for d in decisions:
            n = numeros[d["id"]]
            md.append(f"## + {n}. {_ligne(d['t'])}")
            if d.get("contexte"):
                md += [_ligne(d["contexte"]), ""]
            if d.get("avant"):
                md.append(f"- **Aujourd'hui** : {_ligne(d['avant'])}")
            if d.get("apres"):
                md.append(f"- **Après** : {_ligne(d['apres'])}")
            md.append(f"- **Pour toi** : {_ligne(d.get('pourtoi'))}")
            risque = ". ".join(x for x in (_ligne(d.get("risque")), _ligne(d.get("qui"))) if x)
            if risque:
                md.append(f"- **Risque** : {risque}.")
            for o in d.get("options", []):
                md.append(
                    f"- **Option {n}{o.get('id', '')}{' (conseillée)' if o.get('reco') else ''}** : "
                    f"{_ligne(o.get('t')).rstrip('.')}. {_ligne(o.get('s'))}".rstrip()
                )
            for b in d.get("blocs", []):
                if b.get("titre"):
                    md.append(f"- **Sous-point** : {_ligne(b['titre'])}")
            if d.get("media"):
                md.append("- **Aperçu** : l'extrait se regarde sur la version interactive.")
            if d.get("annuler"):
                md.append(f"- **Pour revenir en arrière** : {_ligne(d['annuler'])}")
            md.append("")

    schema = data.get("schema") or {}
    cases = RE_CASE.findall(schema.get("svg_etroit") or schema.get("svg") or "")
    if cases:
        md.append(f"## + {_ligne(schema.get('titre') or 'Le schéma')}")
        if schema.get("sous_titre"):
            md += [_ligne(schema["sous_titre"]), ""]
        for _, t1, t2 in cases:
            md.append(f"- **{_ligne(html.unescape(t1))}**" + (f" {_ligne(html.unescape(t2))}" if t2 else ""))
        md.append("")

    if data.get("glossaire"):
        md.append("## + Les mots de cette page")
        md += [f"- **{_ligne(mot)}** : {_ligne(definition)}" for mot, definition in data["glossaire"]] + [""]
    for annexe in data.get("annexes", []):
        md.append(f"## + {_ligne(annexe.get('t') or 'Annexe')}")
        if annexe.get("lead"):
            md += [_ligne(annexe["lead"]), ""]
        for section in annexe.get("sections", []):
            if section.get("h"):
                md += ["", f"**{_ligne(section['h'])}**"]
            md += [f"- {_ligne(x)}" for x in section.get("list", [])]
            if section.get("texte"):
                md.append(_ligne(section["texte"]))
        md.append("")
    if data.get("foot"):
        md += [_ligne(data["foot"]), ""]
    return "\n".join(md)


CSS = """body{font:16.5px/1.5 -apple-system,BlinkMacSystemFont,"SF Pro Text",Helvetica,Arial,sans-serif;margin:0;background:#0c0c10;color:#f2f2f7}
main{max-width:680px;margin:0 auto;padding:18px 16px 60px}h1{font-size:26px;line-height:1.2;margin:8px 0 4px}
h2{font-size:20px;margin:26px 0 8px}h3{font-size:17px;margin:14px 0 4px}.sous{color:#9a9aa8;font-size:15px;margin:0 0 14px}
.bloc,details{background:#15151c;border:1px solid #282834;border-radius:14px;padding:12px 14px;margin:10px 0}
.verdict{border-left:5px solid #5da8ff;background:rgba(93,168,255,.12)}.contexte{color:#c8c8d6}.etiq{font-size:12px;font-weight:700;letter-spacing:.06em;color:#9a9aa8;margin-bottom:4px}
summary{font-weight:600;cursor:pointer}ul{padding-left:20px;margin:8px 0}li{margin:5px 0}
@media (prefers-color-scheme:light){body{background:#f5f6fa;color:#111318}.bloc,details{background:#fff;border-color:#dde0ea}.sous,.etiq{color:#5b606e}.contexte{color:#3c404b}}"""


def _en_ligne(texte):
    texte = html.escape(texte)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", texte)


def rendu_interne(md, titre):
    corps, liste, repli, lignes = [], False, False, md.splitlines()

    def fermer_liste():
        nonlocal liste
        if liste:
            corps.append("</ul>")
            liste = False

    def fermer_repli():
        nonlocal repli
        fermer_liste()
        if repli:
            corps.append("</details>")
            repli = False

    i = 0
    while i < len(lignes):
        l = lignes[i]
        if l.startswith("# "):
            corps.append(f"<h1>{_en_ligne(l[2:])}</h1>")
            if i + 1 < len(lignes) and lignes[i + 1].strip() and not lignes[i + 1].startswith((">", "#", "-", "|")):
                i += 1
                corps.append(f'<p class="sous">{_en_ligne(lignes[i])}</p>')
        elif l.startswith("> [!"):
            sorte = "verdict" if "VERDICT" in l else "contexte"
            texte = []
            while i + 1 < len(lignes) and lignes[i + 1].startswith(">"):
                i += 1
                texte.append(lignes[i][1:].strip())
            fermer_repli()
            corps.append(
                f'<div class="bloc {sorte}"><div class="etiq">{"VERDICT" if sorte == "verdict" else "CONTEXTE ET QUESTION"}</div>'
                f'{_en_ligne(" ".join(texte))}</div>'
            )
        elif l.startswith("## + "):
            fermer_repli()
            corps.append(f"<details><summary>{_en_ligne(l[5:])}</summary>")
            repli = True
        elif l.startswith("## "):
            fermer_repli()
            corps.append(f"<h2>{_en_ligne(l[3:])}</h2>")
        elif l.startswith("### "):
            fermer_liste()
            corps.append(f"<h3>{_en_ligne(l[4:])}</h3>")
        elif l.startswith("- "):
            if not liste:
                corps.append("<ul>")
                liste = True
            corps.append(f"<li>{_en_ligne(l[2:])}</li>")
        elif l.strip():
            fermer_liste()
            corps.append(f"<p>{_en_ligne(l)}</p>")
        else:
            fermer_liste()
        i += 1
    fermer_repli()
    return (
        '<!doctype html><html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{html.escape(titre)}</title><style>{CSS}</style></head><body><main>"
        + "\n".join(corps)
        + "</main></body></html>"
    )


def _a_du_js(contenu):
    """Détecte une balise <script> exécutable (ignore <script type="text/markdown" ...>)."""
    for m in re.finditer(r"<script\b([^>]*)>", contenu, flags=re.I):
        if 'type="text/markdown"' not in m.group(1).lower():
            return True
    return False


def construire(data, sortie_html):
    sortie_html = pathlib.Path(sortie_html)
    sortie_html.parent.mkdir(parents=True, exist_ok=True)
    md_chemin = sortie_html.with_suffix(".md")
    md = markdown(data)
    md_chemin.write_text(md, encoding="utf-8")
    sortie_html.write_text(rendu_interne(md, data["title"]), encoding="utf-8")
    if _a_du_js(sortie_html.read_text(encoding="utf-8")):
        raise ValueError("la version téléphone contient un script exécutable")
    return sortie_html, md_chemin, "rendu interne"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    donnees = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    chemin, _, moteur_ = construire(donnees, sys.argv[2])
    print(f"{chemin} : version téléphone sans JS ({moteur_})")
