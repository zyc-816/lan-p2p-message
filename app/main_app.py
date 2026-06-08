from kivy.app import App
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

LabelBase.register(name=FONT_NAME, fn_regular=FONT_PATH)


class LanP2PMessageRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.spacing = SPACE_1
        self.padding = SPACE_1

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

        user_a = Button(
            text="示例联系人 A",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_CONTACT,
            background_normal="",
            background_color=BUTTON_BG_ALT,
            color=TEXT_PRIMARY
        )

        user_b = Button(
            text="示例联系人 B",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_CONTACT,
            background_normal="",
            background_color=BUTTON_BG_ALT,
            color=TEXT_PRIMARY
        )

        left_panel.add_widget(title)
        left_panel.add_widget(user_a)
        left_panel.add_widget(user_b)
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

        header = Label(
            text="当前会话",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_HEADER,
            color=TEXT_PRIMARY,
            bold=True,
            halign="left",
            valign="middle"
        )
        header.bind(size=self._update_text_size)

        self.chat_history = Label(
            text="欢迎使用 lan-p2p-message",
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

        status_bar = Label(
            text="状态：未连接",
            font_name=FONT_NAME,
            size_hint=(1, None),
            height=HEIGHT_STATUS,
            color=TEXT_MUTED,
            halign="left",
            valign="middle"
        )
        status_bar.bind(size=self._update_text_size)

        right_panel.add_widget(header)
        right_panel.add_widget(chat_area)
        right_panel.add_widget(input_panel)
        right_panel.add_widget(status_bar)

        self.add_widget(right_panel)

    def _update_rect(self, instance, value):
        instance.bg_rect.pos = instance.pos
        instance.bg_rect.size = instance.size

    def _update_text_size(self, instance, value):
        instance.text_size = value

    def _update_chat_text_size(self, instance, value):
        instance.text_size = (value[0], None)

    def send_local_message(self, instance):
        message = self.message_input.text.strip()
        if not message:
            return

        current_text = self.chat_history.text.strip()
        if current_text:
            self.chat_history.text = f"{current_text}\n我: {message}"
        else:
            self.chat_history.text = f"我: {message}"

        self.message_input.text = ""


class LanP2PMessageApp(App):
    def build(self):
        self.title = "lan-p2p-message"
        return LanP2PMessageRoot()