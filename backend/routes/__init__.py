"""Satu file per halaman. Setiap file punya satu Blueprint bernama `bp`."""
from . import (auth, budgets, calendar_page, dashboard, goals, reminders, reports,
               settings, transactions)

blueprints = [m.bp for m in (auth, dashboard, budgets, transactions, reports,
                             reminders, goals, calendar_page, settings)]
