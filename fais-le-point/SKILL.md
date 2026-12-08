---
name: fais-le-point
description: "À utiliser automatiquement dès qu'une réponse structurée dépasse une dizaine de lignes : audit, diagnostic, bilan, plan d'action, architecture, comparaison ou arbitrage à trancher (dès 2 options). Au lieu d'un long pavé dans le chat, génère une page HTML éditoriale autonome hors ligne (typographie Newsreader + Inter, bloc Contexte et question, Verdict mis en avant, phrases de 20 mots max, bulles Aujourd'hui/Après, interrupteurs iOS, tiroirs de preuves repliables, 6 palettes claires et sombres). Déclencheurs explicites : « fais le point », « page de choix », « avec des switchs », ou tout dossier multi-étapes à faire valider."
---

# Fais le point

Un format unique pour remplacer les longs murs de texte dans un chat par une page claire, structurée et prête à trancher. Il couvre trois situations : une synthèse informative (0 décision), un point avec 1 à 3 choix, ou un arbitrage complet (4 à 16 décisions).

## Quand l'utiliser

- **Systématiquement** dès qu'un sujet comporte plusieurs pièces mobiles, un bilan détaillé, un audit, un plan d'action, une comparaison ou des décisions à faire valider.
- **Un seul format pour les 3 cas** :
  1. **Information pure (0 décision)** : `decisions` vide ou omis. Contexte, Verdict, sections naturelles et annexes repliables. La barre de choix en bas est absente.
  2. **Point + 1 à 3 décisions** : Contexte, Verdict, sections d'éclairage si besoin, puis cartes de décision directement sous « À trancher » (sans forcer de `piles`).
  3. **Gros arbitrage (4 à 16 décisions)** : Contexte, Verdict, `piles` rangées par conséquence, cartes de décision avec bulles Aujourd'hui/Après, interrupteurs iOS, options, tiroirs iOS et barre fixe « Copier mon choix ».
- **Ne pas l'utiliser** pour une réponse simple de moins de 8 lignes dans le chat.

## 1. Rédiger : clarté stricte (norme 20 mots)

- **Contexte et question en premier, toujours.** Bloc discret « Contexte et question » : 1 à 3 phrases rappelant le sujet (toujours le même nom d'une page à l'autre) et la question posée.
- **Verdict juste après.** Réponse directe en 1 à 2 phrases, 0 à 3 points clés max, et la décision à prendre en premier s'il y en a.
- **Une idée par phrase, voix active, 20 mots au plus.** `build.py` refuse toute phrase plus longue dans les blocs visibles à l'ouverture (`--souple` uniquement pour une citation exacte).
- **Un seul mot pour une seule notion** partout dans la page.
- **Définis chaque terme technique** avec une image du quotidien (dans le texte ou dans `glossaire` replié en bas).
- **Chemins, commandes, identifiants et preuves techniques** vont dans les tiroirs iOS repliés (`pourquoi`, `preuves`, `blocs`, `annuler`), jamais dans la partie lue en premier.
- **Garde les chiffres, dates, conditions et incertitudes.** Ce qui est annoncé « fait » doit avoir été vérifié concrètement.
- **Tutoiement (ou vouvoiement selon la demande). Pas de tiret cadratin. Pas d'emoji dans une page.**

## 2. Structurer la page (entrée directe, zéro bruit)

1. **Barre du haut** : mention `sujet` à gauche + **sélecteur de 6 palettes minérales** à droite (**Papier Claude**, **Encre Claude**, **Albâtre**, **Ardoise**, **Velours**, **Sable**). Typographie embarquée hors ligne (`Newsreader` + `Inter`). Tu peux fixer une `palette` de départ dans le JSON (`papier-claude` par défaut).
2. **Titre + sous-titre** -> **Contexte et question** -> **Verdict**.
3. **Sections d'information (`sections`, facultatif)** : 0 à 3 sections naturelles dictées par le sujet (`cartes`, `puces`, `frise`, `comparer`, `tableau`, `schema`).
   - Pas de section fourre-tout « Ce qui compte maintenant ».
   - Pas de pastilles d'état forcées (`[fait]`, `[bloqué]`) sur chaque ligne.
4. **Décisions (`decisions`, 0 à 16)** : rangées par conséquence pour l'utilisateur (`piles`), jamais par catégorie technique. Rien n'est activé d'avance. Une seule option conseillée par décision. Au-delà de 10 décisions, marque `top: true` sur les plus utiles. Regroupe les petits points similaires en un lot (`lot: true`, sous-points `a.`, `b.`).
   - Ordre dans chaque carte : titre commençant par un verbe -> ligne de contexte -> interrupteur iOS -> aperçu `media` ou micro-schéma `d.schema` (uniquement si utile) -> **bulles Aujourd'hui / Après** côte à côte -> **Pour toi** -> risque et qui le fait -> options radio -> **tiroir iOS** (constat, preuves, ce qui sera fait, comment annuler) -> note facultative.
5. **Annexes (`annexes`, `glossaire`)** : 0 à 3 tiroirs iOS en bas, seulement s'ils servent vraiment. Jamais de rubrique vide.

## 3. Produire la page

1. Rédige les données JSON selon `references/schema.md` (dans ce dossier de skill).
2. Repère le dossier où se trouve ce fichier `SKILL.md` (par exemple `/mnt/skills/user/fais-le-point` sur Claude.ai, `~/.claude/skills/fais-le-point` sur Claude Code, ou `.agents/skills/fais-le-point` en local), puis lance :
   ```bash
   python3 "<dossier-du-skill>/build.py" donnees.json sortie.html
   ```
   Le script vérifie toutes les règles (contexte, verdict, 20 mots max, zéro tiret cadratin, IDs, options) et génère toujours deux pages et leur brouillon Markdown :
   - `sortie.html` : la page interactive complète (zéro ressource réseau, autonome hors ligne).
   - `sortie-telephone.html` : la version allégée sans JavaScript (lecture mobile ou aperçu statique).
   - `sortie-telephone.md` : le brouillon Markdown de cette version allégée.
3. Si `build.py` signale une phrase de plus de 20 mots ou une erreur, raccourcis le texte et relance jusqu'à obtenir `ok`.

## 4. Livrer au bon endroit

- **Dans Claude (web ou app Desktop)** :
  - Génère `sortie.html` dans ton répertoire de travail, puis copie uniquement `sortie.html` dans `/mnt/user-data/outputs/` (si ce dossier existe) pour afficher la carte interactive de téléchargement dans la conversation.
  - Ne place `sortie-telephone.html` dans `/mnt/user-data/outputs/` que si l'utilisateur demande explicitement une version sans JavaScript.
- **Dans un agent local ou IDE (Claude Code, Codex, Antigravity, Gemini CLI)** :
  - Écris `sortie.html` dans le répertoire de travail (ou le dossier d'artefacts de ton outil), ouvre-la dans le navigateur si disponible, et donne un résumé en 2 à 4 lignes avec le chemin ou lien vers la page.

## 5. Quand l'utilisateur renvoie son choix

- L'utilisateur clique sur « Copier mon choix » en bas de la page et colle le Markdown dans la conversation.
- Ce récapitulatif fait foi : exécute uniquement les décisions marquées « À appliquer » (avec l'option retenue), laisse intactes les décisions « On garde », et respecte les éventuelles notes ajoutées sous chaque carte.
- Si une note contredit l'option cochée, clarifie avant d'agir.
- Une note sur un élément resté éteint constitue une nouvelle remarque, jamais un accord d'exécution.

Ne modifie pas `template.html` pour une page ponctuelle.
