from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import hashlib
import difflib

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///entries.db'
db = SQLAlchemy(app)

# --- Database Model ---
class Entry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    hash_key = db.Column(db.String(64), unique=True, nullable=False)

# --- Helper: create a hash from normalized data ---
def generate_hash(name, email):
    normalized = f"{name.strip().lower()}|{email.strip().lower()}"
    return hashlib.sha256(normalized.encode()).hexdigest()

# --- Helper: fuzzy similarity check ---
def is_similar(a, b, threshold=0.9):
    ratio = difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()
    return ratio >= threshold, ratio

# --- Route: Add new entry ---
@app.route('/add-entry', methods=['POST'])
def add_entry():
    data = request.get_json()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    entry_hash = generate_hash(name, email)

    # Layer 1: Exact duplicate check
    existing_exact = Entry.query.filter_by(hash_key=entry_hash).first()
    if existing_exact:
        return jsonify({"status": "rejected", "reason": "Exact duplicate found"}), 409

    # Layer 2: Fuzzy duplicate check against all existing emails
    all_entries = Entry.query.all()
    for e in all_entries:
        similar, ratio = is_similar(email, e.email)
        if similar:
            return jsonify({
                "status": "flagged",
                "reason": f"Possible duplicate of entry ID {e.id} (similarity: {round(ratio*100, 1)}%)"
            }), 409

    # No duplicate found — insert new entry
    new_entry = Entry(name=name, email=email, hash_key=entry_hash)
    db.session.add(new_entry)
    db.session.commit()

    return jsonify({"status": "added", "id": new_entry.id, "name": name, "email": email}), 201

# --- Route: List all entries (for testing/verification) ---
@app.route('/entries', methods=['GET'])
def get_entries():
    entries = Entry.query.all()
    return jsonify([
        {"id": e.id, "name": e.name, "email": e.email} for e in entries
    ])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
