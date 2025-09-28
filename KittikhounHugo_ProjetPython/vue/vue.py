import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from modele.evenement import Evenement

class Vue:
    def __init__(self, principal):
        self.principal = principal
        self.controleur = None  # sera assigné depuis main.py
        principal.title("Système d’alarme - Hugo Kittikhoun")

        self.code_actuel = "12345"
        self.systeme_active = False
        self.code_en_modification = False
        self.evenements = [] # Liste pour stocker les événements

        self.style = {
            "font": ("Comic Sans MS", 12),
            "btn_font": ("Comic Sans MS", 10, "bold"),
            "bg_color": "#f4f4f4",
            "btn_color": "#4CAF50",
            "error_color": "#f44336",
            "success_color": "#4CAF50",
            "text_color": "#333333",
        }

        self.principal.configure(bg=self.style["bg_color"])

        self.lbl_statut = tk.Label(principal, text="Système désactivé", bg=self.style["error_color"], fg="white", font=("Arial", 16))
        self.lbl_statut.pack(pady=10)

        # Section configuration
        self.frame_config = tk.Frame(principal, bg=self.style["bg_color"])
        self.frame_config.pack(pady=5)

        tk.Label(self.frame_config, text="Code d'accès :", font=self.style["font"], bg=self.style["bg_color"]).grid(row=0, column=0, padx=5)

        self.valider_code_limit = principal.register(self.valider_code_limit_function)

        self.entry_code = tk.Entry(self.frame_config, show="*", validate="key", validatecommand=(self.valider_code_limit, '%P'), font=self.style["font"])
        self.entry_code.grid(row=0, column=1, padx=5)
        self.entry_code.insert(0, self.code_actuel)
        self.entry_code.config(state='readonly')

        self.btn_changer = tk.Button(self.frame_config, text="Modifier", command=self.changer_code, font=self.style["btn_font"], bg=self.style["btn_color"], fg="white")
        self.btn_changer.grid(row=0, column=2, padx=5)

        # Validation manuelle
        self.btn_valider = tk.Button(principal, text="Valider le code saisi", command=self.valider_code, font=self.style["btn_font"], bg=self.style["btn_color"], fg="white")
        self.btn_valider.pack(pady=5)

        # Liste des événements
        self.listbox = tk.Listbox(principal, width=60, height=10, font=("Arial", 12), fg=self.style["text_color"])
        self.listbox.pack(pady=10)

        # Boutons système
        self.frame_boutons = tk.Frame(principal, bg=self.style["bg_color"])
        self.frame_boutons.pack(pady=10)

        self.btn_activer = tk.Button(self.frame_boutons, text="Activer système", command=self.activer_via_gui, font=self.style["btn_font"], bg=self.style["btn_color"], fg="white")
        self.btn_activer.grid(row=0, column=0, padx=10)

        self.btn_desactiver = tk.Button(self.frame_boutons, text="Désactiver système", command=self.desactiver_via_gui, font=self.style["btn_font"], bg=self.style["error_color"], fg="white")
        self.btn_desactiver.grid(row=0, column=1, padx=10)

        self.btn_sauvegarder = tk.Button(principal, text="Sauvegarder BD", command=self.sauvegarder_bd, font=self.style["btn_font"], bg=self.style["btn_color"], fg="white")
        self.btn_sauvegarder.pack(pady=5)

    def valider_code_limit_function(self, value):
        return len(value) <= 5 and (value == "" or value.isdigit())

    def mettre_a_jour_statut(self, statut):
        if statut == "activé":
            self.lbl_statut.config(text="Système activé", bg=self.style["success_color"])
        else:
            self.lbl_statut.config(text="Système désactivé", bg=self.style["error_color"])

    def changer_code(self):
        if self.systeme_active:
            messagebox.showwarning("Système activé", "Impossible de modifier le code pendant l'activation.")
        elif not self.code_en_modification:
            self.entry_code.config(state='normal', show="")
            self.code_en_modification = True
            self.ajouter_evenement_listbox("Mode modification activé.")
        else:
            messagebox.showinfo("Info", "Déjà en mode modification.")

    def valider_code(self):
        new_code = self.entry_code.get()
        if self.code_en_modification:
            if new_code and len(new_code) == 5:
                self.code_actuel = new_code
                self.entry_code.config(state='readonly', show="*")
                self.code_en_modification = False
                self.ajouter_evenement_listbox("Nouveau code enregistré.")
                messagebox.showinfo("Succès", "Code modifié.")
            else:
                messagebox.showwarning("Erreur", "Code invalide (5 chiffres).")
        else:
            if new_code == self.code_actuel:
                messagebox.showinfo("Accès autorisé", "Code valide.")
                self.ajouter_evenement_listbox("Code valide saisi.")
            else:
                messagebox.showerror("Accès refusé", "Code invalide.")
                self.ajouter_evenement_listbox("Tentative de code invalide.")

    def ajouter_evenement_listbox(self, evt):
        moment = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ligne = f"[{moment}] {evt}"
        self.listbox.insert(tk.END, ligne)
        self.listbox.yview(tk.END)  # Scroll auto vers le bas
        self.evenements.append((moment, evt))  # Ajout à la liste des événements

    def activer_via_gui(self):
        if not self.systeme_active and self.controleur:
            self.controleur.alterner_systeme()

    def desactiver_via_gui(self):
        if self.systeme_active and self.controleur:
            self.controleur.alterner_systeme()
            
    def bloquer_interface(self):
        self.btn_activer.config(state='disabled')
        self.btn_desactiver.config(state='disabled')
        self.btn_changer.config(state='disabled')
        self.btn_valider.config(state='disabled')
        self.btn_sauvegarder.config(state='disabled')
        self.entry_code.config(state='disabled')
        
    def sauvegarder_bd(self):
        if self.controleur and self.controleur.gestionnaireDB:
            for moment, texte in self.evenements:
                evenement = Evenement(moment, "Journal Interface", {"texte": texte})
                self.controleur.gestionnaireDB.inserer_evenement(evenement)

            messagebox.showinfo("Sauvegarde", "Les événements ont été sauvegardés dans la base de données.")
            self.ajouter_evenement_listbox("Données sauvegardées dans la BD.")
            self.evenements.clear()
        else:
            messagebox.showerror("Erreur", "Gestionnaire BD non disponible.")