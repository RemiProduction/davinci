"""
DaVinci Resolve Collaborative Agent
====================================
Cet agent tourne en local sur la machine de chaque éditeur.
Il fait le pont entre DaVinci Resolve (via Script Bridge) et le serveur WebSocket central.

Prérequis :
  - DaVinci Resolve Studio installé
  - pip install websocket-client python-dotenv
  - Lancer DaVinci Resolve AVANT l'agent

Usage :
  python agent.py --user "Alice" --room "projet-film-001" --server ws://localhost:3001
"""

import sys
import os
import json
import time
import threading
import argparse
import hashlib
import uuid
import logging
from datetime import datetime

try:
    import websocket
except ImportError:
    print("❌ Manque websocket-client : pip install websocket-client")
    sys.exit(1)

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("dvr-agent")

# ── Connexion à DaVinci Resolve ───────────────────────────────────────────────
def connect_davinci():
    """
    Tente de se connecter à DaVinci Resolve via le Script Bridge.
    Retourne (resolve, project_manager, project, timeline) ou (None, None, None, None).
    """
    try:
        # Le SDK DaVinci est dans le répertoire d'installation de Resolve
        resolve_paths = [
            "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/",  # macOS
            "C:/ProgramData/Blackmagic Design/DaVinci Resolve/Support/Developer/Scripting/Modules/",  # Windows
            "/opt/resolve/libs/Fusion/",  # Linux
        ]
        for p in resolve_paths:
            if os.path.exists(p) and p not in sys.path:
                sys.path.append(p)

        import DaVinciResolveScript as dvr  # type: ignore
        resolve = dvr.scriptapp("Resolve")
        if not resolve:
            raise RuntimeError("DaVinci Resolve n'est pas ouvert")

        pm = resolve.GetProjectManager()
        project = pm.GetCurrentProject()
        timeline = project.GetCurrentTimeline() if project else None

        log.info(f"✅ DaVinci connecté — projet : {project.GetName() if project else '?'}")
        return resolve, pm, project, timeline

    except Exception as e:
        log.warning(f"⚠️  DaVinci non disponible ({e}) — mode DEMO activé")
        return None, None, None, None


# ── Sérialisation de la timeline ──────────────────────────────────────────────
def serialize_timeline(timeline):
    """Convertit la timeline DaVinci en dict JSON-sérialisable."""
    if not timeline:
        return demo_timeline()

    tracks = []
    for track_type in ["video", "audio"]:
        count_fn = timeline.GetTrackCount
        # Récupère le nombre de tracks selon le type
        try:
            n = timeline.GetTrackCount(track_type)
        except Exception:
            n = 0
        for i in range(1, n + 1):
            clips = timeline.GetItemListInTrack(track_type, i) or []
            track_clips = []
            for clip in clips:
                try:
                    track_clips.append({
                        "id": str(clip.GetMediaPoolItem().GetClipProperty("Clip ID") if clip.GetMediaPoolItem() else uuid.uuid4()),
                        "name": clip.GetName(),
                        "start": clip.GetStart(),
                        "end": clip.GetEnd(),
                        "duration": clip.GetDuration(),
                        "left_offset": clip.GetLeftOffset(),
                    })
                except Exception:
                    pass
            tracks.append({"type": track_type, "index": i, "clips": track_clips})

    return {
        "name": timeline.GetName(),
        "fps": timeline.GetSetting("timelineFrameRate"),
        "tracks": tracks,
        "hash": hashlib.md5(json.dumps(tracks, sort_keys=True).encode()).hexdigest(),
    }


def demo_timeline():
    """Timeline de démonstration quand DaVinci n'est pas disponible."""
    clips_v1 = [
        {"id": "clip-001", "name": "Interview_A.mp4",  "start": 0,   "end": 150, "duration": 150, "left_offset": 0},
        {"id": "clip-002", "name": "Broll_foret.mp4",  "start": 150, "end": 320, "duration": 170, "left_offset": 0},
        {"id": "clip-003", "name": "Interview_B.mp4",  "start": 320, "end": 510, "duration": 190, "left_offset": 0},
        {"id": "clip-004", "name": "Broll_ville.mp4",  "start": 510, "end": 640, "duration": 130, "left_offset": 0},
    ]
    clips_v2 = [
        {"id": "clip-005", "name": "Drone_A.mp4",      "start": 0,   "end": 200, "duration": 200, "left_offset": 0},
    ]
    clips_a1 = [
        {"id": "clip-006", "name": "VO_narration.wav", "start": 0,   "end": 640, "duration": 640, "left_offset": 0},
        {"id": "clip-007", "name": "Musique.aiff",     "start": 0,   "end": 640, "duration": 640, "left_offset": 0},
    ]
    tracks = [
        {"type": "video", "index": 1, "clips": clips_v1},
        {"type": "video", "index": 2, "clips": clips_v2},
        {"type": "audio", "index": 1, "clips": clips_a1},
    ]
    return {
        "name": "Timeline_Principal [DEMO]",
        "fps": "24",
        "tracks": tracks,
        "hash": hashlib.md5(json.dumps(tracks, sort_keys=True).encode()).hexdigest(),
    }


