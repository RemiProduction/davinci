"""
DaVinci Collab — Agent GUI
Interface graphique pour lancer l'agent sans ligne de commande.
"""

import sys
import os
import json
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import logging
from datetime import datetime

# ── Chemin de config persistant ──────────────────────────────────────────────
CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".davinci_collab_config.json")

def load_config():
    try:
        with open(CONFIG_PATH) as f:
            return json.load(f)
    except Exception:
        return {}

def save_config(data):
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(data, f)
    except Exception:
        pass


# ── Handler logging → widget Text ────────────────────────────────────────────
class TextHandler(logging.Handler):
    def __init__(self, widget):
        super().__init__()
        self.widget = widget

    def emit(self, record):
        msg = self.format(record)
        def append():
            self.widget.configure(state="normal")
            self.widget.insert(tk.END, msg + "\n")
            self.widget.see(tk.END)
            self.widget.configure(state="disabled")
        self.widget.after(0, append)


# ── Import de l'agent ─────────────────────────────────────────────────────────
# On importe agent.py depuis le même dossier (ou le dossier _MEIPASS si bundlé)
def get_base_path():
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, get_base_path())

try:
    from agent import DaVinciAgent
    AGENT_AVAILABLE = True
except ImportError as e:
    AGENT_AVAILABLE = False
    IMPORT_ERROR = str(e)


# ── Fenêtre principale ────────────────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🎬 DaVinci Collab — Agent")
        self.resizable(False, False)
        self.configure(bg="#1a1a2e")

        # Couleurs
        BG   = "#1a1a2e"
        CARD = "#16213e"
        ACC  = "#e94560"
        TXT  = "#eaeaea"
        SUB  = "#8892b0"
        INP  = "#0f3460"

        self.BG = BG; self.CARD = CARD; self.ACC = ACC; self.TXT = TXT

        # ── En-tête ──────────────────────────────────────────────────────────
        header = tk.Frame(self, bg=ACC, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="🎬  DaVinci Collab", font=("Segoe UI", 18, "bold"),
                 bg=ACC, fg="white").pack()
        tk.Label(header, text="Agent de collaboration en temps réel",
                 font=("Segoe UI", 10), bg=ACC, fg="#ffcccc").pack()

        # ── Formulaire ───────────────────────────────────────────────────────
        form = tk.Frame(self, bg=CARD, padx=24, pady=20)
        form.pack(fill="x", padx=16, pady=(14, 0))

        cfg = load_config()

        def field(label, default="", show=None):
            tk.Label(form, text=label, font=("Segoe UI", 9), bg=CARD, fg=SUB,
                     anchor="w").pack(fill="x")
            v = tk.StringVar(value=default)
            e = tk.Entry(form, textvariable=v, font=("Segoe UI", 11),
                         bg=INP, fg=TXT, insertbackground=TXT,
                         relief="flat", bd=6, show=show or "")
            e.pack(fill="x", pady=(2, 10), ipady=4)
            return v

        self.var_user   = field("👤  Votre nom",         cfg.get("user", ""))
        self.var_room   = field("🏷️  ID du projet / room", cfg.get("room", ""))
        self.var_server = field("🌐  Serveur WebSocket",  cfg.get("server", "wss://votre-service.onrender.com"))

        # ── Bouton ───────────────────────────────────────────────────────────
        btn_frame = tk.Frame(self, bg=BG, pady=10)
        btn_frame.pack(fill="x", padx=16)

        self.btn = tk.Button(btn_frame, text="▶  Lancer l'agent",
                             font=("Segoe UI", 11, "bold"),
                             bg=ACC, fg="white", activebackground="#c73652",
                             activeforeground="white", relief="flat",
                             bd=0, cursor="hand2", pady=10,
                             command=self.toggle)
        self.btn.pack(fill="x")

        # ── Logs ─────────────────────────────────────────────────────────────
        log_frame = tk.Frame(self, bg=BG, padx=16)
        log_frame.pack(fill="both", expand=True, pady=(0, 16))
        tk.Label(log_frame, text="📋  Journaux", font=("Segoe UI", 9),
                 bg=BG, fg=SUB, anchor="w").pack(fill="x")

        self.log_widget = scrolledtext.ScrolledText(
            log_frame, height=14, state="disabled",
            font=("Consolas", 9), bg="#0d0d1a", fg="#64ffda",
            insertbackground="#64ffda", relief="flat", bd=4,
            wrap="word"
        )
        self.log_widget.pack(fill="both", expand=True)

        # ── Logging ──────────────────────────────────────────────────────────
        handler = TextHandler(self.log_widget)
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s",
                                               datefmt="%H:%M:%S"))
        logging.getLogger().addHandler(handler)
        logging.getLogger().setLevel(logging.INFO)

        # ── État ─────────────────────────────────────────────────────────────
        self.agent_thread = None
        self.agent_obj    = None
        self.running      = False

        if not AGENT_AVAILABLE:
            logging.error(f"Impossible d'importer l'agent : {IMPORT_ERROR}")

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.geometry("520x580")

    # ── Démarrage / arrêt ─────────────────────────────────────────────────────
    def toggle(self):
        if self.running:
            self.stop_agent()
        else:
            self.start_agent()

    def start_agent(self):
        user   = self.var_user.get().strip()
        room   = self.var_room.get().strip()
        server = self.var_server.get().strip()

        if not user:
            messagebox.showwarning("Champ manquant", "Veuillez entrer votre nom.")
            return
        if not room:
            messagebox.showwarning("Champ manquant", "Veuillez entrer l'ID du projet.")
            return
        if not server.startswith(("ws://", "wss://")):
            messagebox.showwarning("URL invalide",
                                   "L'URL du serveur doit commencer par ws:// ou wss://")
            return

        save_config({"user": user, "room": room, "server": server})

        self.running = True
        self.btn.configure(text="⏹  Arrêter l'agent", bg="#2d6a4f")

        def run():
            try:
                self.agent_obj = DaVinciAgent(server_url=server,
                                              user_name=user,
                                              room_id=room)
                self.agent_obj.start()
            except Exception as e:
                logging.error(f"Erreur agent : {e}")
            finally:
                self.after(0, self.reset_ui)

        self.agent_thread = threading.Thread(target=run, daemon=True)
        self.agent_thread.start()

    def stop_agent(self):
        if self.agent_obj and self.agent_obj.ws:
            try:
                self.agent_obj.ws.close()
            except Exception:
                pass
        self.reset_ui()

    def reset_ui(self):
        self.running = False
        self.btn.configure(text="▶  Lancer l'agent", bg=self.ACC)

    def on_close(self):
        self.stop_agent()
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()
