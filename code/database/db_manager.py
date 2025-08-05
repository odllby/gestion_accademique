# Fichier: code/database/db_manager.py

import psycopg2

class PostgreSQLManager:
    """
    Gère la connexion à une base de données PostgreSQL.
    """
    def __init__(self, dbname, user, password, host):
        self.dbname = dbname
        self.user = user
        self.password = password
        self.host = host
        self.connexion = None

    def connecter(self):
        """ Établit une connexion à la base de données. """
        if self.connexion is None or self.connexion.closed:
            try:
                self.connexion = psycopg2.connect(
                    dbname=self.dbname,
                    user=self.user,
                    password=self.password,
                    host=self.host
                )
                print("Connexion à la base de données établie.")
            except psycopg2.OperationalError as e:
                print(f"Erreur de connexion à la base de données: {e}")
                self.connexion = None
        return self.connexion

    def deconnecter(self):
        """ Ferme la connexion à la base de données si elle est ouverte. """
        if self.connexion:
            self.connexion.close()
            self.connexion = None
            print("Connexion à la base de données fermée.")

    def executer_requete(self, requete, donnees=None, fetch_one=False):
        """ Exécute une requête SQL et retourne les résultats si nécessaire. """
        connexion = self.connecter()
        if not connexion:
            return None

        resultat = None
        try:
            with connexion.cursor() as curseur:
                curseur.execute(requete, donnees)
                connexion.commit()
                if fetch_one:
                    resultat = curseur.fetchone()
                else:
                    resultat = curseur.fetchall()
        except psycopg2.Error as e:
            print(f"Erreur lors de l'exécution de la requête: {e}")
            connexion.rollback()
        # Note: La déconnexion est maintenant gérée par les méthodes qui appellent
        # cette fonction, pour une meilleure gestion des transactions.
            
        return resultat