import sqlite3
import json

class GestionnaireBD:
    def __init__(self, nom_bd="evenements.db"):
        self.nom_bd = nom_bd
        self.connexion = sqlite3.connect(nom_bd)
        self.creer_table()

    def creer_table(self):
        requete = """CREATE TABLE IF NOT EXISTS EVENEMENT (
                        ID INTEGER PRIMARY KEY AUTOINCREMENT,
                        DATE TEXT NOT NULL,
                        TYPE TEXT NOT NULL,
                        DONNEES TEXT);"""
        self.connexion.execute(requete)
        self.connexion.commit()

    def inserer_evenement(self, evenement):
        cur = self.connexion.cursor()
        requete = """INSERT INTO EVENEMENT (DATE, TYPE, DONNEES) VALUES (?, ?, ?)"""
        parametres = (
            evenement.dateHeureEvenement,
            evenement.typeEvenement,
            json.dumps(evenement.donneeEvenement)  # dictionnaire → texte
        )
        cur.execute(requete, parametres)
        self.connexion.commit()
        cur.close()

    def fermer(self):
        self.connexion.close()
