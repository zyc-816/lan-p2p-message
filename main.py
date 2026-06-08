from app.main_app import LanP2PMessageApp
from common.protocol import build_message, encode_message
from common.constants import MESSAGE_TYPE_CHAT
from discovery.broadcaster import DiscoveryBroadcaster
from discovery.listener import DiscoveryListener
from discovery.node_registry import NodeRegistry
from network.tcp_client import TCPClient
from network.tcp_server import TCPServer
from storage.config_store import load_config


def main():
    config = load_config()
    print("当前节点配置：", config)

    registry = NodeRegistry()
    tcp_client = TCPClient()

    def handle_contact_selected(node):
        test_message = build_message(
            message_type=MESSAGE_TYPE_CHAT,
            sender_id=config["node_id"],
            sender_name=config["username"],
            payload={"text": "这是一条TCP测试消息"}
        )
        data = encode_message(test_message)
        success, error = tcp_client.connect_and_send(
            ip=node["ip"],
            port=node["tcp_port"],
            data=data
        )

        if success:
            print(f"已向 {node['username']} 发送TCP测试消息")
        else:
            print(f"连接或发送失败: {error}")

    app = LanP2PMessageApp(
        user_config=config,
        on_contact_selected=handle_contact_selected
    )

    def handle_node_discovered(node_info):
        registry.update_node(node_info)
        nodes = registry.get_nodes()
        print("发现节点：", node_info)
        app.update_contact_list(nodes)

    def handle_client_connected(client_address):
        print(f"收到TCP连接：{client_address}")

    def handle_message_received(client_address, data):
        print(f"收到来自 {client_address} 的原始消息：{data}")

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

    broadcaster.stop()
    listener.stop()
    tcp_server.stop()


if __name__ == "__main__":
    main()