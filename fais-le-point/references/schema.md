# Fais le point : schéma JSON

Format JSON d'entrée pour générer une page « Fais le point » (mode information pure, 1 à 3 décisions, ou arbitrage complet).

```json
{
  "sujet": "Refonte site vitrine · T1",
  "palette": "papier-claude",
  "title": "Titre clair du dossier ou de la décision",
  "sous_titre": "Date · périmètre · état",
  "key": "slug-unique-localstorage",
  "contexte": "1 à 3 phrases : le sujet et la question posée.",
  "verdict": "La réponse directe en 1 ou 2 phrases.",
  "points": ["Point clé 1 (facultatif, 3 max)."],
  "premiere": "La décision à prendre en premier (facultatif).",

  "sections": [
    {
      "t": "Titre naturel dicté par le sujet",
      "intro": "Phrase d'introduction courte (facultatif).",
      "cartes": [
        { "t": "Sous-sujet", "texte": "Explication en phrases de 20 mots max.", "tag": "Urgent" }
      ],
      "puces": [
        { "titre": "Point marquant.", "detail": "Détail concret en une phrase." }
      ],
      "frise": [
        { "quand": "Étape 1", "quoi": "Audit technique terminé.", "etat": "fait" },
        { "quand": "Étape 2", "quoi": "Validation des choix.", "etat": "cours" },
        { "quand": "Étape 3", "quoi": "Mise en ligne prévue.", "etat": "futur" }
      ],
      "comparer": {
        "colonnes": ["Avant", "Après"],
        "lignes": [
          { "critere": "Temps de chargement", "valeurs": ["4,2 secondes", "0,8 seconde"] }
        ]
      },
      "tableau": {
        "colonnes": ["Date", "Action", "Détail"],
        "lignes": [["15/01", "Mise en ligne", "Ouverture de la nouvelle page d'accueil"]]
      },
      "schema": { "titre": "Parcours", "svg": "<svg viewBox=\"0 0 680 220\">...</svg>" }
    }
  ],

  "piles": [
    { "id": "priorite", "t": "Ce qui change tout de suite", "intro": "Optionnel." }
  ],
  "decisions": [
    {
      "id": "D1",
      "pile": "priorite",
      "t": "Verbe d'action concret",
      "contexte": "Une ligne de contexte simple.",
      "avant": "Ce qui se passe aujourd'hui.",
      "apres": "Ce qui se passera après.",
      "pourtoi": "Ce que ça change concrètement pour toi.",
      "risque": "faible",
      "qui": "Claude",
      "top": true,
      "media": { "video": "medias/D1.mp4", "poster": "medias/D1.jpg", "caption": "Extrait" },
      "schema": { "titre": "Micro-schéma utile", "svg": "<svg viewBox=\"0 0 600 180\">...</svg>" },
      "options": [
        { "id": "a", "t": "Option courte", "s": "Ce que c'est, sa limite.", "reco": true },
        { "id": "b", "t": "Autre option", "s": "Ce que c'est, sa limite." }
      ],
      "lot": false,
      "couvre": ["S1"],
      "pourquoi": "Constat détaillé (replié dans le tiroir iOS).",
      "preuves": ["mesure ou référence fichier:ligne (replié)"],
      "blocs": [{ "titre": "a. sous-point", "fait": ["commande exacte ou action exacte"] }],
      "annuler": "Comment revenir en arrière (replié)."
    }
  ],

  "glossaire": [["Mot technique", "Définition avec une image concrète (20 mots max)."]],
  "annexes": [
    {
      "t": "Détails complémentaires",
      "lead": "Optionnel.",
      "sections": [{ "h": "Sous-titre", "list": ["Élément 1"], "texte": "Optionnel." }]
    }
  ],

  "etats": { "on": "À appliquer", "off": "On garde" },
  "decisions_titre": "À trancher",
  "compteur": "décisions activées",
  "details_label": "Voir les preuves et le détail",
  "avant_label": "Aujourd'hui",
  "apres_label": "Après",
  "top_label": "Prioritaire",
  "md": { "title": "Titre du Markdown à recoller", "on": "À appliquer", "off": "On garde", "closing": "Consigne : applique uniquement les choix activés." },
  "foot": "Phrase de bas de page."
}
```

## Champs obligatoires et facultatifs

- **Obligatoires** : `title`, `contexte` (ou `resume.contexte`), `verdict` (ou `resume.reponse`).
- **Palettes valides** (`palette`, facultatif, défaut `"papier-claude"`) :
  - Claires : `"papier-claude"`, `"albatre"`, `"sable"`.
  - Sombres : `"encre-claude"`, `"ardoise"`, `"velours"`.
- **Mode information pure (0 décision)** : omettre `decisions` et `piles` (ou `decisions: []`). La barre du bas n'est pas générée.
- **Mode 1 à 3 décisions** : `piles` peut être omis ; les décisions s'affichent sous `decisions_titre` (défaut « À trancher »).
- **Compatibilité ascendante** : `resume: { contexte, reponse, points, premiere }` est aussi accepté.
- **Médias** : chemins relatifs à la page (jamais en base64). Accepte `{ video, poster, son?, caption }` ou `{ audio, caption }` ou `{ image, caption }`, ou une liste de ces objets.
- **SVG** : classes prêtes `.nd.ok`, `.nd.bad`, `.nd.neu`, `.t1`, `.t2`, `.arr`, `.box`, `.lg`, `.sw-ok`, `.sw-bad`, flèche `marker-end="url(#ah)"`, `data-go="D1"` pour sauter à une décision.
