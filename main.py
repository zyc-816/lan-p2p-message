from app.main_app import LanP2PMessageApp
from storage.config_store import load_config


def main():
    config = load_config()
    print("当前节点配置：", config)
    LanP2PMessageApp(user_config=config).run()


if __name__ == "__main__":
    main()