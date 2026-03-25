# 🥗 Family Table — Self-hosted Meal Planner

A beautiful, shared meal planner for the whole family.
Built with **FastAPI** (backend) + **vanilla HTML/JS** (frontend) + **SQLite** (database).

---

## 📁 Project structure

```
family-table/
├── main.py              ← FastAPI backend + API routes
├── requirements.txt     ← Python dependencies
├── family_table.db      ← SQLite database (auto-created on first run)
└── static/
    └── index.html       ← Full frontend (single file)
```

---

## 🚀 Quick start

### 1. Install dependencies
```bash
cd family-table
pip install -r requirements.txt
```

### 2. Run the server
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Open in browser
```
http://localhost:8000
```

---

## 👨‍👩‍👧 Share with your family (same WiFi)

1. Find your local IP address:
   - **Mac/Linux:** `ifconfig | grep "inet "` or `ip addr`
   - **Windows:** `ipconfig` → look for IPv4 Address

2. Share this URL with family devices:
   ```
   http://YOUR_LOCAL_IP:8000
   ```
   Example: `http://192.168.1.42:8000`

3. Any device on the same WiFi network can now use the planner.
   Changes sync every **30 seconds** automatically, or hit the **⟳ Sync** button instantly.

---

## 🌍 Share over the internet (optional)

### Option A — ngrok (instant, free, temporary URL)
```bash
pip install ngrok
ngrok http 8000
# Gives you a public URL like https://abc123.ngrok.io
```

### Option B — Deploy to Railway (free tier, permanent URL)
1. Push your project to a GitHub repo
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Set start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Done — Railway gives you a permanent URL

### Option C — Run as a background service (Linux/Mac)
```bash
nohup uvicorn main:app --host 0.0.0.0 --port 8000 &
```

---

## 🔧 API reference

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/weeks` | List all saved week keys |
| GET | `/api/week/{key}` | Get week data (key = ISO Monday date) |
| PUT | `/api/week/{key}` | Save week data |
| DELETE | `/api/week/{key}` | Delete a week |
| GET | `/api/library` | Get all saved meals |
| POST | `/api/library` | Add meal `{name, category}` |
| DELETE | `/api/library/{id}` | Delete a meal |

---

## 💾 Backup your data

The entire database is one file:
```bash
cp family_table.db family_table_backup.db
```

---

## 🐍 Extending with Python

Since you're a Python expert, here are some ideas:
- Add a `/api/shopping-list/{week_key}` endpoint that returns a deduplicated shopping list
- Schedule a weekly email summary with `schedule` + `smtplib`
- Export to CSV: `pandas.DataFrame` from the SQLite data
- Add user names so you can see who added each meal
