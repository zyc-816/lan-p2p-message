from app.main_app import LanP2PMessageApp
from discovery.broadcaster import DiscoveryBroadcaster
from discovery.listener import DiscoveryListener
from discovery.node_registry import NodeRegistry
from storage.config_store import load_config


def main():
    config = load_config()
    print("当前节点配置：", config)

    registry = NodeRegistry()

    def handle_node_discovered(node_info):
        registry.update_node(node_info)
        print("发现节点：", node_info)

    broadcaster = DiscoveryBroadcaster(
        node_id=config["node_id"],
        username=config["username"]
    )
    listener = DiscoveryListener(
        current_node_id=config["node_id"],
        on_node_discovered=handle_node_discovered
    )

    broadcaster.start()
    listener.start()

    LanP2PMessageApp(user_config=config).run()

    broadcaster.stop()
    listener.stop()


if __name__ == "__main__":
    main()