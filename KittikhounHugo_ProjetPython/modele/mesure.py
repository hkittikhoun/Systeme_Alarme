import codecs, json

class Mesure:
    def __init__(self, dateHeureMesure, dataMesure):
        self.dateHeureMesure = dateHeureMesure
        self.dataMesure = dataMesure

    def __repr__(self):
        return f"{self.dateHeureMesure} - {self.dataMesure}"

    def afficherMesure(self):
        return f"{self.dateHeureMesure}                    \n{self.dataMesure}"
    
    def sauvegarder_mesure(self, fic):
        """Sauvegarde la mesure dans un fichier."""
        
        # Charger les anciennes parties
        try:
            # Extraire les données du fichier.
            with codecs.open(fic, mode="r", encoding="utf=8") as donnee_json:
                try:
                    data = json.load(donnee_json)
                except json.JSONDecodeError:
                    print("Erreur lors de la lecture du fichier {}. Il sera réinitialisé.".format(fic))
                    data = {"resultats": []} # Variable la structure du fichier Json.
        except FileNotFoundError:
            print("Le fichier {} n'existe pas. Il sera créer".format(fic))
            data = {"resultats": []} # Variable la structure du fichier Json.
        finally:
            print("\nLes données présentes ont été extraits.")
        
        # Mettre les données de la partie dans un dictionnaire.
        data_dict = {
                        "dateMesure" : self.__repr__()
                     }
        
        # Ajouter la nouvelle partie dans les données.
        data["resultats"].append(data_dict)
        
        try:
            # Sauvegarder les données dans le fichier 
            with codecs.open(fic, mode="w", encoding="utf-8") as fic_json:
                json.dump(
                          data,
                          fic_json,
                          ensure_ascii = False,
                          indent = 4, # Indentation du fichier JSON
                          sort_keys = False # Permet de mettre en ordre alphabétique les clés
                         ) 
        except:
            print("Erreur de fichier !!!")
        finally:
            print("Les résultat ont été sauvegardés dans {} avec succès !!!\n".format(fic))
