"""Solution de référence - hiérarchie Livre avec persistance (S18).

Évolution par rapport à la S14 : chaque classe sait désormais se
SÉRIALISER (se transformer en une représentation transportable) et
se RECONSTRUIRE à partir de cette représentation, au format JSON.

La méthode to_dict() produit un dictionnaire compatible JSON, ENRICHI
de proche en proche par super() le long de la hiérarchie, et marqué
d'un champ "type" qui permettra la reconstruction du bon sous-type.
La classmethod from_dict() en est le pendant pour la relecture - tout
comme depuis_chaine_csv() (rappel de la S13) reconstruisait un livre
à partir d'une ligne de texte.

Point de conception (AA3) : la sérialisation est portée par des
MÉTHODES des classes, et non par des fonctions externes. C'est ce
choix qui élimine tout isinstance : to_dict() est dispatché
dynamiquement, et l'enrichissement par super() compose les
contributions de chaque niveau de la hiérarchie sans test de type.

Programmation Orientée Objet - EICPN 2025-2026.
"""


class Livre:
    """Représente un livre du catalogue de la bibliothèque.

    Un Livre est une ENTITÉ largement immuable : son identité métier
    est son ISBN, et ses cinq caractéristiques (titre, auteur, ISBN,
    nombre de pages, année) sont fixées à la construction et ne
    changent plus. Seule la disponibilité change au cours du temps.

    Attributes:
        titre (str): Titre du livre, lecture seule.
        auteur (str): Nom de l'auteur, lecture seule.
        isbn (str): Code ISBN-13 (13 chiffres exactement), lecture seule.
        nb_pages (int): Nombre de pages (strictement positif), lecture seule.
        annee (int): Année de publication (1455 à 2026), lecture seule.
        disponible (bool): État de disponibilité, lecture seule.
            Modifié uniquement par emprunter() et rendre().
    """

    def __init__(self, titre, auteur, isbn, nb_pages, annee):
        """Initialise un Livre en validant toutes les caractéristiques.

        Args:
            titre (str): Titre du livre, non vide.
            auteur (str): Nom de l'auteur, non vide.
            isbn (str): Code ISBN-13, 13 chiffres exactement.
            nb_pages (int): Nombre de pages, strictement positif.
            annee (int): Année de publication, entre 1455 et 2026.

        Raises:
            TypeError: Si nb_pages ou annee n'est pas un int.
            ValueError: Si une valeur ne satisfait pas les contraintes.
        """
        if not isinstance(titre, str) or not titre.strip():
            raise ValueError("Le titre ne peut pas être vide.")
        if not isinstance(auteur, str) or not auteur.strip():
            raise ValueError("L'auteur ne peut pas être vide.")
        if not Livre.isbn_valide(isbn):
            raise ValueError(
                "ISBN invalide : 13 chiffres exactement attendus."
            )
        if not isinstance(nb_pages, int) or isinstance(nb_pages, bool):
            raise TypeError("Le nombre de pages doit être un entier.")
        if nb_pages <= 0:
            raise ValueError(
                "Le nombre de pages doit être strictement positif."
            )
        if not isinstance(annee, int) or isinstance(annee, bool):
            raise TypeError("L'année doit être un entier.")
        if not 1455 <= annee <= 2026:
            raise ValueError(
                "L'année doit être comprise entre 1455 et 2026."
            )

        self._titre = titre
        self._auteur = auteur
        self._isbn = isbn
        self._nb_pages = nb_pages
        self._annee = annee
        self._disponible = True

    # ------------------------------------------------------------------
    # Properties en lecture seule
    # ------------------------------------------------------------------

    @property
    def titre(self):
        """str: Titre du livre (lecture seule)."""
        return self._titre

    @property
    def auteur(self):
        """str: Nom de l'auteur (lecture seule)."""
        return self._auteur

    @property
    def isbn(self):
        """str: Code ISBN-13 du livre (lecture seule)."""
        return self._isbn

    @property
    def nb_pages(self):
        """int: Nombre de pages du livre (lecture seule)."""
        return self._nb_pages

    @property
    def annee(self):
        """int: Année de publication (lecture seule)."""
        return self._annee

    @property
    def disponible(self):
        """bool: État de disponibilité (lecture seule)."""
        return self._disponible

    # ------------------------------------------------------------------
    # Méthode statique
    # ------------------------------------------------------------------

    @staticmethod
    def isbn_valide(chaine):
        """Vérifie qu'une chaîne est un ISBN-13 de forme valide.

        Args:
            chaine (str): Chaîne à vérifier.

        Returns:
            bool: True si la chaîne contient exactement 13 chiffres.
        """
        if not isinstance(chaine, str):
            return False
        if len(chaine) != 13:
            return False
        return chaine.isdigit()

    # ------------------------------------------------------------------
    # Constructeur alternatif (rappel S13)
    # ------------------------------------------------------------------

    @classmethod
    def depuis_chaine_csv(cls, ligne):
        """Crée un Livre à partir d'une ligne CSV.

        Args:
            ligne (str): Ligne au format
                'titre;auteur;isbn;nb_pages;annee'.

        Returns:
            Livre: Un nouveau Livre initialisé avec les valeurs
                extraites.

        Raises:
            ValueError: Si la ligne ne contient pas exactement
                cinq champs séparés par des points-virgules.
        """
        champs = ligne.split(";")
        if len(champs) != 5:
            raise ValueError(
                "La ligne doit contenir exactement 5 champs séparés "
                "par des points-virgules."
            )
        titre, auteur, isbn, nb_pages_txt, annee_txt = champs
        return cls(titre, auteur, isbn, int(nb_pages_txt), int(annee_txt))

    # ------------------------------------------------------------------
    # Sérialisation JSON (cœur S18)
    # ------------------------------------------------------------------

    def to_dict(self):
        """Sérialise le livre en dictionnaire compatible JSON.

        Le champ "type" porte le nom de la classe concrète : c'est le
        discriminateur qui permettra à la reconstruction de choisir le
        bon sous-type. Le champ "disponible" préserve l'état courant,
        que le CSV était incapable de transporter.

        Les sous-classes ENRICHISSENT ce dictionnaire via super() au
        lieu de le réécrire (même geste que super().__str__()).

        Returns:
            dict: Dictionnaire des données du livre, marqué de son type.
        """
        return {
            "type": "Livre",
            "titre": self._titre,
            "auteur": self._auteur,
            "isbn": self._isbn,
            "nb_pages": self._nb_pages,
            "annee": self._annee,
            "disponible": self._disponible,
        }

    @classmethod
    def from_dict(cls, donnees):
        """Reconstruit un livre à partir d'un dictionnaire.

        Pendant de depuis_chaine_csv() pour le format JSON. La
        disponibilité est restaurée via l'API publique (emprunter())
        et non par écriture directe de l'attribut privé : reconstruire
        un objet immuable passe par ses méthodes métier.

        Args:
            donnees (dict): Dictionnaire produit par to_dict().

        Returns:
            Livre: Un livre équivalent à celui qui a été sérialisé.
        """
        livre = cls(
            donnees["titre"],
            donnees["auteur"],
            donnees["isbn"],
            donnees["nb_pages"],
            donnees["annee"],
        )
        Livre._restaurer_disponibilite(livre, donnees)
        return livre

    @staticmethod
    def _restaurer_disponibilite(livre, donnees):
        """Restaure l'état de disponibilité via l'API publique.

        Factorisé ici parce que toutes les sous-classes restaurent la
        disponibilité de la même manière, quelle que soit la signature
        de leur constructeur.

        Args:
            livre (Livre): Livre fraîchement reconstruit (disponible).
            donnees (dict): Dictionnaire source contenant éventuellement
                la clé "disponible".
        """
        if not donnees.get("disponible", True):
            livre.emprunter()

    # ------------------------------------------------------------------
    # Méthodes métier
    # ------------------------------------------------------------------

    def emprunter(self):
        """Marque le livre comme emprunté.

        Raises:
            ValueError: Si le livre est déjà emprunté.
        """
        if not self._disponible:
            raise ValueError("Livre déjà emprunté")
        self._disponible = False

    def rendre(self):
        """Marque le livre comme rendu (à nouveau disponible).

        Raises:
            ValueError: Si le livre est déjà disponible.
        """
        if self._disponible:
            raise ValueError("Livre déjà disponible")
        self._disponible = True

    def taille_estimee(self):
        """Retourne une description lisible de la taille du livre.

        Pour un Livre imprimé, l'unité naturelle est la page.

        Returns:
            str: Description de la forme 'N pages'.
        """
        return f"{self._nb_pages} pages"

    # ------------------------------------------------------------------
    # Représentations
    # ------------------------------------------------------------------

    def __str__(self):
        """Retourne une représentation lisible pour l'utilisateur."""
        etat = "disponible" if self._disponible else "emprunté"
        return (
            f'"{self._titre}" de {self._auteur} ({self._annee}) - '
            f"{self._nb_pages} p. - {etat}"
        )

    def __repr__(self):
        """Retourne une représentation non ambiguë pour le débogage."""
        return (
            f"Livre(titre={self._titre!r}, auteur={self._auteur!r}, "
            f"isbn={self._isbn!r}, nb_pages={self._nb_pages}, "
            f"annee={self._annee})"
        )

    # ------------------------------------------------------------------
    # Méthodes spéciales d'identité
    # ------------------------------------------------------------------

    def __eq__(self, autre):
        """Égalité par ISBN (Livre est une entité)."""
        if not isinstance(autre, Livre):
            return NotImplemented
        return self._isbn == autre._isbn

    def __hash__(self):
        """Hash cohérent avec __eq__ (basé sur l'ISBN)."""
        return hash(self._isbn)


