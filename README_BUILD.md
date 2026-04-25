# DaVinci Collab — Création de l'installateur Windows

## 📦 Contenu de ce dossier

| Fichier | Rôle |
|---|---|
| `agent_gui.py` | Interface graphique (remplace la ligne de commande) |
| `agent.py` | Code de l'agent (copié depuis `../agent/`) |
| `davinci_collab.spec` | Configuration PyInstaller |
| `davinci_collab_setup.iss` | Script Inno Setup (installateur) |
| `BUILD.bat` | Script de build tout-en-un |
| `LICENSE.txt` | Fichier de licence |

---

## 🚀 Générer l'installateur (sur Windows)

### Méthode simple — double-cliquez sur `BUILD.bat`

Le script fait tout automatiquement :
1. Installe les dépendances Python (`websocket-client`, `pyinstaller`)
2. Compile l'agent en `.exe` autonome avec PyInstaller
3. Crée un installateur Windows avec Inno Setup

### Pré-requis

- **Python 3.9+** — https://www.python.org/downloads/ (cocher "Add to PATH")
- **Inno Setup 6+** — https://jrsoftware.org/isdl.php

---

## 📁 Résultat

Après le build :

```
build/
├── dist/
│   └── DaVinciCollabAgent.exe     ← EXE autonome (utilisable sans installer)
└── installer_output/
    └── DaVinciCollab_Setup_v1.0.0.exe  ← Installateur complet
```

### Distribuer `DaVinciCollab_Setup_v1.0.0.exe`

L'installateur :
- Copie l'agent dans `C:\Program Files\DaVinciCollab\`
- Crée un raccourci dans le Menu Démarrer
- Option : raccourci sur le Bureau
- Option : lancement automatique au démarrage Windows
- Détecte si DaVinci Resolve est installé (avertissement sinon)
- Inclut un désinstallateur propre

---

## 🖥️ Interface graphique

Au lieu de la ligne de commande, l'agent affiche une fenêtre :

```
┌─────────────────────────────────────┐
│  🎬 DaVinci Collab                  │
│  Agent de collaboration en temps réel│
├─────────────────────────────────────┤
│  👤 Votre nom   [ Alice           ] │
│  🏷️ ID projet   [ projet-film-001 ] │
│  🌐 Serveur     [ wss://...       ] │
│                                     │
│      ▶  Lancer l'agent              │
├─────────────────────────────────────┤
│  📋 Journaux                        │
│  10:30:01 [INFO] 🔌 Connecté...     │
│  10:30:01 [INFO] ✅ DaVinci connecté│
└─────────────────────────────────────┘
```

Les paramètres sont sauvegardés automatiquement dans `~/.davinci_collab_config.json`.

---

## ⚙️ Personnalisation

### Ajouter une icône
1. Créez un fichier `icon.ico` (256×256 recommandé)
2. Dans `davinci_collab.spec` : décommentez `# icon='icon.ico'`
3. Dans `davinci_collab_setup.iss` : décommentez `; SetupIconFile=icon.ico`

### Changer le numéro de version
Dans `davinci_collab_setup.iss`, modifiez :
```
#define MyAppVersion "1.0.0"
```
