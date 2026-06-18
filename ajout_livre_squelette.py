"""Squelette - ajout d'un livre via une fenêtre modale (atelier complémentaire S19).

Vous complétez ce fichier en suivant la fiche TP, seule source des
spécifications. Les fonctions à écrire lèvent NotImplementedError ; les
emplacements à compléter sont signalés par « À COMPLÉTER ».

Programmation Orientée Objet - EICPN 2025-2026.
"""

import sys

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from catalogue_persistance import (
    charger_catalogue_json,
    sauvegarder_catalogue_json,
)
from livre import Livre, LivreNumerique, LivreAudio


def texte_liste(livre):
    """Retourne le libellé court d'un livre pour la liste."""
    return f"{livre.titre} - {livre.auteur}"


def lire_livre(dialogue):
    """Construit un livre à partir des champs du dialogue.

    Lisez le type sur le QComboBox, les champs communs, et selon le type
    le champ propre (format ou durée). Ne validez rien ici : laissez le
    constructeur lever en cas de saisie incorrecte. Voir la fiche TP.

    Args:
        dialogue (QDialog): Le dialogue dont on lit les sous-widgets.

    Returns:
        Livre: L'instance construite (du sous-type choisi).
    """
    raise NotImplementedError("À implémenter (fiche TP, exercice 2).")


def construire_dialogue_ajout(parent=None):
    """Construit le dialogue d'ajout et connecte ses signaux.

    Le squelette fournit les widgets et leur disposition. À vous d'écrire
    les slots et d'établir les connexions, en suivant la fiche TP.

    Returns:
        QDialog: Le dialogue. Après un exec() accepté, le livre construit
            est accessible par l'attribut livre_cree.
    """
    dialogue = QDialog(parent)
    dialogue.setWindowTitle("Ajouter un livre")
    dialogue.livre_cree = None

    champ_titre = QLineEdit()
    champ_auteur = QLineEdit()
    champ_isbn = QLineEdit()
    champ_isbn.setPlaceholderText("13 chiffres")

    champ_pages = QSpinBox()
    champ_pages.setRange(1, 100000)
    champ_pages.setValue(100)

    champ_annee = QSpinBox()
    champ_annee.setRange(1455, 2026)
    champ_annee.setValue(2020)

    type_choix = QComboBox()
    type_choix.addItems(["Livre", "LivreNumerique", "LivreAudio"])

    champ_format = QComboBox()
    champ_format.addItems(LivreNumerique.FORMATS_AUTORISES)

    champ_duree = QSpinBox()
    champ_duree.setRange(1, 100000)
    champ_duree.setValue(60)
    champ_duree.setSuffix(" min")

    formulaire = QFormLayout()
    formulaire.addRow("Titre", champ_titre)
    formulaire.addRow("Auteur", champ_auteur)
    formulaire.addRow("ISBN", champ_isbn)
    formulaire.addRow("Pages", champ_pages)
    formulaire.addRow("Année", champ_annee)
    formulaire.addRow("Type", type_choix)
    formulaire.addRow("Format", champ_format)
    formulaire.addRow("Durée", champ_duree)

    boutons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Ok
        | QDialogButtonBox.StandardButton.Cancel
    )

    disposition = QVBoxLayout(dialogue)
    disposition.addLayout(formulaire)
    disposition.addWidget(boutons)

    def maj_champ_conditionnel(type_nom):
        """Slot : n'active que le champ propre au type choisi (exercice 1)."""
        raise NotImplementedError("À implémenter (fiche TP, exercice 1).")

    def valider():
        """Slot : construit le livre ; n'accepte que si la saisie est valide.

        Tentez lire_livre ; en cas d'exception, affichez un QMessageBox et
        gardez le dialogue ouvert ; sinon, mémorisez livre_cree et acceptez.
        (fiche TP, exercice 3)
        """
        raise NotImplementedError("À implémenter (fiche TP, exercice 3).")

    # À COMPLÉTER (exercices 1 et 3) : connecter les signaux aux slots.
    # - le changement de type au slot du champ conditionnel ;
    # - le bouton OK au slot de validation ;
    # - le bouton Annuler au rejet du dialogue.

    # À COMPLÉTER : appeler une fois maj_champ_conditionnel pour l'état initial.

    dialogue.champ_titre = champ_titre
    dialogue.champ_auteur = champ_auteur
    dialogue.champ_isbn = champ_isbn
    dialogue.champ_pages = champ_pages
    dialogue.champ_annee = champ_annee
    dialogue.type_choix = type_choix
    dialogue.champ_format = champ_format
    dialogue.champ_duree = champ_duree
    dialogue.boutons = boutons
    return dialogue


def construire_fenetre_principale(catalogue):
    """Fenêtre listant le catalogue avec un bouton d'ajout.

    Le squelette fournit la fenêtre et la liste. À vous d'écrire le slot
    qui ouvre le dialogue et ajoute le livre accepté (fiche TP, exercice 4).
    """
    fenetre = QWidget()
    fenetre.setWindowTitle("Catalogue de la bibliothèque")

    liste = QListWidget()
    for livre in catalogue:
        liste.addItem(texte_liste(livre))

    bouton_ajouter = QPushButton("Ajouter un livre…")

    disposition = QVBoxLayout(fenetre)
    disposition.addWidget(QLabel("Catalogue"))
    disposition.addWidget(liste)
    disposition.addWidget(bouton_ajouter)

    def ouvrir_ajout():
        """Slot : ouvre le dialogue modal, ajoute le livre s'il est accepté."""
        raise NotImplementedError("À implémenter (fiche TP, exercice 4).")

    # À COMPLÉTER (exercice 4) : connecter le bouton au slot d'ouverture.

    fenetre.liste = liste
    fenetre.bouton_ajouter = bouton_ajouter
    return fenetre


def main(chemin="catalogue.json"):
    """Point d'entrée : liste le catalogue, permet d'ajouter, sauve à la fin."""
    application = QApplication(sys.argv)
    catalogue = charger_catalogue_json(chemin)
    fenetre = construire_fenetre_principale(catalogue)
    application.aboutToQuit.connect(
        lambda: sauvegarder_catalogue_json(catalogue, chemin)
    )
    fenetre.resize(360, 420)
    fenetre.show()
    sys.exit(application.exec())


if __name__ == "__main__":
    main()
