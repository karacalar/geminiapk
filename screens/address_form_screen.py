from typing import Optional
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

from core.database import DatabaseManager
from utils.theme import (
    DANGER_COLOR,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    AppTextInput,
    PrimaryButton,
    RoundedCard,
    SecondaryButton,
)


class AddressFormScreen(Screen):
    def __init__(self, db: DatabaseManager, **kwargs):
        super().__init__(**kwargs)
        self.db = db
        self.editing_id: Optional[int] = None
        self._build_ui()

    def _build_ui(self):
        root = BoxLayout(
            orientation="vertical",
            padding=[dp(14), dp(14), dp(14), dp(14)],
            spacing=dp(10),
        )

        self.header_lbl = Label(
            text="Yeni Teslimat Adresi Ekle",
            font_size=dp(20),
            bold=True,
            color=TEXT_PRIMARY,
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(34),
        )
        self.header_lbl.bind(size=self.header_lbl.setter("text_size"))
        root.add_widget(self.header_lbl)

        self.error_lbl = Label(
            text="",
            font_size=dp(13),
            bold=True,
            color=DANGER_COLOR,
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(22),
        )
        self.error_lbl.bind(size=self.error_lbl.setter("text_size"))
        root.add_widget(self.error_lbl)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        form_box = GridLayout(
            cols=1,
            spacing=dp(10),
            size_hint_y=None,
            padding=[0, dp(2), 0, dp(10)],
        )
        form_box.bind(minimum_height=form_box.setter("height"))

        card = RoundedCard(
            orientation="vertical",
            size_hint_y=None,
            height=dp(490),
            padding=[dp(14), dp(14), dp(14), dp(14)],
            spacing=dp(8),
        )

        self.district_input = self._add_field(
            card, "İlçe / Mahalle *", "Örn: Bornova / Kazımdirik Mah."
        )
        self.street_input = self._add_field(
            card, "Cadde / Sokak *", "Örn: Üniversite Cad. veya 372. Sokak"
        )
        self.building_input = self._add_field(
            card, "Bina / Kapı / Daire No *", "Örn: No: 18 Daire: 4"
        )
        self.city_input = self._add_field(
            card, "İl", "Örn: İzmir"
        )
        self.recipient_input = self._add_field(
            card, "Alıcı Adı Soyadı", "Örn: Ahmet Yılmaz"
        )
        self.phone_input = self._add_field(
            card, "Telefon Numarası", "Örn: 05XX XXX XX XX"
        )
        self.note_input = self._add_field(
            card, "Teslimat Notu", "Örn: Kapıda ödeme, zil bozuk, komşuya bırakılabilir"
        )

        form_box.add_widget(card)
        scroll.add_widget(form_box)
        root.add_widget(scroll)

        btn_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(52),
            spacing=dp(10),
        )
        btn_cancel = SecondaryButton(text="Vazgeç")
        btn_cancel.bind(on_release=self._on_cancel)

        btn_save = PrimaryButton(text="Adresi Kaydet")
        btn_save.bind(on_release=self._on_save)

        btn_row.add_widget(btn_cancel)
        btn_row.add_widget(btn_save)
        root.add_widget(btn_row)

        self.add_widget(root)

    def _add_field(self, parent, label_text: str, hint_text: str) -> AppTextInput:
        lbl = Label(
            text=label_text,
            font_size=dp(12),
            bold=True,
            color=TEXT_SECONDARY,
            halign="left",
            valign="bottom",
            size_hint_y=None,
            height=dp(18),
        )
        lbl.bind(size=lbl.setter("text_size"))
        inp = AppTextInput(
            hint_text=hint_text,
            size_hint_y=None,
            height=dp(40),
        )
        parent.add_widget(lbl)
        parent.add_widget(inp)
        return inp

    def load_delivery(self, delivery: Optional[dict]):
        self.error_lbl.text = ""
        if delivery is None:
            self.editing_id = None
            self.header_lbl.text = "Yeni Teslimat Adresi Ekle"
            self.district_input.text = ""
            self.street_input.text = ""
            self.building_input.text = ""
            self.city_input.text = ""
            self.recipient_input.text = ""
            self.phone_input.text = ""
            self.note_input.text = ""
        else:
            self.editing_id = int(delivery["id"])
            self.header_lbl.text = f"Durak #{delivery['stop_order']} Düzenle"
            self.district_input.text = delivery.get("district", "")
            self.street_input.text = delivery.get("street", "")
            self.building_input.text = delivery.get("building_no", "")
            self.city_input.text = delivery.get("city", "")
            self.recipient_input.text = delivery.get("recipient_name", "")
            self.phone_input.text = delivery.get("phone", "")
            self.note_input.text = delivery.get("note", "")

    def _on_cancel(self, _instance):
        App.get_running_app().go_home(refresh=False)

    def _on_save(self, _instance):
        district = self.district_input.text.strip()
        street = self.street_input.text.strip()
        building_no = self.building_input.text.strip()
        city = self.city_input.text.strip()
        recipient = self.recipient_input.text.strip()
        phone = self.phone_input.text.strip()
        note = self.note_input.text.strip()

        if not district or not street or not building_no:
            self.error_lbl.text = "Lütfen İlçe/Mahalle, Cadde/Sokak ve Kapı No alanlarını doldurun."
            return

        if self.editing_id is None:
            self.db.add_delivery(
                district=district,
                street=street,
                building_no=building_no,
                city=city,
                recipient_name=recipient,
                phone=phone,
                note=note,
            )
        else:
            self.db.update_delivery(
                delivery_id=self.editing_id,
                district=district,
                street=street,
                building_no=building_no,
                city=city,
                recipient_name=recipient,
                phone=phone,
                note=note,
            )

        App.get_running_app().go_home(refresh=True)
