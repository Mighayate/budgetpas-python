# ▣ BudgetPas (versi Python)

Aplikasi pengelola keuangan mahasiswa. **Backend dan logika 100% Python (Flask + SQLite)**; frontend hanya berisi tampilan (HTML/CSS) yang dirender oleh Flask.

## Login
Semua halaman wajib login. Buka `/daftar` untuk membuat akun; **setiap akun punya data sendiri**.
Akun contoh (berisi data dummy): username `demo`, password `demo12345`.
Password disimpan sebagai hash, form dilindungi token CSRF, dan kunci sesi dibuat acak di `.secret_key`.
Untuk dipakai di luar laptop sendiri, hapus akun `demo` dan jalankan dengan server produksi (bukan `debug=True`).

## Menjalankan
```bash
pip install -r requirements.txt
python app.py        # buka http://127.0.0.1:5000
```

## Alur kerja
```
Browser ──► routes (backend/routes) ──► services (hitung) ──► database (SQLite)
   ▲                  │
   └── template HTML (frontend/templates) ◄──┘
```

## Struktur
```
app.py                  titik masuk
backend/                ← BACK END (Python)
  config.py             konstanta: kategori, aturan 80%/100%, menu
  database.py           skema SQLite, akun pengguna, impor/ekspor data
  security.py           wajib login + proteksi CSRF
  helpers.py            format Rupiah, tanggal, validasi
  services.py           logika keuangan (saldo, status anggaran, laporan)
  routes/               1 file per halaman (auth, dashboard, budgets, transactions, ...)
frontend/               ← FRONT END (tampilan)
  templates/            halaman HTML (Jinja2)
  static/css, static/js gaya + sedikit JS (format Rp, grafik Chart.js)
data/sample-data.json   data dummy awal
```
