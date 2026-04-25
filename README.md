# 🎬 DaVinci Collab — Montage simultané en temps réel

Plateforme web de collaboration pour DaVinci Resolve.  
**Stack 100 % gratuite** : Vercel Hobby + Render.com + Upstash Redis + Supabase Free.

---

## 🗂 Structure du projet

```
davinci-collab/
├── agent/          ← Agent Python local (tourne sur chaque machine éditeur)
│   ├── agent.py
│   └── requirements.txt
├── server/         ← Serveur WebSocket central (Render.com)
│   ├── index.js
│   ├── package.json
│   └── .env.example
└── frontend/       ← Interface web React (Vercel)
    ├── src/
    │   ├── App.jsx
    │   ├── main.jsx
    │   ├── hooks/useCollab.js
    │   └── components/Timeline.jsx
    ├── index.html
    ├── package.json
    └── vite.config.js
```

---

## 🚀 Lancement en développement local

### 1. Serveur WebSocket

```bash
cd server
cp .env.example .env        # optionnel : configurer Upstash Redis
npm install
npm run dev                 # → ws://localhost:3001
```

### 2. Agent Python (sur chaque machine éditeur)

```bash
cd agent
pip install -r requirements.txt

# DaVinci doit être ouvert AVANT de lancer l'agent
python agent.py --user "Alice" --room "projet-001" --server ws://localhost:3001

# Autres éditeurs (machines différentes) :
python agent.py --user "Bob"   --room "projet-001" --server ws://IP_SERVEUR:3001
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev                 # → http://localhost:5173
```

---

## ☁️ Déploiement gratuit

### Serveur WebSocket → Render.com

1. Créer un compte sur [render.com](https://render.com)
2. New → Web Service → connecter votre repo GitHub
3. Root directory : `server`
4. Build command : `npm install`
5. Start command : `npm start`
6. Ajouter les variables d'env Upstash (optionnel)

> ⚠️ Le service dort après 15 min d'inactivité sur le plan gratuit.  
> Configurer UptimeRobot pour pinger `https://votre-service.onrender.com/health` toutes les 10 min.

### Frontend → Vercel

```bash
cd frontend
npm install -g vercel
vercel                      # suivre les instructions
```

Ajouter la variable d'environnement dans Vercel :
```
VITE_SERVER_URL=wss://votre-service.onrender.com
```

### Agent local → chaque machine éditeur

```bash
python agent.py \
  --user "Alice" \
  --room "projet-001" \
  --server wss://votre-service.onrender.com
```

---

## 🔧 Configuration Upstash Redis (optionnel mais recommandé)

1. Créer un compte sur [upstash.com](https://upstash.com)
2. Create Database → choisir une région proche
3. Copier `UPSTASH_REDIS_REST_URL` et `UPSTASH_REDIS_REST_TOKEN`
4. Les ajouter dans `.env` du serveur et dans Render.com

Sans Redis, le serveur fonctionne en mémoire (state perdu au redémarrage).

---

## 🎬 Utilisation

1. Ouvrir DaVinci Resolve Studio avec votre projet
2. Lancer l'agent Python sur votre machine
3. Ouvrir l'interface web → saisir votre nom + l'ID du projet
4. Partager l'ID du projet avec vos co-éditeurs
5. La timeline se synchronise automatiquement entre tous les éditeurs

### Raccourcis timeline

| Action | Geste |
|--------|-------|
| Déplacer la tête de lecture | Clic |
| Sélectionner un clip | Clic sur le clip |
| Couper un clip | Double-clic (à la position de la tête de lecture) |
| Zoomer | Slider en haut à droite |

---

## 📋 Prochaines étapes

- [ ] Authentification (Supabase Auth)
- [ ] Gestion des proxies vidéo (FFmpeg + Cloudflare R2)
- [ ] Historique persistant des opérations
- [ ] Résolution de conflits CRDT (intégrer yjs)
- [ ] Notifications de conflits temps réel
- [ ] Export de la timeline modifiée

---

## ⚠️ Prérequis DaVinci

L'agent Python nécessite **DaVinci Resolve Studio** (version payante ~300 €).  
La version gratuite de DaVinci ne donne pas accès au Script Bridge Python.

---

## 💰 Coût infrastructure

| Service | Plan | Coût |
|---------|------|------|
| Vercel (frontend) | Hobby | **Gratuit** |
| Render.com (serveur WS) | Free | **Gratuit** |
| Upstash Redis | Free (10k cmd/jour) | **Gratuit** |
| Supabase (base de données) | Free (500 MB) | **Gratuit** |
| Cloudflare R2 (stockage) | Free (10 GB) | **Gratuit** |
| **Total** | | **0 €/mois** |