class LivreNumerique(Livre):
    """Représente un livre disponible au format numérique.

    Attributes:
        format_fichier (str): Format du fichier numérique
            (lecture seule). Doit appartenir à FORMATS_AUTORISES.
    """

    FORMATS_AUTORISES = ("PDF", "EPUB", "MOBI")

    def __init__(self, titre, auteur, isbn, nb_pages, annee, format_fichier):
        """Initialise un LivreNumerique en validant tous les attributs.

        Args:
            titre (str): Titre du livre.
            auteur (str): Nom de l'auteur.
            isbn (str): Code ISBN-13.
            nb_pages (int): Nombre de pages.
            annee (int): Année de publication.
            format_fichier (str): Format du fichier, parmi
                "PDF", "EPUB", "MOBI".

        Raises:
            TypeError: Si format_fichier n'est pas une chaîne, ou si
                nb_pages / annee n'est pas un int (via super()).
            ValueError: Si format_fichier n'est pas autorisé, ou si une
                valeur héritée ne satisfait pas ses contraintes.
        """
        super().__init__(titre, auteur, isbn, nb_pages, annee)

        if not isinstance(format_fichier, str):
            raise TypeError("Le format doit être une chaîne.")
        if format_fichier not in LivreNumerique.FORMATS_AUTORISES:
            raise ValueError(
                f"Format invalide. Formats autorisés : "
                f"{LivreNumerique.FORMATS_AUTORISES}."
            )
        self._format_fichier = format_fichier

    @property
    def format_fichier(self):
        """str: Format du fichier numérique (lecture seule)."""
        return self._format_fichier

    @classmethod
    def depuis_chaine_csv(cls, ligne):
        """Crée un LivreNumerique à partir d'une ligne CSV à 6 champs.

        Args:
            ligne (str): Ligne au format
                'titre;auteur;isbn;nb_pages;annee;format_fichier'.

        Returns:
            LivreNumerique: Un nouveau livre numérique initialisé.

        Raises:
            ValueError: Si la ligne ne contient pas exactement six
                champs séparés par des points-virgules.
        """
        champs = ligne.split(";")
        if len(champs) != 6:
            raise ValueError(
                "La ligne doit contenir exactement 6 champs séparés "
                "par des points-virgules."
            )
        titre, auteur, isbn, nb_pages_txt, annee_txt, format_fichier = champs
        return cls(
            titre, auteur, isbn,
            int(nb_pages_txt), int(annee_txt),
            format_fichier,
        )

    def to_dict(self):
        """Enrichit le dictionnaire parent avec le format de fichier.

        On NE réécrit pas le dictionnaire : on récupère celui du parent
        par super().to_dict(), on corrige le discriminateur "type" et
        on y ajoute la seule donnée propre à cette sous-classe.

        Returns:
            dict: Dictionnaire du livre numérique, marqué de son type.
        """
        donnees = super().to_dict()
        donnees["type"] = "LivreNumerique"
        donnees["format_fichier"] = self._format_fichier
        return donnees

    @classmethod
    def from_dict(cls, donnees):
        """Reconstruit un LivreNumerique à partir d'un dictionnaire.

        Args:
            donnees (dict): Dictionnaire produit par to_dict().

        Returns:
            LivreNumerique: Un livre numérique équivalent à l'original.
        """
        livre = cls(
            donnees["titre"],
            donnees["auteur"],
            donnees["isbn"],
            donnees["nb_pages"],
            donnees["annee"],
            donnees["format_fichier"],
        )
        Livre._restaurer_disponibilite(livre, donnees)
        return livre

    def taille_estimee(self):
        """Retourne une description incluant le format de fichier.

        Returns:
            str: Description de la forme 'N pages [FORMAT]'.
        """
        return f"{self._nb_pages} pages [{self._format_fichier}]"

    def __str__(self):
        """Retourne une représentation lisible incluant le format."""
        return f"{super().__str__()} [{self._format_fichier}]"

    def __repr__(self):
        """Retourne une représentation non ambiguë pour le débogage."""
        return (
            f"LivreNumerique(titre={self._titre!r}, "
            f"auteur={self._auteur!r}, isbn={self._isbn!r}, "
            f"nb_pages={self._nb_pages}, annee={self._annee}, "
            f"format_fichier={self._format_fichier!r})"
        )