# ── Application d'opérations sur DaVinci ─────────────────────────────────────
def apply_operation(timeline, op):
    """
    Applique une opération reçue du serveur sur la timeline locale.
    op = { "type": "cut"|"move"|"delete"|"add", "clip_id": ..., "params": {...} }
    """
    if not timeline:
        log.info(f"[DEMO] Opération reçue (non appliquée) : {op['type']} sur {op.get('clip_id')}")
        return True

    try:
        op_type = op.get("type")
        if op_type == "cut":
            # Coupe un clip à la position donnée
            frame = op["params"]["frame"]
            clips = timeline.GetItemListInTrack("video", op["params"].get("track_index", 1)) or []
            for clip in clips:
                if clip.GetStart() <= frame <= clip.GetEnd():
                    timeline.SplitClip(clip, frame)
                    log.info(f"✂️  Coupe appliquée à la frame {frame}")
                    return True

        elif op_type == "move":
            log.info(f"↔️  Déplacement clip {op.get('clip_id')} → {op['params']}")
            # Implémentation réelle via MoveClips API de Resolve

        elif op_type == "delete":
            log.info(f"🗑️  Suppression clip {op.get('clip_id')}")

        return True
    except Exception as e:
        log.error(f"Erreur application op : {e}")
        return False


# ── Agent principal ───────────────────────────────────────────────────────────
class DaVinciAgent:
    def __init__(self, server_url, user_name, room_id):
        self.server_url = server_url
        self.user_name  = user_name
        self.room_id    = room_id
        self.client_id  = str(uuid.uuid4())[:8]
        self.ws         = None
        self.running    = False
        self.last_hash  = None

        # Connexion DaVinci
        self.resolve, self.pm, self.project, self.timeline = connect_davinci()

    # ── WebSocket callbacks ───────────────────────────────────────────────────
    def on_open(self, ws):
        log.info(f"🔌 Connecté au serveur — room : {self.room_id}")
        self._send({
            "type": "join",
            "client_id": self.client_id,
            "user_name": self.user_name,
            "room_id":   self.room_id,
        })
        # Envoie l'état initial de la timeline
        self._push_timeline()
        # Lance le polling de changements
        threading.Thread(target=self._poll_loop, daemon=True).start()

    def on_message(self, ws, raw):
        try:
            msg = json.loads(raw)
            mtype = msg.get("type")

            if mtype == "operation":
                # Un autre éditeur a fait une action — on l'applique localement
                if msg.get("client_id") != self.client_id:
                    log.info(f"📥 Op reçue de {msg.get('user_name', '?')} : {msg['op']['type']}")
                    apply_operation(self.timeline, msg["op"])

            elif mtype == "sync_state":
                log.info(f"🔄 Sync état reçu ({len(msg.get('users', []))} éditeurs)")

            elif mtype == "user_joined":
                log.info(f"👤 {msg['user_name']} a rejoint la session")

            elif mtype == "user_left":
                log.info(f"👋 {msg['user_name']} a quitté la session")

            elif mtype == "error":
                log.error(f"Erreur serveur : {msg.get('message')}")

        except Exception as e:
            log.error(f"Erreur lecture message : {e}")

    def on_error(self, ws, error):
        log.error(f"❌ WebSocket erreur : {error}")

    def on_close(self, ws, code, msg):
        log.warning(f"🔌 Déconnecté (code {code}) — reconnexion dans 5s…")
        self.running = False
        time.sleep(5)
        self.start()  # reconnexion automatique

    # ── Envoi ─────────────────────────────────────────────────────────────────
    def _send(self, data):
        try:
            if self.ws:
                self.ws.send(json.dumps(data))
        except Exception as e:
            log.error(f"Erreur envoi : {e}")

    def send_operation(self, op_type, clip_id=None, params=None):
        """Envoie une opération d'édition au serveur."""
        self._send({
            "type":      "operation",
            "client_id": self.client_id,
            "user_name": self.user_name,
            "room_id":   self.room_id,
            "timestamp": datetime.utcnow().isoformat(),
            "op": {
                "type":    op_type,
                "clip_id": clip_id,
                "params":  params or {},
            }
        })

    def _push_timeline(self):
        """Envoie l'état complet de la timeline au serveur."""
        tl = serialize_timeline(self.timeline)
        self._send({
            "type":      "timeline_state",
            "client_id": self.client_id,
            "user_name": self.user_name,
            "room_id":   self.room_id,
            "timeline":  tl,
        })
        self.last_hash = tl["hash"]

    # ── Polling des changements DaVinci ───────────────────────────────────────
    def _poll_loop(self):
        """Détecte les changements de timeline toutes les 500ms."""
        log.info("🔁 Polling DaVinci démarré (intervalle 500ms)")
        self.running = True
        while self.running:
            try:
                # Rafraîchit la référence timeline si elle a changé
                if self.project:
                    self.timeline = self.project.GetCurrentTimeline()

                tl = serialize_timeline(self.timeline)
                if tl["hash"] != self.last_hash:
                    log.info("📤 Changement détecté — push timeline")
                    self._push_timeline()

            except Exception as e:
                log.debug(f"Polling erreur : {e}")

            time.sleep(0.5)

    # ── Démarrage ─────────────────────────────────────────────────────────────
    def start(self):
        log.info(f"🚀 Agent démarré — user:{self.user_name} room:{self.room_id}")
        log.info(f"   Serveur : {self.server_url}")
        self.ws = websocket.WebSocketApp(
            self.server_url,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close,
        )
        self.ws.run_forever(ping_interval=30, ping_timeout=10)


# ── Entrée ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agent local DaVinci Resolve")
    parser.add_argument("--user",   default="Éditeur",        help="Votre nom")
    parser.add_argument("--room",   default="default-room",   help="ID du projet / room")
    parser.add_argument("--server", default="ws://localhost:3001", help="URL du serveur WebSocket")
    args = parser.parse_args()

    agent = DaVinciAgent(
        server_url=args.server,
        user_name=args.user,
        room_id=args.room,
    )
    try:
        agent.start()
    except KeyboardInterrupt:
        log.info("👋 Agent arrêté")
