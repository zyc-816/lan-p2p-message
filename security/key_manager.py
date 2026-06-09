from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
KEYS_DIR = DATA_DIR / "keys"

PRIVATE_KEY_FILE = KEYS_DIR / "private_key.pem"
PUBLIC_KEY_FILE = KEYS_DIR / "public_key.pem"


class KeyManager:
    def __init__(self):
        self._ensure_dirs()

    def _ensure_dirs(self):
        KEYS_DIR.mkdir(parents=True, exist_ok=True)

    def key_pair_exists(self):
        return PRIVATE_KEY_FILE.exists() and PUBLIC_KEY_FILE.exists()

    def generate_and_save_key_pair(self):
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        public_key = private_key.public_key()

        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )

        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        PRIVATE_KEY_FILE.write_bytes(private_pem)
        PUBLIC_KEY_FILE.write_bytes(public_pem)

    def ensure_key_pair(self):
        if not self.key_pair_exists():
            self.generate_and_save_key_pair()

    def load_private_key(self):
        data = PRIVATE_KEY_FILE.read_bytes()
        return serialization.load_pem_private_key(data, password=None)

    def load_public_key(self):
        data = PUBLIC_KEY_FILE.read_bytes()
        return serialization.load_pem_public_key(data)

    def load_public_key_pem_text(self):
        return PUBLIC_KEY_FILE.read_text(encoding="utf-8")