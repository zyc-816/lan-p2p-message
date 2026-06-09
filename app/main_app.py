from functools import partial

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from kivy.uix.widget import Widget

from datetime import datetime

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
    def __init__(
        self,
        user_config,
        on_contact_selected=None,
        on_send_message=None,
        get_chat_messages=None,
        get_unread_counts=None,
        clear_unread=None,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.user_config = user_config
        self.on_contact_selected = on_contact_selected
        self.on_send_message = on_send_message
        self.get_chat_messages = get_chat_messages
        self.get_unread_counts = get_unread_counts
        self.clear_unread = clear_unread
        self.selected_contact = None
        self.latest_nodes = []

        self.orientation = "horizontal"
        self.spacing = SPACE_1
        self.padding = SPACE_1

        self.status_bar = None
        self.chat_header = None
        self.chat_scroll = None
        self.chat_message_container = None
        self.current_user_label = None
        self.username_input = None
        self.contact_list_container = None
        self.message_input = None
        self.send_button = None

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

        self.chat_message_container = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(8),
            padding=[0, dp(4), 0, dp(4)]
        )
        self.chat_message_container.bind(
            minimum_height=self.chat_message_container.setter("height")
        )

        self.chat_scroll = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False,
            do_scroll_y=True
        )

        chat_area = BoxLayout(
            orientation="vertical",
            padding=SPACE_14,
            size_hint=(1, 0.78)
        )
        with chat_area.canvas.before:
            Color(*CARD_BG)
            chat_area.bg_rect = Rectangle(pos=chat_area.pos, size=chat_area.size)
        chat_area.bind(pos=self._update_rect, size=self._update_rect)

        self.chat_scroll.add_widget(self.chat_message_container)
        chat_area.add_widget(self.chat_scroll)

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
        self.message_input.bind(on_text_validate=self.handle_send_message)

        self.send_button = Button(
            text="发送",
            font_name=FONT_NAME,
            size_hint=(0.18, 1),
            background_normal="",
            background_color=BUTTON_BG,
            color=WHITE
        )
        self.send_button.bind(on_press=self.handle_send_message)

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

    def _format_message_time(self, created_at):
        if not created_at:
            return ""

        try:
            dt = datetime.fromisoformat(created_at)
            return dt.strftime("%H:%M:%S")
        except Exception:
            try:
                dt = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
                return dt.strftime("%H:%M:%S")
            except Exception:
                return str(created_at)

    def _create_message_bubble(self, sender_name, message_text, created_at=None):
        is_self = sender_name == self.user_config["username"]
        time_text = self._format_message_time(created_at)

        outer = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            padding=[0, dp(4), 0, dp(4)]
        )
        outer.bind(minimum_height=outer.setter("height"))

        if is_self:
            outer.add_widget(Widget(size_hint_x=0.20))
            bubble_bg = (0.20, 0.45, 0.85, 1)
            sender_color = (0.90, 0.95, 1.0, 1)
            message_color = WHITE
            time_color = (0.88, 0.92, 0.98, 1)
        else:
            bubble_bg = (0.18, 0.19, 0.22, 1)
            sender_color = TEXT_SECONDARY
            message_color = TEXT_PRIMARY
            time_color = TEXT_MUTED

        bubble_container = BoxLayout(
            orientation="vertical",
            size_hint=(0.80, None),
            padding=[dp(12), dp(8), dp(12), dp(8)],
            spacing=dp(4)
        )
        bubble_container.bind(minimum_height=bubble_container.setter("height"))

        with bubble_container.canvas.before:
            Color(*bubble_bg)
            bubble_container.bg_rect = Rectangle(
                pos=bubble_container.pos,
                size=bubble_container.size
            )
        bubble_container.bind(pos=self._update_rect, size=self._update_rect)

        sender_label = Label(
            text=sender_name,
            font_name=FONT_NAME,
            color=sender_color,
            size_hint_y=None,
            height=dp(18),
            halign="left",
            valign="middle"
        )
        sender_label.bind(size=self._update_text_size)

        message_label = Label(
            text=message_text,
            font_name=FONT_NAME,
            color=message_color,
            size_hint_y=None,
            halign="left",
            valign="top"
        )
        message_label.bind(
            width=self._update_message_label_wrap,
            texture_size=self._update_message_label_height
        )

        time_label = Label(
            text=time_text,
            font_name=FONT_NAME,
            color=time_color,
            size_hint_y=None,
            height=dp(16),
            halign="right",
            valign="middle"
        )
        time_label.bind(size=self._update_text_size)

        bubble_container.add_widget(sender_label)
        bubble_container.add_widget(message_label)
        bubble_container.add_widget(time_label)

        if is_self:
            outer.add_widget(bubble_container)
        else:
            outer.add_widget(bubble_container)
            outer.add_widget(Widget(size_hint_x=0.20))

        return outer
    
    def _update_message_label_wrap(self, instance, value):
        instance.text_size = (value, None)

    def _update_message_label_height(self, instance, value):
        instance.height = max(value[1], dp(24))

    def save_username(self, instance):
        new_username = self.username_input.text.strip()
        if not new_username:
            self.set_status("状态：用户名不能为空")
            return

        self.user_config = update_username(new_username)
        self.current_user_label.text = f"当前用户：{self.user_config['username']}"
        self.set_status("状态：用户名已保存")

    def handle_send_message(self, instance):
        if not self.selected_contact:
            self.set_status("状态：请先选择联系人")
            return

        message_text = self.message_input.text.strip()
        if not message_text:
            self.set_status("状态：消息不能为空")
            return

        if self.on_send_message:
            self.on_send_message(self.selected_contact, message_text)

    def update_contact_list(self, nodes):
        self.latest_nodes = nodes
        Clock.schedule_once(lambda dt: self._render_contact_list(nodes))

    def _render_contact_list(self, nodes):
        self.contact_list_container.clear_widgets()

        deduplicated = {}
        for node in nodes:
            node_id = node.get("node_id")
            if not node_id:
                continue

            existing = deduplicated.get(node_id)

            if existing is None:
                deduplicated[node_id] = dict(node)
            else:
                existing_online = existing.get("online", False)
                current_online = node.get("online", False)

                if current_online and not existing_online:
                    deduplicated[node_id] = dict(node)
                elif current_online == existing_online:
                    deduplicated[node_id] = dict(node)

        nodes = list(deduplicated.values())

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

        unread_counts = self.get_unread_counts() if self.get_unread_counts else {}

        sorted_nodes = sorted(
            nodes,
            key=lambda item: (
                unread_counts.get(item["node_id"], 0) == 0,
                not item.get("online", False),
                item.get("username", "").lower()
            )
        )

        for node in sorted_nodes:
            unread = unread_counts.get(node["node_id"], 0)

            status_text = "在线" if node.get("online", False) else "离线"
            ip_text = node.get("ip") or "未知IP"
            button_text = f"[{status_text}] {node['username']} ({ip_text})"

            if unread > 0:
                button_text += f"  [未读: {unread}]"

            is_selected = (
                self.selected_contact is not None
                and self.selected_contact["node_id"] == node["node_id"]
            )

            if is_selected:
                button_color = (0.22, 0.50, 0.90, 1)
                text_color = WHITE
            else:
                button_color = BUTTON_BG_ALT if node.get("online", False) else (0.12, 0.12, 0.12, 1)
                text_color = TEXT_PRIMARY if node.get("online", False) else TEXT_MUTED

            button = Button(
                text=button_text,
                font_name=FONT_NAME,
                size_hint=(1, None),
                height=HEIGHT_CONTACT,
                background_normal="",
                background_color=button_color,
                color=text_color
            )
            button.bind(on_press=partial(self.select_contact, node))
            self.contact_list_container.add_widget(button)

    def refresh_contact_list(self):
        Clock.schedule_once(lambda dt: self._render_contact_list(self.latest_nodes))

    def select_contact(self, node, instance):
        self.selected_contact = node
        self.chat_header.text = f"当前会话：{node['username']}"

        if self.clear_unread:
            self.clear_unread(node["node_id"])

        self.refresh_contact_list()
        self.refresh_current_chat()
        self.set_status(f"状态：已选择联系人 {node['username']}")

        if self.on_contact_selected:
            self.on_contact_selected(node)

    def refresh_current_chat(self):
        Clock.schedule_once(lambda dt: self._refresh_current_chat())

    def scroll_chat_to_bottom(self):
        Clock.schedule_once(lambda dt: self._scroll_chat_to_bottom(), 0.05)

    def _scroll_chat_to_bottom(self):
        if self.chat_scroll:
            self.chat_scroll.scroll_y = 0

    def _refresh_current_chat(self):
        self.chat_message_container.clear_widgets()

        if not self.selected_contact:
            self.chat_message_container.add_widget(
                Label(
                    text="欢迎使用 lan-p2p-message\n请选择一个联系人开始聊天",
                    font_name=FONT_NAME,
                    color=TEXT_SECONDARY,
                    size_hint_y=None,
                    height=dp(80),
                    halign="center",
                    valign="middle"
                )
            )
            self.scroll_chat_to_bottom()
            return

        if not self.get_chat_messages:
            self.chat_message_container.add_widget(
                Label(
                    text="暂无聊天记录",
                    font_name=FONT_NAME,
                    color=TEXT_MUTED,
                    size_hint_y=None,
                    height=dp(40)
                )
            )
            self.scroll_chat_to_bottom()
            return

        messages = self.get_chat_messages(self.selected_contact["node_id"])

        if not messages:
            self.chat_message_container.add_widget(
                Label(
                    text="暂无聊天记录",
                    font_name=FONT_NAME,
                    color=TEXT_MUTED,
                    size_hint_y=None,
                    height=dp(40)
                )
            )
            self.scroll_chat_to_bottom()
            return

        for item in messages:
            sender_name = item["sender_name"]
            message_text = item["message_text"]
            created_at = item.get("created_at")
            bubble = self._create_message_bubble(sender_name, message_text, created_at)
            self.chat_message_container.add_widget(bubble)

        self.scroll_chat_to_bottom()

    def get_selected_contact_node_id(self):
        if not self.selected_contact:
            return None
        return self.selected_contact["node_id"]

    def clear_message_input(self):
        Clock.schedule_once(lambda dt: self._clear_message_input())

    def _clear_message_input(self):
        self.message_input.text = ""

    def set_status(self, text):
        Clock.schedule_once(lambda dt: self._set_status(text))

    def _set_status(self, text):
        self.status_bar.text = text


