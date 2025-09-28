import time
from datetime import datetime
from modele.evenement import Evenement

class Controleur:
    def __init__(self, platine, vue, gestionnaire_db):
        self.platine = platine
        self.vue = vue
        self.gestionnaireDB = gestionnaire_db
        self.systeme_actif = False
        self.tentatives_restantes = 3
        self.bloque = False

    def boucle_principale(self):
        try:
            while True:
                if self.bloque:
                    time.sleep(0.5)
                    continue
                # Activation / désactivation via bouton physique
                if self.platine.bouton_demarrage_appuye():
                    self.alterner_systeme()
                    while self.platine.bouton_demarrage_appuye():
                        time.sleep(0.1)

                if self.systeme_actif and not self.bloque:
                    if self.platine.mouvement_detecte():
                        self.tentatives_restantes = 3
                        self.platine.afficher_lcd("Mouvement", "Detecte")
                        self.vue.ajouter_evenement_listbox("Mouvement détecté.")
                        time.sleep(1)
                        while self.tentatives_restantes > 0 and not self.bloque:
                            time.sleep(1)

                            code_saisi = self.saisir_code()
                            self.platine.afficher_lcd("Appuyez sur", "bouton rouge")

                            while not self.platine.bouton_mesure_appuye():
                                time.sleep(0.1)

                            self.verifier_code(code_saisi)

                            if code_saisi == self.vue.code_actuel or self.bloque:
                                break  # Sortir de la boucle si bon code ou bloqué

                            time.sleep(1)

                time.sleep(0.2)
        except KeyboardInterrupt:
            self.platine.arreter_programme()

    def alterner_systeme(self):
        self.systeme_actif = not self.systeme_actif
        self.vue.systeme_active = self.systeme_actif
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if self.systeme_actif:
            self.platine.demarrer_systeme()
            self.vue.mettre_a_jour_statut("activé")
            evenement = Evenement(date, "Activation du système d’alarme", {"etat": "actif"})
        else:
            self.platine.arreter_systeme()
            self.vue.mettre_a_jour_statut("désactivé")
            evenement = Evenement(date, "Désactivation du système d’alarme", {"etat": "inactif"})
            self.tentatives_restantes = 3
            self.bloque = False

        self.vue.ajouter_evenement_listbox(evenement.affichage_interface())

    def saisir_code(self):
        code = ""
        self.platine.afficher_lcd("Entrez code:", "")
        while len(code) < 5:
            touche = self.platine.lire_touche()
            if touche:
                if touche.isdigit():
                    code += touche
                    self.platine.afficher_lcd("Code:", "*" * len(code))
                elif touche == '#':
                    break
            time.sleep(0.1)
        return code

    def verifier_code(self, code_saisi):
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        donnees = {
            "code_saisi": code_saisi,
            "mouvement": "détecté"
        }

        if code_saisi == self.vue.code_actuel:
            self.platine.afficher_lcd("Acces valide", "")
            self.vue.ajouter_evenement_listbox("Accès valide.")

            # Clignotement LED verte
            for _ in range(3):
                self.platine.led_vert.off()
                time.sleep(0.3)
                self.platine.led_vert.on()
                time.sleep(0.3)

            self.platine.led_vert.on()  # Garde la LED allumée
            time.sleep(3)
            evenement = Evenement(date, "Accès valide du système d’alarme", donnees)

            # Désactivation du système après accès valide
            self.systeme_actif = False
            self.vue.systeme_active = False
            self.platine.arreter_systeme()
            self.vue.mettre_a_jour_statut("désactivé")
            evenement2 = Evenement(date, "Désactivation du système d’alarme", {"raison": "Accès valide"})

            self.vue.ajouter_evenement_listbox(evenement2.affichage_interface())

        else:
            self.tentatives_restantes -= 1
            self.vue.ajouter_evenement_listbox("Accès invalide.")
            self.platine.afficher_lcd("Code invalide", f"Tentatives: {self.tentatives_restantes}")
            self.platine.activer_buzzer(2)
            evenement = Evenement(date, "Accès invalide du système d’alarme", donnees)

            if self.tentatives_restantes <= 0:
                self.bloquer_systeme()

        time.sleep(2)
        self.platine.effacer_lcd()

    def bloquer_systeme(self):
        self.bloque = True
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.platine.led_vert.off()
        self.platine.afficher_lcd("Acces bloque", "")
        self.vue.ajouter_evenement_listbox("Système bloqué après 3 essais.")
        self.platine.led_rouge.blink(on_time=0.5, off_time=0.5)
        self.platine.activer_buzzer(10)

        evenement = Evenement(date, "Accès invalide du système d’alarme", {
            "etat": "bloque",
            "tentatives": "épuisées"
        })
        self.vue.ajouter_evenement_listbox(evenement.affichage_interface())
        self.vue.bloquer_interface()