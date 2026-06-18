"""Solution de référence - persistance d'un catalogue de livres (S18).

Ce module regroupe les fonctions d'entrée/sortie qui sauvegardent et
rechargent un catalogue (une liste de livres) dans un fichier. Il
s'appuie sur les méthodes de sérialisation portées par les classes
elles-mêmes (to_dict / from_dict).

Répartition des responsabilités (AA3) :

- Les CLASSES savent se transformer en données et se reconstruire.
  C'est leur affaire : elles seules connaissent leurs attributs.
- Les FONCTIONS de ce module orchestrent les fichiers et le format
  (JSON, pickle). Elles ignorent le détail des attributs.

Le domaine (livre_s18_solution) n'importe ni json ni pickle et ne
touche jamais au système de fichiers : la préoccupation de stockage
est tenue à l'écart des objets métier. Cette séparation entre
stockage et domaine est un principe sur lequel le cours reviendra
plus loin (séparation interface/logique).

Le cœur conceptuel de la séance est la RECONSTRUCTION POLYMORPHE :
relire un fichier qui mélange plusieurs types de livres et redonner
à chacun son type exact. C'est le rôle de la fabrique
livre_depuis_dict(), pilotée par un registre.

Programmation Orientée Objet - EICPN 2025-2026.
"""

import json
import pickle

from livre import Livre, LivreNumerique, LivreAudio


# ----------------------------------------------------------------------
# Registre de reconstruction (capstone AA3 : principe ouvert/fermé)
# ----------------------------------------------------------------------
# Le registre associe la valeur du discriminateur "type" à la classe
# correspondante. Ajouter un nouveau type de livre demain ne demandera
# qu'une ligne ici, sans toucher à la fabrique : c'est l'avantage du
# registre sur une cascade de if/elif, qu'il faudrait éditer au cœur de
# sa logique à chaque ajout.
_FABRIQUES = {
    "Livre": Livre,
    "LivreNumerique": LivreNumerique,
    "LivreAudio": LivreAudio,
}


def livre_depuis_dict(donnees):
    """Reconstruit le bon sous-type de livre à partir d'un dictionnaire.

    Lit le champ discriminateur "type", choisit la classe associée
    dans le registre, et délègue la reconstruction à la classmethod
    from_dict() de cette classe.

    Args:
        donnees (dict): Dictionnaire produit par une méthode to_dict().

    Returns:
        Livre: Une instance du sous-type exact décrit par "type".

    Raises:
        ValueError: Si le champ "type" est absent ou inconnu du registre.
    """
    type_livre = donnees.get("type")
    if type_livre not in _FABRIQUES:
        raise ValueError(f"Type de livre inconnu : {type_livre!r}")
    classe = _FABRIQUES[type_livre]
    return classe.from_dict(donnees)


# ----------------------------------------------------------------------
# Persistance JSON (format principal)
# ----------------------------------------------------------------------

def sauvegarder_catalogue_json(livres, chemin):
    """Sauvegarde un catalogue de livres au format JSON.

    Chaque livre est transformé en dictionnaire par sa propre méthode
    to_dict() (dispatch polymorphe, sans aucun test de type). La liste
    de dictionnaires est ensuite écrite en JSON lisible.

    Args:
        livres (list[Livre]): Catalogue à sauvegarder, éventuellement
            hétérogène (Livre, LivreNumerique, LivreAudio mêlés).
        chemin (str): Chemin du fichier de destination.
    """
    donnees = [livre.to_dict() for livre in livres]
    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, ensure_ascii=False, indent=2)


def charger_catalogue_json(chemin):
    """Recharge un catalogue de livres depuis un fichier JSON.

    Chaque dictionnaire est confié à la fabrique livre_depuis_dict(),
    qui restaure le type exact d'origine. Un catalogue mélangé est
    donc rechargé à l'identique, type et disponibilité compris.

    Args:
        chemin (str): Chemin du fichier JSON à relire.

    Returns:
        list[Livre]: Le catalogue reconstruit, chaque livre étant du
            type concret qu'il avait avant la sauvegarde.
    """
    with open(chemin, "r", encoding="utf-8") as fichier:
        donnees = json.load(fichier)
    return [livre_depuis_dict(entree) for entree in donnees]


# ----------------------------------------------------------------------
# Persistance pickle (mention - à utiliser avec discernement)
# ----------------------------------------------------------------------

def sauvegarder_catalogue_pickle(livres, chemin):
    """Sauvegarde un catalogue avec pickle (démonstration).

    pickle sérialise n'importe quel objet Python sans qu'on ait à
    écrire to_dict(), type et disponibilité compris. Cette commodité a
    un coût, qui fait préférer JSON pour un catalogue destiné à durer,
    à être partagé ou inspecté :

    - le format est binaire, donc opaque et non éditable à la main ;
    - il est lié à la définition des classes : renommer ou déplacer
      une classe peut rendre un ancien fichier illisible ;
    - charger un pickle issu d'une source non fiable est dangereux,
      car la désérialisation peut exécuter du code arbitraire.

    Args:
        livres (list[Livre]): Catalogue à sauvegarder.
        chemin (str): Chemin du fichier binaire de destination.
    """
    with open(chemin, "wb") as fichier:
        pickle.dump(livres, fichier)


def charger_catalogue_pickle(chemin):
    """Recharge un catalogue sauvegardé avec pickle.

    À n'utiliser que sur des fichiers dont l'origine est sûre (voir la
    mise en garde de sauvegarder_catalogue_pickle).

    Args:
        chemin (str): Chemin du fichier binaire à relire.

    Returns:
        list[Livre]: Le catalogue reconstruit.
    """
    with open(chemin, "rb") as fichier:
        return pickle.load(fichier)


if __name__ == "__main__":
    import os
    import tempfile

    catalogue = [
        Livre("1984", "Orwell", "9780451524935", 328, 1949),
        LivreNumerique(
            "Le Petit Prince", "Saint-Exupéry",
            "9782070612758", 96, 1943, "EPUB",
        ),
        LivreAudio("L'Étranger", "Camus", "9782070360024", 159, 1942, 195),
    ]
    catalogue[2].emprunter()  # un livre indisponible, pour tester l'état

    dossier = tempfile.mkdtemp()
    chemin_json = os.path.join(dossier, "catalogue.json")

    sauvegarder_catalogue_json(catalogue, chemin_json)
    recharge = charger_catalogue_json(chemin_json)

    print("Catalogue rechargé depuis JSON :")
    for livre in recharge:
        print(
            f"  {type(livre).__name__:<15} "
            f"{livre.taille_estimee():<18} "
            f"{'disponible' if livre.disponible else 'emprunté'}"
        )
