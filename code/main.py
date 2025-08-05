# Fichier: code/main.py

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import csv

from code.models.gestionnaire import GestionnaireAcademique
from code.models.utilisateurs import Etudiant, Enseignant
from code.models.academie import Cours, Note

class App(tk.Tk):
    """
    Classe principale de l'application avec interface graphique.
    """
    def __init__(self):
        super().__init__()
        self.title("Logiciel de Gestion Académique")
        self.geometry("1000x800")
        self.configure(bg="#f0f0f0")

        # Configuration de la base de données - À MODIFIER
        DB_NAME = "gestion_notes_db"
        DB_USER = "votre_utilisateur_postgres" # À Remplacer
        DB_PASSWORD = "votre_mot_de_passe" # À Remplacer
        DB_HOST = "localhost"
        
        try:
            self.gestionnaire = GestionnaireAcademique(DB_NAME, DB_USER, DB_PASSWORD, DB_HOST)
            self.create_widgets()
            self.protocol("WM_DELETE_WINDOW", self.on_closing)
            self.refresh_all_data()
        except Exception as e:
            messagebox.showerror("Erreur de Connexion", f"Erreur fatale lors de l'initialisation : {e}")
            self.destroy()

    def refresh_all_data(self):
        self.populate_etudiants_treeview()
        self.populate_enseignants_treeview()
        self.populate_cours_treeview()
        self.populate_notes_treeview()
        self.populate_comboboxes()

    def create_widgets(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)
        
        self.user_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.user_frame, text="Utilisateurs")
        self.setup_user_tab()

        self.cours_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.cours_frame, text="Cours")
        self.setup_cours_tab()
        
        self.notes_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.notes_frame, text="Notes")
        self.setup_notes_tab()
        
        self.moyenne_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.moyenne_frame, text="Moyennes")
        self.setup_moyenne_tab()

    # --- MÉTHODES DE L'ONGLET UTILISATEURS ---
    def setup_user_tab(self):
        add_etudiant_frame = ttk.LabelFrame(self.user_frame, text="Ajouter un étudiant")
        add_etudiant_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(add_etudiant_frame, text="Nom:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.nom_etudiant_entry = ttk.Entry(add_etudiant_frame)
        self.nom_etudiant_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_etudiant_frame, text="Prénom:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.prenom_etudiant_entry = ttk.Entry(add_etudiant_frame)
        self.prenom_etudiant_entry.grid(row=1, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_etudiant_frame, text="Matricule:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.matricule_etudiant_entry = ttk.Entry(add_etudiant_frame)
        self.matricule_etudiant_entry.grid(row=2, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_etudiant_frame, text="Niveau:").grid(row=3, column=0, padx=5, pady=2, sticky="w")
        self.niveau_etudiant_entry = ttk.Entry(add_etudiant_frame)
        self.niveau_etudiant_entry.grid(row=3, column=1, padx=5, pady=2, sticky="ew")

        ttk.Button(add_etudiant_frame, text="Ajouter Étudiant", command=self.add_etudiant).grid(row=4, column=1, padx=5, pady=5, sticky="e")
        add_etudiant_frame.columnconfigure(1, weight=1)

        add_enseignant_frame = ttk.LabelFrame(self.user_frame, text="Ajouter un enseignant")
        add_enseignant_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(add_enseignant_frame, text="Nom:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.nom_enseignant_entry = ttk.Entry(add_enseignant_frame)
        self.nom_enseignant_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_enseignant_frame, text="Prénom:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.prenom_enseignant_entry = ttk.Entry(add_enseignant_frame)
        self.prenom_enseignant_entry.grid(row=1, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_enseignant_frame, text="Département:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.departement_enseignant_entry = ttk.Entry(add_enseignant_frame)
        self.departement_enseignant_entry.grid(row=2, column=1, padx=5, pady=2, sticky="ew")
        
        ttk.Button(add_enseignant_frame, text="Ajouter Enseignant", command=self.add_enseignant).grid(row=3, column=1, padx=5, pady=5, sticky="e")
        add_enseignant_frame.columnconfigure(1, weight=1)

        export_user_frame = ttk.LabelFrame(self.user_frame, text="Exporter les données utilisateurs")
        export_user_frame.pack(fill="x", padx=5, pady=5)
        ttk.Button(export_user_frame, text="Exporter Étudiants (CSV)", command=self.export_etudiants_csv).pack(side="left", padx=5)

        self.etudiants_tree = ttk.Treeview(self.user_frame, columns=("ID", "Nom", "Prénom", "Matricule", "Niveau"), show="headings")
        self.etudiants_tree.heading("ID", text="ID")
        self.etudiants_tree.heading("Nom", text="Nom")
        self.etudiants_tree.heading("Prénom", text="Prénom")
        self.etudiants_tree.heading("Matricule", text="Matricule")
        self.etudiants_tree.heading("Niveau", text="Niveau")
        self.etudiants_tree.pack(fill="both", expand=True, padx=5, pady=5)

        self.enseignants_tree = ttk.Treeview(self.user_frame, columns=("ID", "Nom", "Prénom", "Département"), show="headings")
        self.enseignants_tree.heading("ID", text="ID")
        self.enseignants_tree.heading("Nom", text="Nom")
        self.enseignants_tree.heading("Prénom", text="Prénom")
        self.enseignants_tree.heading("Département", text="Département")
        self.enseignants_tree.pack(fill="both", expand=True, padx=5, pady=5)
    
    def add_etudiant(self):
        nom = self.nom_etudiant_entry.get()
        prenom = self.prenom_etudiant_entry.get()
        matricule = self.matricule_etudiant_entry.get()
        niveau = self.niveau_etudiant_entry.get()
        mot_de_passe = "password_defaut"
        
        if nom and prenom and matricule and niveau:
            etudiant = Etudiant(nom, prenom, mot_de_passe, matricule, niveau)
            self.gestionnaire.ajouter_etudiant(etudiant)
            messagebox.showinfo("Succès", f"L'étudiant {nom} {prenom} a été ajouté.")
            self.clear_etudiant_entries()
            self.refresh_all_data()
        else:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs de l'étudiant.")

    def add_enseignant(self):
        nom = self.nom_enseignant_entry.get()
        prenom = self.prenom_enseignant_entry.get()
        departement = self.departement_enseignant_entry.get()
        mot_de_passe = "password_defaut"
        
        if nom and prenom and departement:
            enseignant = Enseignant(nom, prenom, mot_de_passe, departement)
            self.gestionnaire.ajouter_enseignant(enseignant)
            messagebox.showinfo("Succès", f"L'enseignant {nom} {prenom} a été ajouté.")
            self.clear_enseignant_entries()
            self.refresh_all_data()
        else:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs de l'enseignant.")

    def clear_etudiant_entries(self):
        self.nom_etudiant_entry.delete(0, tk.END)
        self.prenom_etudiant_entry.delete(0, tk.END)
        self.matricule_etudiant_entry.delete(0, tk.END)
        self.niveau_etudiant_entry.delete(0, tk.END)

    def clear_enseignant_entries(self):
        self.nom_enseignant_entry.delete(0, tk.END)
        self.prenom_enseignant_entry.delete(0, tk.END)
        self.departement_enseignant_entry.delete(0, tk.END)

    def populate_etudiants_treeview(self):
        for row in self.etudiants_tree.get_children():
            self.etudiants_tree.delete(row)
        etudiants = self.gestionnaire.charger_etudiants()
        for etudiant in etudiants:
            self.etudiants_tree.insert("", "end", values=(etudiant.id, etudiant.nom, etudiant.prenom, etudiant.matricule, etudiant.niveau))

    def populate_enseignants_treeview(self):
        for row in self.enseignants_tree.get_children():
            self.enseignants_tree.delete(row)
        enseignants = self.gestionnaire.charger_enseignants()
        for enseignant in enseignants:
            self.enseignants_tree.insert("", "end", values=(enseignant.id, enseignant.nom, enseignant.prenom, enseignant.departement))
            
    def export_etudiants_csv(self):
        try:
            filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if filename:
                self.gestionnaire.exporter_etudiants_csv(filename)
                messagebox.showinfo("Succès", "Les données ont été exportées avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec de l'exportation : {e}")

    # --- MÉTHODES DE L'ONGLET COURS ---
    def setup_cours_tab(self):
        add_cours_frame = ttk.LabelFrame(self.cours_frame, text="Ajouter un cours")
        add_cours_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(add_cours_frame, text="Nom:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.nom_cours_entry = ttk.Entry(add_cours_frame)
        self.nom_cours_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_cours_frame, text="Code:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.code_cours_entry = ttk.Entry(add_cours_frame)
        self.code_cours_entry.grid(row=1, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_cours_frame, text="Enseignant:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.enseignant_cours_combo = ttk.Combobox(add_cours_frame, state="readonly")
        self.enseignant_cours_combo.grid(row=2, column=1, padx=5, pady=2, sticky="ew")
        
        ttk.Button(add_cours_frame, text="Ajouter Cours", command=self.add_cours).grid(row=3, column=1, padx=5, pady=5, sticky="e")
        add_cours_frame.columnconfigure(1, weight=1)
        
        export_cours_frame = ttk.LabelFrame(self.cours_frame, text="Exporter les données cours")
        export_cours_frame.pack(fill="x", padx=5, pady=5)
        ttk.Button(export_cours_frame, text="Exporter Cours (CSV)", command=self.export_cours_csv).pack(side="left", padx=5)

        self.cours_tree = ttk.Treeview(self.cours_frame, columns=("ID", "Nom", "Code", "Enseignant"), show="headings")
        self.cours_tree.heading("ID", text="ID")
        self.cours_tree.heading("Nom", text="Nom")
        self.cours_tree.heading("Code", text="Code")
        self.cours_tree.heading("Enseignant", text="Enseignant")
        self.cours_tree.pack(fill="both", expand=True, padx=5, pady=5)

    def add_cours(self):
        nom = self.nom_cours_entry.get()
        code = self.code_cours_entry.get()
        enseignant_combo_value = self.enseignant_cours_combo.get()

        if nom and code and enseignant_combo_value:
            enseignant_id = int(enseignant_combo_value.split(" - ")[0])
            enseignant = self.gestionnaire.trouver_enseignant_par_id(enseignant_id)
            if enseignant:
                cours = Cours(nom, code, enseignant)
                self.gestionnaire.ajouter_cours(cours)
                messagebox.showinfo("Succès", f"Le cours '{nom}' a été ajouté.")
                self.clear_cours_entries()
                self.refresh_all_data()
            else:
                messagebox.showerror("Erreur", "Enseignant non trouvé.")
        else:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")

    def clear_cours_entries(self):
        self.nom_cours_entry.delete(0, tk.END)
        self.code_cours_entry.delete(0, tk.END)
        self.enseignant_cours_combo.set('')

    def populate_cours_treeview(self):
        for row in self.cours_tree.get_children():
            self.cours_tree.delete(row)
        cours_list = self.gestionnaire.charger_cours()
        for cours in cours_list:
            enseignant_nom = f"{cours.enseignant.prenom} {cours.enseignant.nom}" if cours.enseignant else "N/A"
            self.cours_tree.insert("", "end", values=(cours.id, cours.nom, cours.code, enseignant_nom))
            
    def export_cours_csv(self):
        try:
            filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if filename:
                # La méthode exporter_cours_csv n'existe pas encore. Il faut la créer dans gestionnaire.py
                # Pour le moment, cette fonction ne fera rien ou génèrera une erreur si elle est appelée.
                # Vous pouvez l'implémenter de manière similaire à exporter_etudiants_csv.
                messagebox.showwarning("Fonctionnalité manquante", "La fonction d'exportation des cours n'est pas encore implémentée.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec de l'exportation : {e}")

    # --- MÉTHODES DE L'ONGLET NOTES ---
    def setup_notes_tab(self):
        add_note_frame = ttk.LabelFrame(self.notes_frame, text="Ajouter une note")
        add_note_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(add_note_frame, text="Étudiant:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.etudiant_note_combo = ttk.Combobox(add_note_frame, state="readonly")
        self.etudiant_note_combo.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_note_frame, text="Cours:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.cours_note_combo = ttk.Combobox(add_note_frame, state="readonly")
        self.cours_note_combo.grid(row=1, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_note_frame, text="Valeur:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.valeur_note_entry = ttk.Entry(add_note_frame)
        self.valeur_note_entry.grid(row=2, column=1, padx=5, pady=2, sticky="ew")
        
        ttk.Label(add_note_frame, text="Coefficient:").grid(row=3, column=0, padx=5, pady=2, sticky="w")
        self.coefficient_note_entry = ttk.Entry(add_note_frame)
        self.coefficient_note_entry.grid(row=3, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(add_note_frame, text="Session:").grid(row=4, column=0, padx=5, pady=2, sticky="w")
        self.session_note_entry = ttk.Entry(add_note_frame)
        self.session_note_entry.grid(row=4, column=1, padx=5, pady=2, sticky="ew")

        ttk.Button(add_note_frame, text="Ajouter Note", command=self.add_note).grid(row=5, column=1, padx=5, pady=5, sticky="e")
        add_note_frame.columnconfigure(1, weight=1)

        export_notes_frame = ttk.LabelFrame(self.notes_frame, text="Exporter les notes")
        export_notes_frame.pack(fill="x", padx=5, pady=5)
        ttk.Button(export_notes_frame, text="Exporter Notes (CSV)", command=self.export_notes_csv).pack(side="left", padx=5)
        ttk.Button(export_notes_frame, text="Exporter Notes (Excel)", command=self.export_notes_excel).pack(side="left", padx=5)

        self.notes_tree = ttk.Treeview(self.notes_frame, columns=("ID", "Étudiant", "Cours", "Valeur", "Coefficient", "Session"), show="headings")
        self.notes_tree.heading("ID", text="ID")
        self.notes_tree.heading("Étudiant", text="Étudiant")
        self.notes_tree.heading("Cours", text="Cours")
        self.notes_tree.heading("Valeur", text="Valeur")
        self.notes_tree.heading("Coefficient", text="Coefficient")
        self.notes_tree.heading("Session", text="Session")
        self.notes_tree.pack(fill="both", expand=True, padx=5, pady=5)
        
    def add_note(self):
        etudiant_combo_value = self.etudiant_note_combo.get()
        cours_combo_value = self.cours_note_combo.get()
        valeur_str = self.valeur_note_entry.get()
        coefficient_str = self.coefficient_note_entry.get()
        session = self.session_note_entry.get()

        if etudiant_combo_value and cours_combo_value and valeur_str and coefficient_str and session:
            try:
                matricule = etudiant_combo_value.split(" - ")[0]
                code_cours = cours_combo_value.split(" - ")[0]
                valeur = float(valeur_str)
                coefficient = float(coefficient_str)

                etudiant = self.gestionnaire.trouver_etudiant_par_matricule(matricule)
                cours = self.gestionnaire.trouver_cours_par_code(code_cours)
                
                if etudiant and cours:
                    note = Note(valeur, coefficient, session, etudiant, cours)
                    self.gestionnaire.ajouter_note(note)
                    messagebox.showinfo("Succès", "Note ajoutée avec succès.")
                    self.clear_note_entries()
                    self.refresh_all_data()
                else:
                    messagebox.showerror("Erreur", "Étudiant ou cours non trouvé.")
            except ValueError:
                messagebox.showerror("Erreur", "La valeur et le coefficient doivent être des nombres.")
        else:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")

    def clear_note_entries(self):
        self.etudiant_note_combo.set('')
        self.cours_note_combo.set('')
        self.valeur_note_entry.delete(0, tk.END)
        self.coefficient_note_entry.delete(0, tk.END)
        self.session_note_entry.delete(0, tk.END)

    def populate_notes_treeview(self):
        for row in self.notes_tree.get_children():
            self.notes_tree.delete(row)
        notes_list = self.gestionnaire.charger_toutes_les_notes()
        for note in notes_list:
            etudiant_nom = f"{note.etudiant.prenom} {note.etudiant.nom}" if note.etudiant else "N/A"
            cours_nom = f"{note.cours.nom}" if note.cours else "N/A"
            self.notes_tree.insert("", "end", values=(note.id, etudiant_nom, cours_nom, note.valeur, note.coefficient, note.session))
            
    def export_notes_csv(self):
        try:
            filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if filename:
                self.gestionnaire.exporter_notes_csv(filename)
                messagebox.showinfo("Succès", "Les notes ont été exportées avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec de l'exportation : {e}")

    def export_notes_excel(self):
        try:
            filename = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
            if filename:
                self.gestionnaire.exporter_notes_excel(filename)
                messagebox.showinfo("Succès", "Les notes ont été exportées avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec de l'exportation : {e}")

    # --- MÉTHODES DE L'ONGLET MOYENNES ---
    def setup_moyenne_tab(self):
        frame = ttk.LabelFrame(self.moyenne_frame, text="Calculer la moyenne générale")
        frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(frame, text="Étudiant:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.moyenne_etudiant_combo = ttk.Combobox(frame, state="readonly")
        self.moyenne_etudiant_combo.grid(row=0, column=1, padx=5, pady=2, sticky="ew")
        
        ttk.Button(frame, text="Calculer la moyenne", command=self.calculate_moyenne).grid(row=1, column=1, padx=5, pady=5, sticky="e")
        frame.columnconfigure(1, weight=1)

        self.moyenne_result_label = ttk.Label(frame, text="", font=("TkDefaultFont", 12, "bold"))
        self.moyenne_result_label.grid(row=2, column=0, columnspan=2, padx=5, pady=5)
        
    def calculate_moyenne(self):
        etudiant_combo_value = self.moyenne_etudiant_combo.get()
        if etudiant_combo_value:
            matricule = etudiant_combo_value.split(" - ")[0]
            moyenne = self.gestionnaire.calculer_moyenne_generale_etudiant(matricule)
            
            if moyenne is not None:
                self.moyenne_result_label.config(text=f"La moyenne générale est de {moyenne:.2f}.")
            else:
                self.moyenne_result_label.config(text="Étudiant non trouvé ou n'a pas de notes.")
        else:
            messagebox.showerror("Erreur", "Veuillez sélectionner un étudiant.")

    # --- MÉTHODES UTILITAIRES ---
    def populate_comboboxes(self):
        enseignants_data = [f"{e.id} - {e.nom} {e.prenom}" for e in self.gestionnaire.charger_enseignants()]
        self.enseignant_cours_combo['values'] = enseignants_data
        
        etudiants_data = [f"{e.matricule} - {e.nom} {e.prenom}" for e in self.gestionnaire.charger_etudiants()]
        self.etudiant_note_combo['values'] = etudiants_data
        self.moyenne_etudiant_combo['values'] = etudiants_data

        cours_data = [f"{c.code} - {c.nom}" for c in self.gestionnaire.charger_cours()]
        self.cours_note_combo['values'] = cours_data

    def on_closing(self):
        if messagebox.askokcancel("Quitter", "Voulez-vous vraiment quitter ?"):
            self.gestionnaire.deconnecter()
            self.destroy()

if __name__ == "__main__":
    app = App()
    app.mainloop()