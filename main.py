from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import NoTransition, ScreenManager

from core.config import APP_TITLE, get_db_path
from core.database import DatabaseManager
from screens.address_form_screen import AddressFormScreen
from screens.home_screen import HomeScreen
from utils.theme import BG_COLOR


class KargoRotaApp(App):
    def build(self):
        self.title = APP_TITLE
        Window.clearcolor = BG_COLOR
        Window.softinput_mode = "below_target"

        db_path = get_db_path(self.user_data_dir)
        self.db = DatabaseManager(db_path)

        self.sm = ScreenManager(transition=NoTransition())
        self.home_screen = HomeScreen(db=self.db, name="home")
        self.form_screen = AddressFormScreen(db=self.db, name="address_form")

        self.sm.add_widget(self.home_screen)
        self.sm.add_widget(self.form_screen)

        Window.bind(on_keyboard=self._on_keyboard)
        return self.sm

    def open_add_form(self):
        self.form_screen.load_delivery(None)
        self.sm.current = "address_form"

    def open_edit_form(self, delivery: dict):
        self.form_screen.load_delivery(delivery)
        self.sm.current = "address_form"

    def go_home(self, refresh: bool = True):
        if refresh:
            self.home_screen.refresh_list()
        self.sm.current = "home"

    def _on_keyboard(self, _window, key, *_args):
        # Android geri tuşu (keycode 27) form ekranındayken ana ekrana döndürür
        if key == 27 and self.sm.current != "home":
            self.go_home(refresh=False)
            return True
        return False


if __name__ == "__main__":
    KargoRotaApp().run()