class LanP2PMessageApp(App):
    def __init__(
        self,
        user_config,
        on_contact_selected=None,
        on_send_message=None,
        get_chat_messages=None,
        get_unread_counts=None,
        clear_unread=None,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.user_config = user_config
        self.on_contact_selected = on_contact_selected
        self.on_send_message = on_send_message
        self.get_chat_messages = get_chat_messages
        self.get_unread_counts = get_unread_counts
        self.clear_unread = clear_unread
        self.root_widget = None

    def build(self):
        self.title = "lan-p2p-message"
        self.root_widget = LanP2PMessageRoot(
            user_config=self.user_config,
            on_contact_selected=self.on_contact_selected,
            on_send_message=self.on_send_message,
            get_chat_messages=self.get_chat_messages,
            get_unread_counts=self.get_unread_counts,
            clear_unread=self.clear_unread
        )
        return self.root_widget

    def update_contact_list(self, nodes):
        if self.root_widget:
            self.root_widget.update_contact_list(nodes)

    def refresh_contact_list(self):
        if self.root_widget:
            self.root_widget.refresh_contact_list()

    def refresh_current_chat(self):
        if self.root_widget:
            self.root_widget.refresh_current_chat()

    def get_selected_contact_node_id(self):
        if self.root_widget:
            return self.root_widget.get_selected_contact_node_id()
        return None

    def clear_message_input(self):
        if self.root_widget:
            self.root_widget.clear_message_input()

    def set_status(self, text):
        if self.root_widget:
            self.root_widget.set_status(text)