class LivreAudio(Livre):
    """Représente un livre disponible au format audio.

    Convention sur nb_pages : pour un livre audio, nb_pages désigne le
    nombre de pages du livre imprimé équivalent (information
    éditoriale conservée).

    Attributes:
        duree_minutes (int): Durée totale d'écoute, en minutes
            entières et strictement positives (lecture seule).
    """

    def __init__(self, titre, auteur, isbn, nb_pages, annee, duree_minutes):
        """Initialise un LivreAudio en validant tous les attributs.

        Args:
            titre (str): Titre du livre.
            auteur (str): Nom de l'auteur.
            isbn (str): Code ISBN-13.
            nb_pages (int): Nombre de pages du livre imprimé équivalent.
            annee (int): Année de publication.
            duree_minutes (int): Durée totale d'écoute en minutes,
                strictement positive.

        Raises:
            TypeError: Si duree_minutes n'est pas un int, ou si
                nb_pages / annee n'est pas un int (via super()).
            ValueError: Si duree_minutes n'est pas strictement positive,
                ou si une valeur héritée ne satisfait pas ses contraintes.
        """
        super().__init__(titre, auteur, isbn, nb_pages, annee)

        if not isinstance(duree_minutes, int) or isinstance(duree_minutes, bool):
            raise TypeError("La durée en minutes doit être un entier.")
        if duree_minutes <= 0:
            raise ValueError(
                "La durée en minutes doit être strictement positive."
            )
        self._duree_minutes = duree_minutes

    @property
    def duree_minutes(self):
        """int: Durée totale d'écoute en minutes (lecture seule)."""
        return self._duree_minutes

    @classmethod
    def depuis_chaine_csv(cls, ligne):
        """Crée un LivreAudio à partir d'une ligne CSV à 6 champs.

        Args:
            ligne (str): Ligne au format
                'titre;auteur;isbn;nb_pages;annee;duree_minutes'.

        Returns:
            LivreAudio: Un nouveau livre audio initialisé.

        Raises:
            ValueError: Si la ligne ne contient pas exactement six
                champs séparés par des points-virgules.
        """
        champs = ligne.split(";")
        if len(champs) != 6:
            raise ValueError(
                "La ligne doit contenir exactement 6 champs séparés "
                "par des points-virgules."
            )
        titre, auteur, isbn, nb_pages_txt, annee_txt, duree_txt = champs
        return cls(
            titre, auteur, isbn,
            int(nb_pages_txt), int(annee_txt),
            int(duree_txt),
        )

    def to_dict(self):
        """Enrichit le dictionnaire parent avec la durée d'écoute.

        Returns:
            dict: Dictionnaire du livre audio, marqué de son type.
        """
        donnees = super().to_dict()
        donnees["type"] = "LivreAudio"
        donnees["duree_minutes"] = self._duree_minutes
        return donnees

    @classmethod
    def from_dict(cls, donnees):
        """Reconstruit un LivreAudio à partir d'un dictionnaire.

        Args:
            donnees (dict): Dictionnaire produit par to_dict().

        Returns:
            LivreAudio: Un livre audio équivalent à l'original.
        """
        livre = cls(
            donnees["titre"],
            donnees["auteur"],
            donnees["isbn"],
            donnees["nb_pages"],
            donnees["annee"],
            donnees["duree_minutes"],
        )
        Livre._restaurer_disponibilite(livre, donnees)
        return livre

    def taille_estimee(self):
        """Retourne une description de la durée en heures et minutes.

        Returns:
            str: Description de la forme 'Xh YYmin', ou 'YYmin' si la
                durée est strictement inférieure à une heure.
        """
        heures = self._duree_minutes // 60
        minutes = self._duree_minutes % 60
        if heures == 0:
            return f"{minutes}min"
        return f"{heures}h {minutes:02d}min"

    def __str__(self):
        """Retourne une représentation lisible incluant la durée."""
        return f"{super().__str__()} [{self.taille_estimee()}]"

    def __repr__(self):
        """Retourne une représentation non ambiguë pour le débogage."""
        return (
            f"LivreAudio(titre={self._titre!r}, "
            f"auteur={self._auteur!r}, isbn={self._isbn!r}, "
            f"nb_pages={self._nb_pages}, annee={self._annee}, "
            f"duree_minutes={self._duree_minutes})"
        )


if __name__ == "__main__":
    catalogue = [
        Livre("1984", "Orwell", "9780451524935", 328, 1949),
        LivreNumerique(
            "Le Petit Prince", "Saint-Exupéry",
            "9782070612758", 96, 1943, "EPUB",
        ),
        LivreAudio(
            "L'Étranger", "Camus", "9782070360024", 159, 1942, 195,
        ),
    ]
    for livre in catalogue:
        print(f"{livre.taille_estimee():<20} | {livre.to_dict()['type']}")
