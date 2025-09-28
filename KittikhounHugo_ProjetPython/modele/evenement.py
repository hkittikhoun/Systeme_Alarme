class Evenement:
    def __init__(self, dateHeureEvenement, typeEvenement, donneeEvenement):
        self.dateHeureEvenement = dateHeureEvenement
        self.typeEvenement = typeEvenement
        self.donneeEvenement = donneeEvenement

    def __repr__(self):
        return f"{self.dateHeureEvenement} - {self.typeEvenement}"

    def affichage_interface(self):
        return f"{self.typeEvenement}"
    
    def en_dictionnaire(self):
        return {
            "date": self.dateHeureEvenement,
            "type": self.typeEvenement,
            "donnees": self.donneeEvenement
        }
