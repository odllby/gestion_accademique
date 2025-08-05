# Fichier: code/models/gestionnaire.py

import csv
import pandas as pd
import psycopg2
from ..database.db_manager import PostgreSQLManager
from .utilisateurs import Etudiant, Enseignant
from .academie import Cours, Note

class GestionnaireAcademique:
    """
    Gère toutes les opérations académiques. Les données sont chargées
    depuis la base de données à la demande.
    """
    def __init__(self, dbname, user, password, host):
        self.db = PostgreSQLManager(dbname, user, password, host)
        print("Gestionnaire Académique initialisé.")

    # --- MÉTHODES D'AJOUT ---
    def ajouter_etudiant(self, etudiant: Etudiant):
        conn = self.db.connecter()
        if not conn: return
        try:
            with conn.cursor() as cursor:
                requete_utilisateur = "INSERT INTO Utilisateur (nom, prenom, mot_de_passe, type_utilisateur) VALUES (%s, %s, %s, 'etudiant') RETURNING id;"
                cursor.execute(requete_utilisateur, (etudiant.nom, etudiant.prenom, etudiant.mot_de_passe))
                etudiant.id = cursor.fetchone()[0]
                
                requete_etudiant = "INSERT INTO Etudiant (id, matricule, niveau) VALUES (%s, %s, %s);"
                cursor.execute(requete_etudiant, (etudiant.id, etudiant.matricule, etudiant.niveau))
                conn.commit()
                print(f"L'étudiant {etudiant.nom} {etudiant.prenom} a été ajouté.")
        except psycopg2.Error as e:
            conn.rollback()
            print(f"Erreur lors de l'ajout de l'étudiant: {e}")
        finally:
            self.db.deconnecter()

    def ajouter_enseignant(self, enseignant: Enseignant):
        conn = self.db.connecter()
        if not conn: return
        try:
            with conn.cursor() as cursor:
                requete_utilisateur = "INSERT INTO Utilisateur (nom, prenom, mot_de_passe, type_utilisateur) VALUES (%s, %s, %s, 'enseignant') RETURNING id;"
                cursor.execute(requete_utilisateur, (enseignant.nom, enseignant.prenom, enseignant.mot_de_passe))
                enseignant.id = cursor.fetchone()[0]
                
                requete_enseignant = "INSERT INTO Enseignant (id, departement) VALUES (%s, %s);"
                cursor.execute(requete_enseignant, (enseignant.id, enseignant.departement))
                conn.commit()
                print(f"L'enseignant {enseignant.nom} {enseignant.prenom} a été ajouté.")
        except psycopg2.Error as e:
            conn.rollback()
            print(f"Erreur lors de l'ajout de l'enseignant: {e}")
        finally:
            self.db.deconnecter()

    def ajouter_cours(self, cours: Cours):
        conn = self.db.connecter()
        if not conn: return
        try:
            with conn.cursor() as cursor:
                requete = "INSERT INTO Cours (nom, code, enseignant_id) VALUES (%s, %s, %s) RETURNING id;"
                cursor.execute(requete, (cours.nom, cours.code, cours.enseignant.id))
                cours.id = cursor.fetchone()[0]
                conn.commit()
                print(f"Le cours '{cours.nom}' a été ajouté.")
        except psycopg2.Error as e:
            conn.rollback()
            print(f"Erreur lors de l'ajout du cours: {e}")
        finally:
            self.db.deconnecter()

    def ajouter_note(self, note: Note):
        conn = self.db.connecter()
        if not conn: return
        try:
            with conn.cursor() as cursor:
                requete = "INSERT INTO Note (valeur, coefficient, session, etudiant_id, cours_id) VALUES (%s, %s, %s, %s, %s) RETURNING id;"
                cursor.execute(requete, (note.valeur, note.coefficient, note.session, note.etudiant.id, note.cours.id))
                note.id = cursor.fetchone()[0]
                conn.commit()
                print(f"Une note de {note.valeur} a été ajoutée pour {note.etudiant.nom} dans le cours '{note.cours.nom}'.")
        except psycopg2.Error as e:
            conn.rollback()
            print(f"Erreur lors de l'ajout de la note: {e}")
        finally:
            self.db.deconnecter()

    # --- MÉTHODES DE CHARGEMENT À LA DEMANDE (Lazy Loading) ---

    def charger_etudiants(self):
        requete = "SELECT u.id, u.nom, u.prenom, u.mot_de_passe, e.matricule, e.niveau FROM Utilisateur u JOIN Etudiant e ON u.id = e.id;"
        resultats = self.db.executer_requete(requete)
        etudiants = []
        if resultats:
            for row in resultats:
                etudiant = Etudiant(nom=row[1], prenom=row[2], mot_de_passe=row[3], matricule=row[4], niveau=row[5], id=row[0])
                etudiants.append(etudiant)
        return etudiants

    def charger_enseignants(self):
        requete = "SELECT u.id, u.nom, u.prenom, u.mot_de_passe, e.departement FROM Utilisateur u JOIN Enseignant e ON u.id = e.id;"
        resultats = self.db.executer_requete(requete)
        enseignants = []
        if resultats:
            for row in resultats:
                enseignant = Enseignant(nom=row[1], prenom=row[2], mot_de_passe=row[3], departement=row[4], id=row[0])
                enseignants.append(enseignant)
        return enseignants

    def charger_cours(self):
        enseignants_list = self.charger_enseignants()
        requete = "SELECT c.id, c.nom, c.code, c.enseignant_id FROM Cours c;"
        resultats = self.db.executer_requete(requete)
        cours_list = []
        if resultats:
            for row in resultats:
                enseignant_associe = next((e for e in enseignants_list if e.id == row[3]), None)
                cours = Cours(nom=row[1], code=row[2], enseignant=enseignant_associe, id=row[0])
                cours_list.append(cours)
        return cours_list

    def charger_notes_pour_etudiant(self, etudiant_id):
        requete = "SELECT id, valeur, coefficient, session, etudiant_id, cours_id FROM Note WHERE etudiant_id = %s;"
        resultats = self.db.executer_requete(requete, (etudiant_id,))
        notes = []
        if resultats:
            etudiant = self.trouver_etudiant_par_id(etudiant_id)
            cours_list = self.charger_cours()
            for row in resultats:
                cours_associe = next((c for c in cours_list if c.id == row[5]), None)
                note = Note(valeur=row[1], coefficient=row[2], session=row[3], etudiant=etudiant, cours=cours_associe, id=row[0])
                notes.append(note)
        return notes

    def charger_toutes_les_notes(self):
        """ Charge toutes les notes de la base de données. """
        requete = "SELECT id, valeur, coefficient, session, etudiant_id, cours_id FROM Note;"
        resultats = self.db.executer_requete(requete)
        notes = []
        if not resultats:
            return notes
        
        etudiants_data = {e.id: e for e in self.charger_etudiants()}
        cours_data = {c.id: c for c in self.charger_cours()}
        
        for row in resultats:
            note_id, valeur, coefficient, session, etudiant_id, cours_id = row
            etudiant = etudiants_data.get(etudiant_id)
            cours = cours_data.get(cours_id)
            if etudiant and cours:
                note = Note(valeur, coefficient, session, etudiant, cours, id=note_id)
                notes.append(note)
        return notes


    # --- MÉTHODES DE RECHERCHE ---
    def trouver_etudiant_par_matricule(self, matricule):
        requete = "SELECT u.id, u.nom, u.prenom, u.mot_de_passe, e.matricule, e.niveau FROM Utilisateur u JOIN Etudiant e ON u.id = e.id WHERE e.matricule = %s;"
        resultat = self.db.executer_requete(requete, (matricule,), fetch_one=True)
        if resultat:
            return Etudiant(nom=resultat[1], prenom=resultat[2], mot_de_passe=resultat[3], matricule=resultat[4], niveau=resultat[5], id=resultat[0])
        return None

    def trouver_etudiant_par_id(self, etudiant_id):
        requete = "SELECT u.id, u.nom, u.prenom, u.mot_de_passe, e.matricule, e.niveau FROM Utilisateur u JOIN Etudiant e ON u.id = e.id WHERE u.id = %s;"
        resultat = self.db.executer_requete(requete, (etudiant_id,), fetch_one=True)
        if resultat:
            return Etudiant(nom=resultat[1], prenom=resultat[2], mot_de_passe=resultat[3], matricule=resultat[4], niveau=resultat[5], id=resultat[0])
        return None

    def trouver_cours_par_code(self, code):
        requete = "SELECT id, nom, code, enseignant_id FROM Cours WHERE code = %s;"
        resultat = self.db.executer_requete(requete, (code,), fetch_one=True)
        if resultat:
            enseignant = self.trouver_enseignant_par_id(resultat[3])
            return Cours(nom=resultat[1], code=resultat[2], enseignant=enseignant, id=resultat[0])
        return None

    def trouver_enseignant_par_id(self, enseignant_id):
        requete = "SELECT u.id, u.nom, u.prenom, u.mot_de_passe, e.departement FROM Utilisateur u JOIN Enseignant e ON u.id = e.id WHERE u.id = %s;"
        resultat = self.db.executer_requete(requete, (enseignant_id,), fetch_one=True)
        if resultat:
            return Enseignant(nom=resultat[1], prenom=resultat[2], mot_de_passe=resultat[3], departement=resultat[4], id=resultat[0])
        return None

    # --- MÉTHODE DE CALCUL ---
    def calculer_moyenne_generale_etudiant(self, matricule):
        etudiant = self.trouver_etudiant_par_matricule(matricule)
        if etudiant:
            notes_etudiant = self.charger_notes_pour_etudiant(etudiant.id)
            if not notes_etudiant:
                return 0.0
            
            total_points = sum(note.valeur * note.coefficient for note in notes_etudiant)
            total_coefficients = sum(note.coefficient for note in notes_etudiant)
            
            return total_points / total_coefficients if total_coefficients > 0 else 0.0
        return None

    # --- MÉTHODES D'IMPORT/EXPORT ---
    def exporter_etudiants_csv(self, nom_fichier="etudiants.csv"):
        etudiants = self.charger_etudiants()
        with open(nom_fichier, 'w', newline='', encoding='utf-8') as fichier_csv:
            writer = csv.writer(fichier_csv)
            writer.writerow(['ID', 'Nom', 'Prénom', 'Matricule', 'Niveau'])
            for etudiant in etudiants:
                writer.writerow([etudiant.id, etudiant.nom, etudiant.prenom, etudiant.matricule, etudiant.niveau])
        print(f"Les données des étudiants ont été exportées dans {nom_fichier}")

    def exporter_notes_csv(self, nom_fichier="notes.csv"):
        requete = "SELECT id, valeur, coefficient, session, etudiant_id, cours_id FROM Note;"
        resultats = self.db.executer_requete(requete)
        
        if not resultats:
            print("Aucune note à exporter.")
            return

        etudiants_data = {e.id: e for e in self.charger_etudiants()}
        cours_data = {c.id: c for c in self.charger_cours()}
            
        with open(nom_fichier, 'w', newline='', encoding='utf-8') as fichier_csv:
            writer = csv.writer(fichier_csv)
            writer.writerow(['ID', 'Valeur', 'Coefficient', 'Session', 'Matricule Etudiant', 'Nom Cours'])
            for row in resultats:
                note_id, valeur, coefficient, session, etudiant_id, cours_id = row
                etudiant = etudiants_data.get(etudiant_id)
                cours = cours_data.get(cours_id)
                
                matricule = etudiant.matricule if etudiant else "N/A"
                nom_cours = cours.nom if cours else "N/A"
                
                writer.writerow([note_id, valeur, coefficient, session, matricule, nom_cours])
        print(f"Les données des notes ont été exportées dans {nom_fichier}")


    def exporter_notes_excel(self, nom_fichier="notes.xlsx"):
        requete = "SELECT id, valeur, coefficient, session, etudiant_id, cours_id FROM Note;"
        resultats = self.db.executer_requete(requete)
        
        if not resultats:
            print("Aucune note à exporter.")
            return

        etudiants_data = {e.id: e for e in self.charger_etudiants()}
        cours_data = {c.id: c for c in self.charger_cours()}
        
        data = {
            'ID': [], 'Valeur': [], 'Coefficient': [], 'Session': [],
            'Matricule Étudiant': [], 'Nom Cours': []
        }

        for row in resultats:
            note_id, valeur, coefficient, session, etudiant_id, cours_id = row
            etudiant = etudiants_data.get(etudiant_id)
            cours = cours_data.get(cours_id)
            
            data['ID'].append(note_id)
            data['Valeur'].append(valeur)
            data['Coefficient'].append(coefficient)
            data['Session'].append(session)
            data['Matricule Étudiant'].append(etudiant.matricule if etudiant else "N/A")
            data['Nom Cours'].append(cours.nom if cours else "N/A")

        df = pd.DataFrame(data)
        df.to_excel(nom_fichier, index=False)
        print(f"Les données des notes ont été exportées dans {nom_fichier}")

    def deconnecter(self):
        self.db.deconnecter()