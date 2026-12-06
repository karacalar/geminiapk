from kivy.graphics import Color, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput

# Gün ışığında yüksek okunabilirlik sağlayan renk paleti
BG_COLOR = (0.945, 0.961, 0.976, 1)         # #F1F5F9
CARD_COLOR = (1.0, 1.0, 1.0, 1)             # #FFFFFF
CARD_MUTED_COLOR = (0.969, 0.980, 0.988, 1) # #F8FAFC
PRIMARY_COLOR = (0.145, 0.388, 0.922, 1)    # #2563EB
PRIMARY_DOWN = (0.114, 0.306, 0.847, 1)     # #1D4ED8
SECONDARY_BG = (0.886, 0.910, 0.941, 1)     # #E2E8F0
SECONDARY_DOWN = (0.796, 0.835, 0.882, 1)   # #CBD5E1
SUCCESS_COLOR = (0.086, 0.639, 0.290, 1)    # #16A34A
SUCCESS_DOWN = (0.067, 0.502, 0.227, 1)     # #15803D
DANGER_COLOR = (0.863, 0.149, 0.149, 1)     # #DC2626
DANGER_DOWN = (0.725, 0.110, 0.110, 1)      # #B91C1C
TEXT_PRIMARY = (0.059, 0.090, 0.165, 1)     # #0F172A
TEXT_SECONDARY = (0.278, 0.333, 0.412, 1)   # #475569
TEXT_MUTED = (0.580, 0.639, 0.722, 1)       # #94A3B8
BORDER_COLOR = (0.820, 0.855, 0.898, 1)     # #D1DAE5


class RoundedCard(BoxLayout):
    def __init__(self, is_muted: bool = False, **kwargs):
        super().__init__(**kwargs)
        bg = CARD_MUTED_COLOR if is_muted else CARD_COLOR
        with self.canvas.before:
            Color(*bg)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])
            Color(*BORDER_COLOR)
            self._border = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(12)),
                width=1.05,
            )
        self.bind(pos=self._update_canvas, size=self._update_canvas)

    def _update_canvas(self, *_args):
        self._bg.pos = self.pos
        self._bg.size = self.size
        self._border.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(12))


class _RoundedActionButton(Button):
    normal_rgba = PRIMARY_COLOR
    down_rgba = PRIMARY_DOWN
    text_rgba = (1, 1, 1, 1)

    def __init__(self, **kwargs):
        font_size = kwargs.pop("font_size", dp(15))
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = self.text_rgba
        self.bold = True
        self.font_size = font_size

        with self.canvas.before:
            self._color_instr = Color(*self.normal_rgba)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(10)])

        self.bind(pos=self._update_rect, size=self._update_rect, state=self._update_state)

    def _update_rect(self, *_args):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def _update_state(self, _instance, state):
        self._color_instr.rgba = self.down_rgba if state == "down" else self.normal_rgba


class PrimaryButton(_RoundedActionButton):
    normal_rgba = PRIMARY_COLOR
    down_rgba = PRIMARY_DOWN
    text_rgba = (1, 1, 1, 1)


class SecondaryButton(_RoundedActionButton):
    normal_rgba = SECONDARY_BG
    down_rgba = SECONDARY_DOWN
    text_rgba = TEXT_PRIMARY


class SuccessButton(_RoundedActionButton):
    normal_rgba = SUCCESS_COLOR
    down_rgba = SUCCESS_DOWN
    text_rgba = (1, 1, 1, 1)


class DangerButton(_RoundedActionButton):
    normal_rgba = DANGER_COLOR
    down_rgba = DANGER_DOWN
    text_rgba = (1, 1, 1, 1)


class FilterChipButton(Button):
    def __init__(self, active: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.bold = True
        self.font_size = dp(13)

        with self.canvas.before:
            self._color_instr = Color(*PRIMARY_COLOR)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(9)])

        self.bind(pos=self._update_rect, size=self._update_rect)
        self.set_active(active)

    def _update_rect(self, *_args):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def set_active(self, active: bool):
        if active:
            self._color_instr.rgba = PRIMARY_COLOR
            self.color = (1, 1, 1, 1)
        else:
            self._color_instr.rgba = SECONDARY_BG
            self.color = TEXT_SECONDARY


class AppTextInput(TextInput):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.multiline = False
        self.background_normal = ""
        self.background_active = ""
        self.background_color = (1, 1, 1, 1)
        self.foreground_color = TEXT_PRIMARY
        self.hint_text_color = TEXT_MUTED
        self.cursor_color = PRIMARY_COLOR
        self.font_size = dp(14)
        self.padding = [dp(12), dp(10), dp(12), dp(10)]
