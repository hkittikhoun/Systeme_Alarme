import tkinter as tk
import threading
from vue.vue import Vue
from modele.platine import Platine
from controleur.controleur import Controleur
from modele.gestionnaireDB import GestionnaireBD

def lancer_controleur(controleur):
    controleur.boucle_principale()
    
if __name__ == "__main__":
    # Configuration des broches GPIO
    DETECTEUR_MOUVEMENT = 18
    BUZZER = 23
    LED_VERT = 12
    LED_ROUGE = 13
    BOUTON_VERT = 19
    BOUTON_ROUGE = 26
    
    # Création de la fenêtre principale
    principal = tk.Tk()
    
    # Instanciation des composants
    vue = Vue(principal)
    platine = Platine(
            detecteur_mouvement=DETECTEUR_MOUVEMENT,
            bouton_depart=BOUTON_VERT,
            bouton_mesure=BOUTON_ROUGE,
            led_vert=LED_VERT,
            led_rouge=LED_ROUGE,
            pin_buzzer=BUZZER
    )
    platine.arreter_systeme()  # État initial (LED rouge allumée)
    gestionnaireDB = GestionnaireBD()
    controleur = Controleur(platine, vue, gestionnaireDB)
    vue.controleur = controleur  # Injection du contrôleur dans la vue
    
    # Lancement de la boucle principale du contrôleur dans un thread séparé
    thread = threading.Thread(target=lancer_controleur, args=(controleur,), daemon=True)
    thread.start()
    
    # Lancement de la boucle principale de l'interface graphique
    principal.mainloop()