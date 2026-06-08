import json
import uuid
from pathlib import Path

from common.constants import DEFAULT_USERNAME

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CONFIG_FILE = DATA_DIR / "config.json"


def ensure_data_dir():
    DATA_DIR.mkdir(exist_ok=True)


def generate_default_config():
    return {
        "node_id": str(uuid.uuid4()),
        "username": DEFAULT_USERNAME,
    }


def load_config():
    ensure_data_dir()

    if not CONFIG_FILE.exists():
        config = generate_default_config()
        save_config(config)
        return config

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_config(config):
    ensure_data_dir()

    with CONFIG_FILE.open("w", encoding="utf-8") as file:
        json.dump(config, file, ensure_ascii=False, indent=2)


def update_username(new_username):
    config = load_config()
    config["username"] = new_username.strip()
    save_config(config)
    return config