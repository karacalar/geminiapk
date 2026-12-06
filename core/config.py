import os
from kivy.utils import platform

APP_TITLE = "Kargo Rota"
APP_VERSION = "0.2.0"
PHASE_LABEL = "Faz 1 • Adres & Liste Yönetimi"
DB_FILENAME = "kargo_rota.db"


def get_db_path(user_data_dir: str = "") -> str:
    """Android ve masaüstü ortamları için kalıcı SQLite veritabanı yolunu döndürür."""
    if platform == "android" and user_data_dir:
        os.makedirs(user_data_dir, exist_ok=True)
        return os.path.join(user_data_dir, DB_FILENAME)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, DB_FILENAME)
