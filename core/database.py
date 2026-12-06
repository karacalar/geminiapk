from datetime import datetime
import sqlite3
from typing import Dict, List, Tuple


class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS deliveries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stop_order INTEGER NOT NULL,
                    recipient_name TEXT NOT NULL DEFAULT '',
                    phone TEXT NOT NULL DEFAULT '',
                    district TEXT NOT NULL DEFAULT '',
                    street TEXT NOT NULL DEFAULT '',
                    building_no TEXT NOT NULL DEFAULT '',
                    city TEXT NOT NULL DEFAULT '',
                    note TEXT NOT NULL DEFAULT '',
                    lat REAL,
                    lon REAL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def add_delivery(
        self,
        district: str,
        street: str,
        building_no: str,
        city: str = "",
        recipient_name: str = "",
        phone: str = "",
        note: str = "",
    ) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(MAX(stop_order), 0) AS max_order FROM deliveries"
            ).fetchone()
            next_order = int(row["max_order"]) + 1
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur = conn.execute(
                """
                INSERT INTO deliveries (
                    stop_order, recipient_name, phone, district, street,
                    building_no, city, note, status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)
                """,
                (
                    next_order,
                    recipient_name.strip(),
                    phone.strip(),
                    district.strip(),
                    street.strip(),
                    building_no.strip(),
                    city.strip(),
                    note.strip(),
                    now_str,
                ),
            )
            conn.commit()
            return int(cur.lastrowid)

    def update_delivery(
        self,
        delivery_id: int,
        district: str,
        street: str,
        building_no: str,
        city: str = "",
        recipient_name: str = "",
        phone: str = "",
        note: str = "",
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE deliveries
                SET recipient_name = ?,
                    phone = ?,
                    district = ?,
                    street = ?,
                    building_no = ?,
                    city = ?,
                    note = ?,
                    lat = NULL,
                    lon = NULL
                WHERE id = ?
                """,
                (
                    recipient_name.strip(),
                    phone.strip(),
                    district.strip(),
                    street.strip(),
                    building_no.strip(),
                    city.strip(),
                    note.strip(),
                    delivery_id,
                ),
            )
            conn.commit()

    def toggle_status(self, delivery_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT status FROM deliveries WHERE id = ?", (delivery_id,)
            ).fetchone()
            if not row:
                return "pending"
            new_status = "delivered" if row["status"] == "pending" else "pending"
            conn.execute(
                "UPDATE deliveries SET status = ? WHERE id = ?",
                (new_status, delivery_id),
            )
            conn.commit()
            return new_status

    def delete_delivery(self, delivery_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM deliveries WHERE id = ?", (delivery_id,))
            rows = conn.execute(
                "SELECT id FROM deliveries ORDER BY stop_order ASC, id ASC"
            ).fetchall()
            for idx, r in enumerate(rows, start=1):
                conn.execute(
                    "UPDATE deliveries SET stop_order = ? WHERE id = ?",
                    (idx, r["id"]),
                )
            conn.commit()

    def list_deliveries(
        self, filter_status: str = "all", search_query: str = ""
    ) -> List[Dict]:
        query = "SELECT * FROM deliveries WHERE 1=1"
        params: List = []

        if filter_status in ("pending", "delivered"):
            query += " AND status = ?"
            params.append(filter_status)

        q = search_query.strip().lower()
        if q:
            like_val = f"%{q}%"
            query += (
                " AND (LOWER(recipient_name) LIKE ? "
                "OR LOWER(district) LIKE ? "
                "OR LOWER(street) LIKE ? "
                "OR LOWER(building_no) LIKE ? "
                "OR LOWER(city) LIKE ? "
                "OR LOWER(note) LIKE ?)"
            )
            params.extend([like_val] * 6)

        query += " ORDER BY CASE WHEN status = 'pending' THEN 0 ELSE 1 END, stop_order ASC, id ASC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def get_stats(self) -> Tuple[int, int, int]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) AS pending,
                    SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS delivered
                FROM deliveries
                """
            ).fetchone()
            total = int(row["total"] or 0)
            pending = int(row["pending"] or 0)
            delivered = int(row["delivered"] or 0)
            return total, pending, delivered
