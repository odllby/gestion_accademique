# Fichier: code/models/academie.py

class Cours:
    """
    Représente un cours académique.
    """
    def __init__(self, nom, code, enseignant, id=None):
        self.id = id
        self.nom = nom
        self.code = code
        self.enseignant = enseignant # Instance de la classe Enseignant

    def __str__(self):
        return f"Cours - ID: {self.id}, Nom: {self.nom}, Code: {self.code}, Enseignant: {self.enseignant.nom if self.enseignant else 'N/A'}"

class Note:
    """
    Représente une note obtenue par un étudiant dans un cours.
    """
    def __init__(self, valeur, coefficient, session, etudiant, cours, id=None):
        self.id = id
        self.valeur = valeur
        self.coefficient = coefficient
        self.session = session
        self.etudiant = etudiant # Instance de la classe Etudiant
        self.cours = cours # Instance de la classe Cours

    def __str__(self):
        return f"Note - ID: {self.id}, Valeur: {self.valeur}, Étudiant: {self.etudiant.nom}, Cours: {self.cours.nom}"