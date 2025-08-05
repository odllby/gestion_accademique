# Fichier: code/models/utilisateurs.py

class Utilisateur:
    """
    Classe de base pour les utilisateurs du système.
    """
    def __init__(self, nom, prenom, mot_de_passe, id=None):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.mot_de_passe = mot_de_passe

    def __str__(self):
        return f"ID: {self.id}, Nom: {self.nom}, Prénom: {self.prenom}"

class Etudiant(Utilisateur):
    """
    Hérite de la classe Utilisateur.
    """
    def __init__(self, nom, prenom, mot_de_passe, matricule, niveau, id=None):
        super().__init__(nom, prenom, mot_de_passe, id)
        self.matricule = matricule
        self.niveau = niveau

    def __str__(self):
        return f"Etudiant - ID: {self.id}, Nom: {self.nom}, Prénom: {self.prenom}, Matricule: {self.matricule}, Niveau: {self.niveau}"

class Enseignant(Utilisateur):
    """
    Hérite de la classe Utilisateur.
    """
    def __init__(self, nom, prenom, mot_de_passe, departement, id=None):
        super().__init__(nom, prenom, mot_de_passe, id)
        self.departement = departement

    def __str__(self):
        return f"Enseignant - ID: {self.id}, Nom: {self.nom}, Prénom: {self.prenom}, Département: {self.departement}"