from gpiozero import MotionSensor, Button, LED, Buzzer
import LCD1602, time, sys, signal, threading
import KeypadGPIO5 as c

class Platine:
    def __init__(self, detecteur_mouvement, bouton_depart, bouton_mesure, led_vert, led_rouge, pin_buzzer):
        self.detecteur_mouvement = MotionSensor(detecteur_mouvement)
        self.bouton_depart = Button(bouton_depart)
        self.bouton_mesure = Button(bouton_mesure)
        self.led_vert = LED(led_vert)
        self.led_rouge = LED(led_rouge)
        self.buzzer = Buzzer(pin_buzzer)

        self.lcd_lock = threading.Lock()
        
        # Initialisation de l'écran LCD (I2C adresse 0x27, rétroéclairage activé)
        LCD1602.init(0x27, 1)
        self.afficher_lcd("Systeme pret", "En attente...")
        
        self.LIGNES = 4
        self.COLONNES = 3
        self.touches = [
            '1', '2', '3',
            '4', '5', '6',
            '7', '8', '9',
            '*', '0', '#',
        ]
        self.lignesClavier = [22, 20, 21, 6]
        self.colonnesClavier = [5, 27, 17]

        self.clavier = c.Keypad(self.touches, self.lignesClavier, self.colonnesClavier, self.LIGNES, self.COLONNES)
        self.clavier.setDebounceTime(50)
        
        # Capture le signal Ctrl+C pour un arrêt propre
        signal.signal(signal.SIGINT, self.arreter_programme)

    def afficher_lcd(self, ligne1, ligne2=""):
        """Affiche deux lignes sur l'écran LCD."""
        with self.lcd_lock:
            LCD1602.clear()
            time.sleep(0.5)
            LCD1602.write(0, 0, ligne1[:16])
            LCD1602.write(0, 1, ligne2[:16])
            time.sleep(0.5)

    def effacer_lcd(self):
        """Efface le contenu de l'écran LCD."""
        with self.lcd_lock:
            LCD1602.clear()
            time.sleep(0.5)

    def demarrer_systeme(self):
        """Initialise le système et configure les GPIO."""
        self.led_rouge.off()
        self.led_vert.on()
        self.afficher_lcd("Demarrage", "Systeme OK")

    def arreter_systeme(self):
        """Arrête le système et met à jour le LCD."""
        self.led_vert.off()
        self.led_rouge.on()
        self.afficher_lcd("Systeme", "Arrete")
        print("Arrêt du système détecté (Platine).")
        
    def arreter_programme(self, signum, frame):
        """Arrête proprement le programme en cas de Ctrl+C."""
        self.afficher_lcd("Arret", "Systeme...")
        self.led_vert.off()
        self.led_rouge.on()
        self.buzzer.on()
        time.sleep(1)
        self.buzzer.off()
        time.sleep(2)
        self.effacer_lcd()
        print("Programme arrêté proprement.")
        sys.exit(0)

    def bouton_demarrage_appuye(self):
        """Vérifie si le bouton de démarrage est appuyé."""
        return self.bouton_depart.is_pressed

    def bouton_mesure_appuye(self):
        """Vérifie si le bouton de mesure est appuyé."""
        return self.bouton_mesure.is_pressed

    def mouvement_detecte(self):
        """Vérifie si un mouvement est détecté."""
        return self.detecteur_mouvement.motion_detected
    
    def lire_touche(self):
        """Lit une touche appuyée sur le clavier matriciel"""
        touche = self.clavier.getKey()
        if touche != self.clavier.NULL:
            return touche
        return None

    def activer_buzzer(self, duree=1):
        """Active le buzzer pendant une durée donnée (en secondes)."""
        self.buzzer.on()
        time.sleep(duree)
        self.buzzer.off()