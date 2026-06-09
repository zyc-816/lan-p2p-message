from app.main_app import LanP2PMessageApp
from common.constants import (
    MESSAGE_TYPE_ENCRYPTED_CHAT,
    MESSAGE_TYPE_HANDSHAKE,
    MESSAGE_TYPE_SESSION_KEY,
    CONTACT_REFRESH_INTERVAL
)
from common.protocol import build_message, decode_message, encode_message
from discovery.broadcaster import DiscoveryBroadcaster
from discovery.listener import DiscoveryListener
from discovery.node_registry import NodeRegistry
from network.tcp_client import TCPClient
from network.tcp_server import TCPServer
from security.crypto_utils import (
    aes_gcm_decrypt,
    aes_gcm_encrypt,
    b64_to_bytes,
    bytes_to_b64,
    generate_aes_key,
    load_public_key_from_pem_text,
    rsa_decrypt_with_private_key,
    rsa_encrypt_with_public_key,
)
from security.key_manager import KeyManager
from security.peer_key_store import PeerKeyStore
from security.session_store import SessionStore
from storage.config_store import load_config
from security.handshake_store import HandshakeStore
from storage.chat_store import ChatStore
from storage.unread_store import UnreadStore
from storage.database import Database
import threading
import time

def main():
    config = load_config()
    print("当前节点配置：", config)

    key_manager = KeyManager()
    key_manager.ensure_key_pair()
    print("本地密钥对已准备完成")

    peer_key_store = PeerKeyStore()
    session_store = SessionStore()
    handshake_store = HandshakeStore()

    registry = NodeRegistry()
    tcp_client = TCPClient()
    chat_store = ChatStore()
    unread_store = UnreadStore()
    database = Database()

    def get_chat_messages(peer_node_id):
        return database.get_chat_messages(peer_node_id)
    
    def build_merged_contact_list():
        saved_contacts = database.get_all_contacts()
        online_node_map = registry.get_online_node_map()

        merged = {}

        for contact in saved_contacts:
            node_id = contact.get("node_id")
            if not node_id:
                continue

            merged[node_id] = {
                "node_id": node_id,
                "username": contact.get("username", "未知用户"),
                "ip": contact.get("ip"),
                "tcp_port": contact.get("tcp_port"),
                "last_seen": contact.get("last_seen"),
                "online": False
            }

        for node_id, online_info in online_node_map.items():
            if not node_id:
                continue

            base = merged.get(node_id, {})
            merged[node_id] = {
                **base,
                "node_id": node_id,
                "username": online_info.get("username") or base.get("username", "未知用户"),
                "ip": online_info.get("ip") or base.get("ip"),
                "tcp_port": online_info.get("tcp_port") or base.get("tcp_port"),
                "last_seen": online_info.get("last_seen", base.get("last_seen")),
                "online": True
            }

        return sorted(
            merged.values(),
            key=lambda item: (
                not item.get("online", False),
                item.get("username", "").lower()
            )
        )

    def handle_contact_selected(node):
        print(f"已选择联系人: {node}")
    
    def send_session_key(node):
        peer_info = peer_key_store.get_peer_key(node["node_id"])
        if not peer_info:
            return False, "尚未获取对方公钥"

        try:
            peer_public_key = load_public_key_from_pem_text(peer_info["public_key_pem"])
            session_key = generate_aes_key()
            encrypted_session_key = rsa_encrypt_with_public_key(peer_public_key, session_key)

            session_key_message = build_message(
                message_type=MESSAGE_TYPE_SESSION_KEY,
                sender_id=config["node_id"],
                sender_name=config["username"],
                payload={
                    "encrypted_key": bytes_to_b64(encrypted_session_key)
                }
            )
            data = encode_message(session_key_message)

            success, error = tcp_client.connect_and_send(
                ip=node["ip"],
                port=node["tcp_port"],
                data=data
            )

            if success:
                session_store.set_session_key(node["node_id"], session_key)
                print(f"已向 {node['username']} 发送会话密钥")
                return True, None
            else:
                return False, error

        except Exception as e:
            return False, str(e)

    def send_handshake(node):
        if handshake_store.is_completed(node["node_id"]):
            return True, None

        handshake_message = build_message(
            message_type=MESSAGE_TYPE_HANDSHAKE,
            sender_id=config["node_id"],
            sender_name=config["username"],
            payload={
                "public_key_pem": key_manager.load_public_key_pem_text()
            }
        )
        handshake_data = encode_message(handshake_message)

        success, error = tcp_client.connect_and_send(
            ip=node["ip"],
            port=node["tcp_port"],
            data=handshake_data
        )

        if success:
            handshake_store.mark_completed(node["node_id"])
            print(f"已向 {node['username']} 发送握手消息")
        else:
            print(f"握手发送失败: {error}")

        return success, error
    
    def contact_refresh_loop(stop_event):
        while not stop_event.is_set():
            try:
                merged_contacts = build_merged_contact_list()
                app.update_contact_list(merged_contacts)
            except Exception as e:
                print(f"联系人列表定时刷新失败: {e}")

            time.sleep(CONTACT_REFRESH_INTERVAL)

    def handle_send_message(node, message_text):
        if not handshake_store.is_completed(node["node_id"]):
            handshake_success, handshake_error = send_handshake(node)
            if not handshake_success:
                app.set_status(f"状态：握手失败 - {handshake_error}")
                return

        if not session_store.has_session_key(node["node_id"]):
            session_success, session_error = send_session_key(node)
            if not session_success:
                app.set_status(f"状态：会话密钥发送失败 - {session_error}")
                return

        session_key = session_store.get_session_key(node["node_id"])
        if not session_key:
            app.set_status("状态：未找到会话密钥")
            return

        try:
            nonce, ciphertext = aes_gcm_encrypt(session_key, message_text)
        except Exception as e:
            app.set_status(f"状态：消息加密失败 - {e}")
            return

        encrypted_message = build_message(
            message_type=MESSAGE_TYPE_ENCRYPTED_CHAT,
            sender_id=config["node_id"],
            sender_name=config["username"],
            payload={
                "nonce": bytes_to_b64(nonce),
                "ciphertext": bytes_to_b64(ciphertext)
            }
        )
        data = encode_message(encrypted_message)

        success, error = tcp_client.connect_and_send(
            ip=node["ip"],
            port=node["tcp_port"],
            data=data
        )

        if success:
            print(f"已向 {node['username']} 发送加密消息")
            chat_store.append_message(
                peer_node_id=node["node_id"],
                sender_name=config["username"],
                message_text=message_text
            )
            database.insert_chat_message(
                peer_node_id=node["node_id"],
                sender_name=config["username"],
                message_text=message_text
            )
            app.refresh_current_chat()
            app.clear_message_input()
            app.set_status(f"状态：已加密发送给 {node['username']}")
        else:
            print(f"连接或发送失败: {error}")
            app.set_status(f"状态：发送失败 - {error}")

    def get_unread_counts():
        return unread_store.get_all_counts()

    def clear_unread(peer_node_id):
        unread_store.clear(peer_node_id)

    app = LanP2PMessageApp(
        user_config=config,
        on_contact_selected=handle_contact_selected,
        on_send_message=handle_send_message,
        get_chat_messages=get_chat_messages,
        get_unread_counts=get_unread_counts,
        clear_unread=clear_unread
    )
    merged_contacts = build_merged_contact_list()
    if merged_contacts:
        app.update_contact_list(merged_contacts)

    refresh_stop_event = threading.Event()
    refresh_thread = threading.Thread(
        target=contact_refresh_loop,
        args=(refresh_stop_event,),
        daemon=True
    )
    refresh_thread.start()

    def handle_node_discovered(node_info):
        registry.update_node(node_info)
        database.upsert_contact(
            node_id=node_info["node_id"],
            username=node_info["username"],
            ip=node_info["ip"],
            tcp_port=node_info["tcp_port"]
        )
        merged_nodes = build_merged_contact_list()
        print("发现节点：", node_info)
        app.update_contact_list(merged_nodes)

    def handle_client_connected(client_address):
        print(f"收到TCP连接：{client_address}")

    def handle_message_received(client_address, data):
        print(f"收到来自 {client_address} 的原始消息：{data}")

        try:
            message = decode_message(data)
        except Exception as e:
            print(f"消息解码失败: {e}")
            app.set_status("状态：收到无法解析的消息")
            return

        message_type = message.get("type")

        if message_type == MESSAGE_TYPE_HANDSHAKE:
            sender_id = message.get("sender_id")
            sender_name = message.get("sender_name", "未知用户")
            payload = message.get("payload", {})
            public_key_pem = payload.get("public_key_pem")

            if sender_id and public_key_pem:
                peer_key_store.save_peer_key(
                    node_id=sender_id,
                    username=sender_name,
                    public_key_pem=public_key_pem
                )
                handshake_store.mark_completed(sender_id)
                print(f"已保存 {sender_name} 的公钥")
                app.set_status(f"状态：已收到 {sender_name} 的握手信息")
            else:
                print("握手消息缺少必要字段")

        elif message_type == MESSAGE_TYPE_SESSION_KEY:
            sender_id = message.get("sender_id")
            sender_name = message.get("sender_name", "未知用户")
            payload = message.get("payload", {})
            encrypted_key_b64 = payload.get("encrypted_key")

            if not sender_id or not encrypted_key_b64:
                print("会话密钥消息缺少必要字段")
                return

            try:
                private_key = key_manager.load_private_key()
                encrypted_key = b64_to_bytes(encrypted_key_b64)
                session_key = rsa_decrypt_with_private_key(private_key, encrypted_key)
                session_store.set_session_key(sender_id, session_key)
                print(f"已接收并保存来自 {sender_name} 的会话密钥")
                app.set_status(f"状态：已与 {sender_name} 建立会话密钥")
            except Exception as e:
                print(f"会话密钥解密失败: {e}")
                app.set_status("状态：会话密钥解密失败")

        elif message_type == MESSAGE_TYPE_ENCRYPTED_CHAT:
            sender_id = message.get("sender_id")
            sender_name = message.get("sender_name", "未知用户")
            payload = message.get("payload", {})

            nonce_b64 = payload.get("nonce")
            ciphertext_b64 = payload.get("ciphertext")

            if not sender_id or not nonce_b64 or not ciphertext_b64:
                print("加密消息缺少必要字段")
                app.set_status("状态：收到不完整的加密消息")
                return

            session_key = session_store.get_session_key(sender_id)
            if not session_key:
                print(f"未找到 {sender_name} 的会话密钥")
                app.set_status(f"状态：缺少 {sender_name} 的会话密钥")
                return

            try:
                nonce = b64_to_bytes(nonce_b64)
                ciphertext = b64_to_bytes(ciphertext_b64)
                plaintext = aes_gcm_decrypt(session_key, nonce, ciphertext)

                chat_store.append_message(
                    peer_node_id=sender_id,
                    sender_name=sender_name,
                    message_text=plaintext
                )
                database.insert_chat_message(
                    peer_node_id=sender_id,
                    sender_name=sender_name,
                    message_text=plaintext
                )

                current_selected_node_id = app.get_selected_contact_node_id()

                if current_selected_node_id != sender_id:
                    unread_store.increment(sender_id)
                    app.refresh_contact_list()

                app.refresh_current_chat()
                app.set_status(f"状态：收到来自 {sender_name} 的加密消息")

            except Exception as e:
                print(f"加密消息解密失败: {e}")
                app.set_status("状态：消息解密失败")

        else:
            print(f"暂未处理的消息类型: {message_type}")

    broadcaster = DiscoveryBroadcaster(
        node_id=config["node_id"],
        username=config["username"]
    )
    listener = DiscoveryListener(
        current_node_id=config["node_id"],
        on_node_discovered=handle_node_discovered
    )
    tcp_server = TCPServer(
        on_client_connected=handle_client_connected,
        on_message_received=handle_message_received
    )

    broadcaster.start()
    listener.start()
    tcp_server.start()

    app.run()

    refresh_stop_event.set()

    broadcaster.stop()
    listener.stop()
    tcp_server.stop()


if __name__ == "__main__":
    main()