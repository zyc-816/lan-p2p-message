from functools import partial

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

from app.theme import (
    BUTTON_BG,
    BUTTON_BG_ALT,
    CARD_BG,
    CONTENT_BG,
    FONT_NAME,
    FONT_PATH,
    HEIGHT_CONTACT,
    HEIGHT_HEADER,
    HEIGHT_STATUS,
    INPUT_BG,
    SIDEBAR_BG,
    SPACE_1,
    SPACE_10,
    SPACE_12,
    SPACE_14,
    SPACE_16,
    TEXT_HINT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WHITE,
)
from storage.config_store import update_username

LabelBase.register(name=FONT_NAME, fn_regular=FONT_PATH)


class LanP2PMessageRoot(BoxLayout):
    def __init__(self, user_config, on_contact_selected=None, **kwargs):
        super().__init__(**kwargs)
        self.user_config = user_config
        self.on_contact_selected = on_contact_selected

        self.orientation = "horizontal"
        self.spacing = SPACE_1
        self.padding = SPACE_1

        self.status_bar = None
        self.chat_header = None
        self.chat_history = None
        self.current_user_label = None
        self.username_input = None
        self.contact_list_container = None

        self.build_left_panel()
        self.build_right_panel()

    def build_left_panel(self):
        left_panel = BoxLayout(
            orientation="vertical",
            size_hint=(0.28, 1),
            padding=SPACE_12,
            spacing=SPACE_10
        )
        with left_panel.canvas.before:
            Color(*SIDEBAR_BG)
            left_panel.bg_rect = Rectangle(pos=left_panel.pos, size=left_panel.size)
        left_panel.bind(pos=self._update_rect, size=self._update_rect)

        title = Label(
            text="在线联系人",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_HEADER,
            color=TEXT_PRIMARY,
            bold=True
        )

        self.current_user_label = Label(
            text=f"当前用户：{self.user_config['username']}",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_HEADER,
            color=TEXT_SECONDARY
        )

        self.username_input = TextInput(
            text=self.user_config["username"],
            multiline=False,
            font_name=FONT_NAME,
            background_normal="",
            background_active="",
            background_color=INPUT_BG,
            foreground_color=TEXT_PRIMARY,
            hint_text_color=TEXT_HINT,
            cursor_color=TEXT_PRIMARY,
            hint_text="输入新的用户名"
        )

        save_button = Button(
            text="保存用户名",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_CONTACT,
            background_normal="",
            background_color=BUTTON_BG,
            color=WHITE
        )
        save_button.bind(on_press=self.save_username)

        self.contact_list_container = BoxLayout(
            orientation="vertical",
            spacing=SPACE_10,
            size_hint=(1, None)
        )
        self.contact_list_container.bind(
            minimum_height=self.contact_list_container.setter("height")
        )

        self.contact_list_container.add_widget(
            Label(
                text="暂无在线联系人",
                font_name=FONT_NAME,
                size_hint=(1, None),
                height=HEIGHT_CONTACT,
                color=TEXT_MUTED
            )
        )

        left_panel.add_widget(title)
        left_panel.add_widget(self.current_user_label)
        left_panel.add_widget(self.username_input)
        left_panel.add_widget(save_button)
        left_panel.add_widget(self.contact_list_container)
        left_panel.add_widget(Label())

        self.add_widget(left_panel)

    def build_right_panel(self):
        right_panel = BoxLayout(
            orientation="vertical",
            size_hint=(0.72, 1),
            padding=SPACE_16,
            spacing=SPACE_12
        )
        with right_panel.canvas.before:
            Color(*CONTENT_BG)
            right_panel.bg_rect = Rectangle(pos=right_panel.pos, size=right_panel.size)
        right_panel.bind(pos=self._update_rect, size=self._update_rect)

        self.chat_header = Label(
            text="当前会话：未选择联系人",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_HEADER,
            color=TEXT_PRIMARY,
            bold=True,
            halign="left",
            valign="middle"
        )
        self.chat_header.bind(size=self._update_text_size)

        self.chat_history = Label(
            text=f"欢迎使用 lan-p2p-message\n当前身份：{self.user_config['username']}",
            font_name=FONT_NAME,
            color=TEXT_SECONDARY,
            halign="left",
            valign="top"
        )
        self.chat_history.bind(size=self._update_chat_text_size)

        chat_area = BoxLayout(
            orientation="vertical",
            padding=SPACE_14,
            size_hint=(1, 0.78)
        )
        with chat_area.canvas.before:
            Color(*CARD_BG)
            chat_area.bg_rect = Rectangle(pos=chat_area.pos, size=chat_area.size)
        chat_area.bind(pos=self._update_rect, size=self._update_rect)
        chat_area.add_widget(self.chat_history)

        input_panel = BoxLayout(
            orientation="horizontal",
            size_hint=(1, 0.14),
            spacing=SPACE_10
        )

        self.message_input = TextInput(
            hint_text="输入消息后按回车或点击发送",
            multiline=False,
            font_name=FONT_NAME,
            background_normal="",
            background_active="",
            background_color=INPUT_BG,
            foreground_color=TEXT_PRIMARY,
            hint_text_color=TEXT_HINT,
            cursor_color=TEXT_PRIMARY,
            padding=[SPACE_12, SPACE_12, SPACE_12, SPACE_12]
        )
        self.message_input.bind(on_text_validate=self.send_local_message)

        self.send_button = Button(
            text="发送",
            font_name=FONT_NAME,
            size_hint=(0.18, 1),
            background_normal="",
            background_color=BUTTON_BG,
            color=WHITE
        )
        self.send_button.bind(on_press=self.send_local_message)

        input_panel.add_widget(self.message_input)
        input_panel.add_widget(self.send_button)

        self.status_bar = Label(
            text=f"状态：就绪 | 节点 ID：{self.user_config['node_id'][:8]}...",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_STATUS,
            color=TEXT_MUTED,
            halign="left",
            valign="middle"
        )
        self.status_bar.bind(size=self._update_text_size)

        right_panel.add_widget(self.chat_header)
        right_panel.add_widget(chat_area)
        right_panel.add_widget(input_panel)
        right_panel.add_widget(self.status_bar)

        self.add_widget(right_panel)

    def _update_rect(self, instance, value):
        instance.bg_rect.pos = instance.pos
        instance.bg_rect.size = instance.size

    def _update_text_size(self, instance, value):
        instance.text_size = value

    def _update_chat_text_size(self, instance, value):
        instance.text_size = (value[0], None)

    def save_username(self, instance):
        new_username = self.username_input.text.strip()
        if not new_username:
            self.status_bar.text = "状态：用户名不能为空"
            return

        self.user_config = update_username(new_username)
        self.current_user_label.text = f"当前用户：{self.user_config['username']}"
        self.chat_history.text = f"欢迎使用 lan-p2p-message\n当前身份：{self.user_config['username']}"
        self.status_bar.text = "状态：用户名已保存"

    def send_local_message(self, instance):
        message = self.message_input.text.strip()
        if not message:
            return

        current_text = self.chat_history.text.strip()
        new_line = f"{self.user_config['username']}: {message}"

        if current_text:
            self.chat_history.text = f"{current_text}\n{new_line}"
        else:
            self.chat_history.text = new_line

        self.message_input.text = ""
        self.status_bar.text = "状态：本地消息已发送"

    def update_contact_list(self, nodes):
        Clock.schedule_once(lambda dt: self._render_contact_list(nodes))

    def _render_contact_list(self, nodes):
        self.contact_list_container.clear_widgets()

        if not nodes:
            self.contact_list_container.add_widget(
                Label(
                    text="暂无在线联系人",
                    font_name=FONT_NAME,
                    size_hint=(1, None),
                    height=HEIGHT_CONTACT,
                    color=TEXT_MUTED
                )
            )
            return

        sorted_nodes = sorted(nodes, key=lambda item: item.get("username", ""))

        for node in sorted_nodes:
            button = Button(
                text=f"{node['username']} ({node['ip']})",
                font_name=FONT_NAME,
                size_hint=(1, None),
                height=HEIGHT_CONTACT,
                background_normal="",
                background_color=BUTTON_BG_ALT,
                color=TEXT_PRIMARY
            )
            button.bind(on_press=partial(self.select_contact, node))
            self.contact_list_container.add_widget(button)

    def select_contact(self, node, instance):
        self.chat_header.text = f"当前会话：{node['username']}"
        self.status_bar.text = f"状态：正在连接 {node['ip']}:{node['tcp_port']}"
        if self.on_contact_selected:
            self.on_contact_selected(node)


class LanP2PMessageApp(App):
    def __init__(self, user_config, on_contact_selected=None, **kwargs):
        super().__init__(**kwargs)
        self.user_config = user_config
        self.on_contact_selected = on_contact_selected
        self.root_widget = None

    def build(self):
        self.title = "lan-p2p-message"
        self.root_widget = LanP2PMessageRoot(
            user_config=self.user_config,
            on_contact_selected=self.on_contact_selected
        )
        return self.root_widget

    def update_contact_list(self, nodes):
        if self.root_widget:
            self.root_widget.update_contact_list(nodes)