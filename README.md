# Fais le point (Skill IA gratuit)

Remplace les pavés de chat IA par une page web éditoriale claire, autonome et vérifiée automatiquement (**20 mots maximum** par phrase visible, inspiré des manuels aéronautiques Airbus/Boeing et du skill `/wait-what` de Matt Pocock).

- **Être informé clairement** : *Contexte* + *Verdict en 10 secondes* en haut, détails techniques rangés dans des tiroirs dépliables.
- **Décider clairement** : une carte par choix (`Aujourd'hui` vs `Après`), interrupteurs éteints par défaut, bouton *Copier mon choix*.
- **Alléger sa charge mentale** : script Python `build.py` intégré qui bloque les phrases de plus de 20 mots avant l'affichage.

## Téléchargement direct (1 clic)

👉 **[Télécharger `fais-le-point.zip` (dernière version)](https://github.com/erwania/fais-le-point/releases/latest/download/fais-le-point.zip)**

## Installer sur Claude (dès le plan gratuit à 0 €, sans coder)

1. Télécharge `fais-le-point.zip` **sans le décompresser**.
2. Dans Claude, ouvre **Paramètres → Capacités** et active **Exécution de code et création de fichiers**.
3. Ouvre **Personnaliser → Skills**, importe `fais-le-point.zip` et active **« Fais le point »**.

## Installer dans les outils locaux (standard ouvert Agent Skills)

Décompresse `fais-le-point.zip` dans le dossier des skills de ton outil (Python 3 requis) :
- **Claude Code** : `~/.claude/skills/fais-le-point/`
- **Antigravity, Cursor, Codex, Gemini CLI** : `~/.agents/skills/fais-le-point/`

## Liens

- [Article complet & guide pas à pas (Substack ErwanIA)](https://erwania.substack.com)
- [Chaîne YouTube Erwan | IA](https://www.youtube.com/@erwania)
- [Standard ouvert Agent Skills](https://agentskills.io)
