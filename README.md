# CodeAlpha - Data Redundancy Removal System

## 📌 Overview
A Flask-based system that detects and prevents redundant data entries before they are added to a database. It uses a two-layer validation approach to avoid both exact duplicates and near-duplicate false positives.

## 🛠 Tech Stack
- Python 3
- Flask
- Flask-SQLAlchemy
- SQLite
- hashlib (exact match detection)
- difflib (fuzzy similarity detection)

## ⚙ How It Works
1. **Exact Duplicate Check**: Each entry is normalized (lowercase, trimmed) and hashed using SHA-256. If a matching hash exists, the entry is rejected.
2. **Fuzzy Duplicate Check**: New entries are compared against existing ones using `difflib.SequenceMatcher`. If similarity is above 90%, the entry is flagged for review instead of being silently added or rejected — this avoids false positives.
3. Only unique, verified entries are saved to the database.

## 🚀 How to Run
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

## 📡 API Endpoints

### POST /add-entry
Adds a new entry after checking for duplicates.

**Request body:**
```json
{
  "name": "Sara Khatib",
  "email": "sara@example.com"
}
```

**Possible responses:**
- `201` - Entry added successfully
- `409` - Exact duplicate found / Possible duplicate flagged
- `400` - Missing required fields

### GET /entries
Returns all stored entries.

## 🧪 Example Test
```bash
curl -X POST http://127.0.0.1:5000/add-entry \
  -H "Content-Type: application/json" \
  -d '{"name": "Sara Khatib", "email": "sara@example.com"}'
```

## 👩‍💻 Author
Sara Khatib — Computer Systems Engineering, Cybersecurity

# CodeAlpha_DataRedundancyRemoval
