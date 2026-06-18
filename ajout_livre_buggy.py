"""Dialogue d'ajout - version DÉLIBÉRÉMENT défectueuse (atelier complémentaire S19).

Le dialogue s'ouvre, le formulaire fonctionne, le bouton OK valide et
ferme. Mais quelque chose cloche : quel que soit le type choisi dans la
liste déroulante, le livre ajouté n'est pas du sous-type attendu. À vous
de diagnostiquer.

Lancement :

    QT_QPA_PLATFORM=offscreen python ajout_livre_buggy.py

Programmation Orientée Objet - EICPN 2025-2026.
"""

import sys

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QSpinBox,
    QVBoxLayout,
)

from livre import Livre, LivreNumerique, LivreAudio


def construire_dialogue_ajout(parent=None):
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

    type_retenu = type_choix.currentText()

    def maj_champ_conditionnel(type_nom):
        champ_format.setEnabled(type_nom == "LivreNumerique")
        champ_duree.setEnabled(type_nom == "LivreAudio")

    def valider():
        titre = champ_titre.text().strip()
        auteur = champ_auteur.text().strip()
        isbn = champ_isbn.text().strip()
        nb_pages = champ_pages.value()
        annee = champ_annee.value()
        try:
            if type_retenu == "LivreNumerique":
                livre = LivreNumerique(titre, auteur, isbn, nb_pages,
                                       annee, champ_format.currentText())
            elif type_retenu == "LivreAudio":
                livre = LivreAudio(titre, auteur, isbn, nb_pages,
                                   annee, champ_duree.value())
            else:
                livre = Livre(titre, auteur, isbn, nb_pages, annee)
        except (ValueError, TypeError) as erreur:
            QMessageBox.warning(dialogue, "Saisie invalide", str(erreur))
            return
        dialogue.livre_cree = livre
        dialogue.accept()

    type_choix.currentTextChanged.connect(maj_champ_conditionnel)
    boutons.accepted.connect(valider)
    boutons.rejected.connect(dialogue.reject)

    maj_champ_conditionnel(type_choix.currentText())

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


def main():
    application = QApplication(sys.argv)
    dialogue = construire_dialogue_ajout()
    if dialogue.exec() == QDialog.DialogCode.Accepted:
        livre = dialogue.livre_cree
        print(f"Ajouté : {type(livre).__name__} - {livre.titre}")
    sys.exit(0)


if __name__ == "__main__":
    main()
