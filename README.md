# Room Expenses Tracker

Simple Flask-based room expenses tracker (local development).

Prerequisites
- Python 3.10+
- MySQL Server (e.g., via XAMPP) and a database created: `room_expenses`
- Recommended virtualenv

Quick start (PowerShell)

```powershell
# from project root (where this README is)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Create MySQL database (in MySQL client):
# CREATE DATABASE room_expenses;

# Optionally set environment variables (DATABASE_URL and SECRET_KEY)
# Example (PowerShell):
$env:DATABASE_URL = 'mysql+mysqlconnector://root:MY_PASS@localhost/room_expenses'
$env:SECRET_KEY = 'replace-with-a-secure-secret'

# Run the app
python app.py

# Open http://127.0.0.1:5000
```

Default admin created on first run: username `admin`, password `adminpass` — change this immediately.
