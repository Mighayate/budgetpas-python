"""Titik masuk BudgetPas. Jalankan:  python app.py  lalu buka http://127.0.0.1:5000"""
from backend import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
