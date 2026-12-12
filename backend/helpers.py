"""Fungsi kecil serbaguna: format tampilan & validasi input."""
import re
from datetime import datetime

from .config import MONTHS_ID, ICONS


def rupiah(value):
    """15000 -> 'Rp 15.000'."""
    return "Rp " + f"{int(value or 0):,}".replace(",", ".")


def parse_amount(text):
    """'Rp 1.500.000' -> 1500000. Teks tanpa angka menghasilkan 0."""
    digits = re.sub(r"\D", "", text or "")
    return int(digits) if digits else 0


def valid_date(text):
    """True jika `text` berformat YYYY-MM-DD yang valid."""
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except (TypeError, ValueError):
        return False


def valid_month(text):
    """True jika `text` berformat YYYY-MM."""
    return bool(re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", text or ""))


def date_indo(text):
    """'2026-10-05' -> '5 Okt 2026'."""
    try:
        d = datetime.strptime(text, "%Y-%m-%d")
        return f"{d.day} {MONTHS_ID[d.month - 1][:3]} {d.year}"
    except (TypeError, ValueError):
        return text or "-"


def month_label(ym):
    """'2026-10' -> 'Oktober 2026'."""
    year, month = ym.split("-")
    return f"{MONTHS_ID[int(month) - 1]} {year}"


def shift_month(ym, delta):
    """Geser bulan: shift_month('2026-12', 1) -> '2027-01'."""
    year, month = int(ym[:4]), int(ym[5:])
    index = year * 12 + (month - 1) + delta
    return f"{index // 12}-{index % 12 + 1:02d}"


def icon_for(category):
    return ICONS.get(category, "◉")
