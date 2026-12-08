#!/usr/bin/env python3
"""Construit une page unique « Fais le point » (Claude Éditorial + 6 palettes minérales).

Usage : python3 build.py donnees.json sortie.html [--souple]

Refuse :
- titre, contexte ou verdict manquant ;
- id de décision en double, pile inconnue (si piles fournies), plus d'une option conseillée ;
- tiret cadratin ;
- phrase de plus de 20 mots dans les textes visibles à l'ouverture (--souple avertit au lieu de
  refuser pour la longueur des phrases seulement).

Écrit toujours deux fichiers :
- sortie.html : page interactive autonome (polices Newsreader + Inter embarquées, 6 palettes) ;
- sortie-telephone.html : version allégée sans JavaScript (lecture mobile ou aperçu statique).
"""
import base64
import html
import json
import pathlib
import re
import sys
import unicodedata

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import telephone  # noqa: E402

MAX_MOTS = 20
PALETTES_VALIDES = {
    "papier-claude", "encre-claude", "albatre", "ardoise", "velours", "sable",
    "obsidienne", "braise", "ocean", "foret", "amethyste", "porcelaine", "sable-dore",
}
FONTS_SPEC = [
    ("FlpNewsreader", "Newsreader-500.woff2", 400, "normal"),
    ("FlpNewsreader", "Newsreader-600.woff2", 600, "normal"),
    ("FlpNewsreader", "Newsreader-Italic-400.woff2", 400, "italic"),
    ("FlpInter", "Inter-400.woff2", 400, "normal"),
    ("FlpInter", "Inter-700.woff2", 600, "normal"),
]
BAR_HTML = (
    '<div class="dock-wrap"><div class="dock">'
    '<div class="out" id="out"><pre id="mdtxt"></pre></div>'
    '<div class="dock-in">'
    '<div class="dock-cnt"><b id="cnt">0</b> sur <span id="tot">0</span> <span id="unite"></span></div>'
    '<button type="button" class="btn sec" id="voir">Voir</button>'
    '<button type="button" class="btn go" id="copier">Copier mon choix</button>'
    '</div></div></div>'
)


def fonts_css():
    dossier = HERE / "fonts"
    regles = []
    for famille, fichier, graisse, style in FONTS_SPEC:
        p = dossier / fichier
        if not p.exists():
            continue
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        regles.append(
            f'@font-face{{font-family:"{famille}";'
            f'src:url(data:font/woff2;base64,{b64}) format("woff2");'
            f"font-weight:{graisse};font-style:{style};font-display:swap;}}"
        )
    return "\n".join(regles)


def slugifier(texte):
    norm = unicodedata.normalize("NFKD", str(texte or "")).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", norm.lower()).strip("-")
    return slug or "fais-le-point"


def phrases(t):
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", str(t or "")) if p.strip()]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    souple = "--souple" in sys.argv
    if len(args) != 2:
        sys.exit(__doc__)
    src, out = args
    data = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    erreurs, avis = [], []

    if not data.get("title"):
        erreurs.append("champ manquant : title")
    if not data.get("key"):
        data["key"] = slugifier(data.get("title"))

    R = data.get("resume") or {}
    ctx = data.get("contexte") or R.get("contexte")
    rep = data.get("verdict") or R.get("reponse")
    if not ctx:
        erreurs.append("contexte manquant : renseigne contexte (ou resume.contexte)")
    if not rep:
        erreurs.append("verdict manquant : renseigne verdict (ou resume.reponse)")

    if data.get("palette") and data["palette"] not in PALETTES_VALIDES:
        erreurs.append(
            f"palette inconnue : {data['palette']} (valides : papier-claude, encre-claude, albatre, ardoise, velours, sable)"
        )

    decisions = data.get("decisions") or []
    piles_list = data.get("piles") or []
    piles = {p["id"] for p in piles_list if isinstance(p, dict) and p.get("id")}

    ids = [d.get("id") for d in decisions]
    if any(not x for x in ids):
        erreurs.append("une décision n'a pas d'id")
    elif len(ids) != len(set(ids)):
        erreurs.append("id de décision en double")

    for d in decisions:
        if piles and d.get("pile") not in piles:
            erreurs.append(f"{d.get('id')} : pile inconnue {d.get('pile')}")
        if sum(1 for o in d.get("options", []) if o.get("reco")) > 1:
            erreurs.append(f"{d.get('id')} : plusieurs options conseillées")
        for f in ("t", "pourtoi"):
            if not d.get(f):
                erreurs.append(f"{d.get('id')} : champ {f} vide")

    if len(ids) > 16:
        avis.append(f"{len(ids)} décisions : au-delà de 16, regroupe les petits points en lots")

    if "\u2014" in json.dumps(data, ensure_ascii=False):
        erreurs.append("tiret cadratin présent : remplace-le par « : », « , » ou des parenthèses")

    lus = [ctx, rep, data.get("premiere") or R.get("premiere")]
    lus += list(data.get("points") or R.get("points") or [])
    lus += [s for pair in data.get("steps", []) for s in pair]
    lus += [p.get("intro") for p in piles_list]
    lus += [d for _, d in data.get("glossaire", [])]
    for bloc in ("schema", "carte"):
        if data.get(bloc):
            lus.append(data[bloc].get("sous_titre"))
    for sec in data.get("sections", []):
        lus.append(sec.get("intro"))
        for c in sec.get("cartes", []):
            lus.append(c.get("texte"))
        for p in sec.get("puces", []):
            if isinstance(p, str):
                lus.append(p)
            else:
                lus += [p.get("titre"), p.get("detail")]
        for f in sec.get("frise", []):
            lus.append(f.get("quoi"))
    for d in decisions:
        lus += [d.get("t"), d.get("contexte"), d.get("avant"), d.get("apres"), d.get("pourtoi")]
        lus += [f"{o['t']}. {o.get('s', '')}" for o in d.get("options", [])]

    longues = [(len(p.split()), p) for t in lus for p in phrases(t) if len(p.split()) > MAX_MOTS]
    for n, p in longues:
        (avis if souple else erreurs).append(f"phrase de {n} mots : {p}")

    for a in avis:
        print("avis :", a)
    if erreurs:
        sys.exit("refusé :\n- " + "\n- ".join(erreurs))

    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    bar = BAR_HTML if decisions else ""
    page = (
        tpl.replace("/*TITLE*/", html.escape(data["title"]))
        .replace("/*FONTS*/", fonts_css())
        .replace("/*BAR*/", bar)
        .replace("/*DATA*/", payload)
    )
    sortie = pathlib.Path(out)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(page, encoding="utf-8")
    mode = f"{len(ids)} décisions" if ids else "information seule"
    print(f"{out} : {mode}, {len(page) // 1024} Ko")

    tel = sortie.with_name(sortie.stem + "-telephone.html")
    try:
        tel, _, moteur = telephone.construire(data, tel)
    except Exception as exc:
        sys.exit(f"refusé : la version téléphone n'a pas pu être écrite ({exc}).")
    print(f"{tel} : version téléphone sans JS ({moteur})")


if __name__ == "__main__":
    main()
