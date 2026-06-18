# POO - Atelier complémentaire S19 : ajouter un livre (fenêtre modale)

Atelier **facultatif**, à faire après la séance 19 ou à domicile. On ajoute
à l'interface le verbe qui lui manque : **créer** un livre, via une fenêtre
modale (`QDialog`). On y réinvestit le discriminateur de type de la S18 (à la
saisie cette fois) et la règle « le domaine valide, l'interface réagit ».

## Installation

```bash
pip install PySide6
```

## Lancer

```bash
python ajout_livre_squelette.py
```

## Lancer un test sans affichage (headless)

```bash
# Linux / macOS
QT_QPA_PLATFORM=offscreen python -m unittest test_diagnostic -v

# Windows (PowerShell)
$env:QT_QPA_PLATFORM="offscreen"; python -m unittest test_diagnostic -v
```

## Contenu

| Fichier | Rôle |
|---|---|
| `ajout_livre_squelette.py` | le formulaire et la fenêtre à compléter (exercices 1 à 4) |
| `ajout_livre_buggy.py` | version défectueuse, support du diagnostic (exercice 5) |
| `livre.py` | classes du domaine - **fournies, ne pas modifier** |
| `catalogue_persistance.py` | persistance JSON - **fournies, ne pas modifier** |
| `catalogue.json` | catalogue d'exemple |
| `reponses.txt` | gabarit pour la réponse AA3 (ex. 3) et le diagnostic (ex. 5) |

Vous créez en plus `test_diagnostic.py` à l'exercice 5.

## Rendu

Un commit par exercice ; réponses écrites dans `reponses.txt` ; Pull Request
vers le dépôt du cours en fin de travail.
