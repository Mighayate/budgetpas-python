"""Konfigurasi & konstanta aplikasi. Semua "angka ajaib" dikumpulkan di sini."""
import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "budgetpas.db"
SEED_PATH = ROOT / "data" / "sample-data.json"
FRONTEND_DIR = ROOT / "frontend"



def _load_secret_key():
    """Kunci penanda cookie login. Dibuat acak sekali, disimpan di .secret_key."""
    env = os.environ.get("BUDGETPAS_SECRET")
    if env:
        return env
    key_file = ROOT / ".secret_key"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32))
    return key_file.read_text().strip()


SECRET_KEY = _load_secret_key()

# Akun demo yang dibuat otomatis saat database pertama kali dibuat
DEMO_USERNAME, DEMO_PASSWORD = "demo", "demo12345"
MIN_PASSWORD_LEN = 8

# Jenis transaksi
INCOME, EXPENSE = "Pemasukan", "Pengeluaran"
KINDS = (INCOME, EXPENSE)

# Aturan pengingat anggaran (PRD 5.5): <80% Aman, 80-99% Hampir habis, >=100% Melebihi
WARNING_PCT = 80
DANGER_PCT = 100
COLOR_DANGER, COLOR_WARNING = "#dc5964", "#f0a52b"
DEFAULT_COLOR = "#128568"
PALETTE = ["#128568", "#357fd6", "#f0a52b", "#dc5964", "#8e5bd6", "#17a2b8", "#e67e22", "#6c8a3b"]

DEFAULT_CATEGORIES = ["Makan", "Transportasi", "Kuliah", "Hiburan", "Tabungan",
                      "Uang Bulanan", "Gaji / Freelance", "Kos / Tempat Tinggal",
                      "Belanja", "Lainnya"]

ICONS = {"Makan": "🍜", "Transportasi": "🚌", "Kuliah": "🎓", "Hiburan": "🎧",
         "Tabungan": "🐷", "Uang Bulanan": "💵", "Gaji / Freelance": "💼",
         "Kos / Tempat Tinggal": "🏠", "Belanja": "🛍️", "Kesehatan": "💊",
         "Pulsa & Kuota": "📱", "Laundry": "🧺"}

# Menu sidebar: (endpoint blueprint, label, ikon)
NAV = [
    ("dashboard.index", "Dashboard", "⌂"),
    ("budgets.index", "Anggaran Bulanan", "▦"),
    ("transactions.index", "Catat Transaksi", "↕"),
    ("reports.index", "Laporan Pengeluaran", "▥"),
    ("reminders.index", "Pengingat Anggaran", "♧"),
    ("goals.index", "Target Tabungan", "◎"),
    ("calendar.index", "Kalender Keuangan", "📅"),
    ("settings.index", "Pengaturan & Data", "⚙"),
]

MONTHS_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
             "Agustus", "September", "Oktober", "November", "Desember"]

TIPS = [
    "Catat pengeluaran sekecil apa pun. Parkir dan jajan sore yang kecil-kecil itu menumpuk di akhir bulan.",
    "Sisihkan tabungan di awal bulan, bukan dari sisa uang di akhir bulan.",
    "Pisahkan kebutuhan (makan, kos, kuliah) dari keinginan (hiburan, jajan).",
    "Saat anggaran suatu pos sudah di atas 80%, kurangi belanja di pos itu sampai bulan depan.",
    "Bawa bekal atau masak sendiri 2-3 kali seminggu untuk menghemat uang makan.",
]
