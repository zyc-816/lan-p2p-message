import json
from datetime import datetime

from common.constants import PROTOCOL_VERSION


def build_message(message_type, sender_id, sender_name, payload):
    return {
        "version": PROTOCOL_VERSION,
        "type": message_type,
        "sender_id": sender_id,
        "sender_name": sender_name,
        "timestamp": datetime.utcnow().isoformat(),
        "payload": payload,
    }


def encode_message(message_dict):
    return json.dumps(message_dict).encode("utf-8")


def decode_message(message_bytes):
    return json.loads(message_bytes.decode("utf-8"))