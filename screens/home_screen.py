from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

from core.config import APP_TITLE, PHASE_LABEL
from core.database import DatabaseManager
from utils.theme import (
    DANGER_COLOR,
    PRIMARY_COLOR,
    SUCCESS_COLOR,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    AppTextInput,
    DangerButton,
    FilterChipButton,
    PrimaryButton,
    RoundedCard,
    SecondaryButton,
    SuccessButton,
)


class HomeScreen(Screen):
    def __init__(self, db: DatabaseManager, **kwargs):
        super().__init__(**kwargs)
        self.db = db
        self.current_filter = "all"
        self.search_text = ""
        self._build_ui()
        self.refresh_list()

    def _build_ui(self):
        root = BoxLayout(
            orientation="vertical",
            padding=[dp(14), dp(14), dp(14), dp(14)],
            spacing=dp(10),
        )

        # Üst Başlık ve İstatistik Kartı
        top_card = RoundedCard(
            orientation="vertical",
            size_hint_y=None,
            height=dp(106),
            padding=[dp(14), dp(10), dp(14), dp(10)],
            spacing=dp(6),
        )

        title_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(28))
        title_lbl = Label(
            text=APP_TITLE,
            font_size=dp(21),
            bold=True,
            color=TEXT_PRIMARY,
            halign="left",
            valign="middle",
        )
        title_lbl.bind(size=title_lbl.setter("text_size"))

        phase_lbl = Label(
            text=PHASE_LABEL,
            font_size=dp(11),
            bold=True,
            color=PRIMARY_COLOR,
            halign="right",
            valign="middle",
        )
        phase_lbl.bind(size=phase_lbl.setter("text_size"))

        title_row.add_widget(title_lbl)
        title_row.add_widget(phase_lbl)
        top_card.add_widget(title_row)

        stats_row = BoxLayout(orientation="horizontal", spacing=dp(8))
        self.total_lbl = self._make_stat_label("Toplam: 0", TEXT_PRIMARY)
        self.pending_lbl = self._make_stat_label("Bekleyen: 0", PRIMARY_COLOR)
        self.delivered_lbl = self._make_stat_label("Teslim: 0", SUCCESS_COLOR)

        stats_row.add_widget(self.total_lbl)
        stats_row.add_widget(self.pending_lbl)
        stats_row.add_widget(self.delivered_lbl)
        top_card.add_widget(stats_row)
        root.add_widget(top_card)

        # Arama Kutusu
        self.search_input = AppTextInput(
            hint_text="Mahalle, sokak, kapı no veya alıcı ara...",
            size_hint_y=None,
            height=dp(42),
        )
        self.search_input.bind(text=self._on_search_changed)
        root.add_widget(self.search_input)

        # Filtre Sekmeleri
        filter_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(36),
            spacing=dp(8),
        )
        self.chip_all = FilterChipButton(text="Tümü", active=True)
        self.chip_pending = FilterChipButton(text="Bekleyen", active=False)
        self.chip_delivered = FilterChipButton(text="Teslim Edildi", active=False)

        self.chip_all.bind(on_release=lambda *_: self._set_filter("all"))
        self.chip_pending.bind(on_release=lambda *_: self._set_filter("pending"))
        self.chip_delivered.bind(on_release=lambda *_: self._set_filter("delivered"))

        filter_row.add_widget(self.chip_all)
        filter_row.add_widget(self.chip_pending)
        filter_row.add_widget(self.chip_delivered)
        root.add_widget(filter_row)

        # Durum Mesaj Şeridi
        self.banner_lbl = Label(
            text="Teslimat adreslerini tek tek ekleyin; Faz 2 ile otomatik rota sıralaması eklenecek.",
            font_size=dp(12),
            color=TEXT_SECONDARY,
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(22),
        )
        self.banner_lbl.bind(size=self.banner_lbl.setter("text_size"))
        root.add_widget(self.banner_lbl)

        # Kaydırılabilir Teslimat Listesi
        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        self.list_layout = GridLayout(
            cols=1,
            spacing=dp(10),
            size_hint_y=None,
            padding=[0, dp(2), 0, dp(6)],
        )
        self.list_layout.bind(minimum_height=self.list_layout.setter("height"))
        self.scroll.add_widget(self.list_layout)
        root.add_widget(self.scroll)

        # Alt Sabit Butonlar
        bottom_bar = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(52),
            spacing=dp(10),
        )
        btn_add = PrimaryButton(text="+ Adres Ekle")
        btn_add.bind(on_release=self._on_add_clicked)

        btn_route = SecondaryButton(text="Rotayı Oluştur (Faz 2)")
        btn_route.bind(on_release=self._on_route_clicked)

        bottom_bar.add_widget(btn_add)
        bottom_bar.add_widget(btn_route)
        root.add_widget(bottom_bar)

        self.add_widget(root)

    def _make_stat_label(self, text: str, color) -> Label:
        lbl = Label(
            text=text,
            font_size=dp(14),
            bold=True,
            color=color,
            halign="center",
            valign="middle",
        )
        lbl.bind(size=lbl.setter("text_size"))
        return lbl

    def _set_filter(self, filter_key: str):
        self.current_filter = filter_key
        self.chip_all.set_active(filter_key == "all")
        self.chip_pending.set_active(filter_key == "pending")
        self.chip_delivered.set_active(filter_key == "delivered")
        self.refresh_list()

    def _on_search_changed(self, _instance, value: str):
        self.search_text = value
        self.refresh_list()

    def refresh_list(self):
        total, pending, delivered = self.db.get_stats()
        self.total_lbl.text = f"Toplam: {total}"
        self.pending_lbl.text = f"Bekleyen: {pending}"
        self.delivered_lbl.text = f"Teslim: {delivered}"

        self.list_layout.clear_widgets()
        items = self.db.list_deliveries(
            filter_status=self.current_filter,
            search_query=self.search_text,
        )

        if not items:
            empty_card = RoundedCard(
                orientation="vertical",
                size_hint_y=None,
                height=dp(120),
                padding=[dp(16), dp(16), dp(16), dp(16)],
                spacing=dp(6),
            )
            empty_title = Label(
                text="Kayıtlı Teslimat Adresi Bulunamadı",
                font_size=dp(15),
                bold=True,
                color=TEXT_PRIMARY,
                halign="center",
                valign="bottom",
            )
            empty_title.bind(size=empty_title.setter("text_size"))

            empty_sub = Label(
                text="Alttaki '+ Adres Ekle' butonuna dokunarak ilk durağınızı ekleyin.",
                font_size=dp(13),
                color=TEXT_SECONDARY,
                halign="center",
                valign="top",
            )
            empty_sub.bind(size=empty_sub.setter("text_size"))

            empty_card.add_widget(empty_title)
            empty_card.add_widget(empty_sub)
            self.list_layout.add_widget(empty_card)
            return

        for item in items:
            self.list_layout.add_widget(self._build_delivery_card(item))

    def _build_delivery_card(self, item: dict) -> RoundedCard:
        is_delivered = item.get("status") == "delivered"

        card_height = dp(138) if (item.get("recipient_name") or item.get("note")) else dp(114)
        card = RoundedCard(
            orientation="vertical",
            size_hint_y=None,
            height=card_height,
            padding=[dp(12), dp(10), dp(12), dp(10)],
            spacing=dp(6),
            is_muted=is_delivered,
        )

        # Üst satır: Durak numarası + Durum etiketi
        header = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(22))
        stop_lbl = Label(
            text=f"Durak #{item['stop_order']}",
            font_size=dp(13),
            bold=True,
            color=TEXT_MUTED if is_delivered else PRIMARY_COLOR,
            halign="left",
            valign="middle",
        )
        stop_lbl.bind(size=stop_lbl.setter("text_size"))

        status_lbl = Label(
            text="TESLİM EDİLDİ" if is_delivered else "BEKLİYOR",
            font_size=dp(11),
            bold=True,
            color=SUCCESS_COLOR if is_delivered else DANGER_COLOR,
            halign="right",
            valign="middle",
        )
        status_lbl.bind(size=status_lbl.setter("text_size"))

        header.add_widget(stop_lbl)
        header.add_widget(status_lbl)
        card.add_widget(header)

        # Adres satırı
        city_part = f" / {item['city']}" if item.get("city") else ""
        addr_text = (
            f"{item['district']}, {item['street']} No: {item['building_no']}{city_part}"
        )
        addr_lbl = Label(
            text=addr_text,
            font_size=dp(14),
            bold=True,
            color=TEXT_MUTED if is_delivered else TEXT_PRIMARY,
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(36),
        )
        addr_lbl.bind(size=addr_lbl.setter("text_size"))
        card.add_widget(addr_lbl)

        # Alıcı / Not satırı (varsa)
        meta_parts = []
        if item.get("recipient_name"):
            meta_parts.append(f"Alıcı: {item['recipient_name']}")
        if item.get("phone"):
            meta_parts.append(f"Tel: {item['phone']}")
        if item.get("note"):
            meta_parts.append(f"Not: {item['note']}")

        if meta_parts:
            meta_lbl = Label(
                text="  •  ".join(meta_parts),
                font_size=dp(12),
                color=TEXT_SECONDARY,
                halign="left",
                valign="middle",
                size_hint_y=None,
                height=dp(20),
            )
            meta_lbl.bind(size=meta_lbl.setter("text_size"))
            card.add_widget(meta_lbl)

        # Kart aksiyon butonları
        btn_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(34),
            spacing=dp(8),
        )

        if is_delivered:
            toggle_btn = SecondaryButton(text="Geri Al", font_size=dp(12))
        else:
            toggle_btn = SuccessButton(text="Teslim Edildi", font_size=dp(12))
        toggle_btn.bind(on_release=lambda *_, did=item["id"]: self._toggle_delivery(did))

        edit_btn = SecondaryButton(text="Düzenle", font_size=dp(12), size_hint_x=0.75)
        edit_btn.bind(on_release=lambda *_, d=item: App.get_running_app().open_edit_form(d))

        del_btn = DangerButton(text="Sil", font_size=dp(12), size_hint_x=0.55)
        del_btn.bind(on_release=lambda *_, d=item: self._confirm_delete(d))

        btn_row.add_widget(toggle_btn)
        btn_row.add_widget(edit_btn)
        btn_row.add_widget(del_btn)
        card.add_widget(btn_row)

        return card

    def _toggle_delivery(self, delivery_id: int):
        new_status = self.db.toggle_status(delivery_id)
        self.banner_lbl.text = (
            "Durak teslim edildi olarak işaretlendi."
            if new_status == "delivered"
            else "Durak tekrar bekleyen listesine alındı."
        )
        self.refresh_list()

    def _confirm_delete(self, item: dict):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(12))
        msg = Label(
            text=f"Durak #{item['stop_order']} ({item['district']}) silinsin mi?",
            font_size=dp(14),
            color=(1, 1, 1, 1),
            halign="center",
            valign="middle",
        )
        msg.bind(size=msg.setter("text_size"))
        content.add_widget(msg)

        actions = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(10))
        popup = Popup(
            title="Adresi Sil",
            content=content,
            size_hint=(0.86, None),
            height=dp(170),
            auto_dismiss=True,
        )

        btn_cancel = SecondaryButton(text="Vazgeç")
        btn_cancel.bind(on_release=popup.dismiss)

        btn_yes = DangerButton(text="Evet, Sil")

        def do_delete(*_):
            popup.dismiss()
            self.db.delete_delivery(item["id"])
            self.banner_lbl.text = "Teslimat adresi listeden silindi."
            self.refresh_list()

        btn_yes.bind(on_release=do_delete)
        actions.add_widget(btn_cancel)
        actions.add_widget(btn_yes)
        content.add_widget(actions)
        popup.open()

    def _on_add_clicked(self, _instance):
        App.get_running_app().open_add_form()

    def _on_route_clicked(self, _instance):
        _total, pending, _delivered = self.db.get_stats()
        if pending < 2:
            self.banner_lbl.text = "Rota hesaplamak için en az 2 bekleyen teslimat adresi ekleyin."
        else:
            self.banner_lbl.text = (
                f"{pending} durak hazır! GPS ve en kısa rota sıralaması Faz 2'de bağlanacak."
            )
