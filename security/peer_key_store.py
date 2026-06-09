import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PEERS_FILE = DATA_DIR / "peer_keys.json"


class PeerKeyStore:
    def __init__(self):
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    def load_all(self):
        if not PEERS_FILE.exists():
            return {}

        with PEERS_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    def save_all(self, data):
        with PEERS_FILE.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def save_peer_key(self, node_id, username, public_key_pem):
        data = self.load_all()
        data[node_id] = {
            "username": username,
            "public_key_pem": public_key_pem
        }
        self.save_all(data)

    def get_peer_key(self, node_id):
        data = self.load_all()
        return data.get(node_id)