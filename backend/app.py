from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime, timedelta
import json
import os

app = Flask(__name__)
CORS(app)

DATA_FILE = 'library_data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            # If empty, add sample data
            if not data['books']:
                data['books'] = [
                    {"id": 1, "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "isbn": "978-0743273565", "genre": "Fiction", "publisher": "Scribner", "year": 1925, "copies": 3, "available": 3, "color": "#2980b9", "emoji": "📖"},
                    {"id": 2, "title": "Clean Code", "author": "Robert C. Martin", "isbn": "978-0132350884", "genre": "Technology", "publisher": "Prentice Hall", "year": 2008, "copies": 2, "available": 2, "color": "#2980b9", "emoji": "📖"},
                    {"id": 3, "title": "Sapiens", "author": "Yuval Noah Harari", "isbn": "978-0062316097", "genre": "History", "publisher": "Harper", "year": 2011, "copies": 4, "available": 4, "color": "#2980b9", "emoji": "📖"},
                ]
            if not data['members']:
                data['members'] = [
                    {"id": 1, "fname": "Neeraj", "lname": "Upadhyay", "email": "neeraj@iilm.edu", "phone": "+91 9876543210", "type": "Student", "joined": "2024-01-01", "issuedCount": 0},
                    {"id": 2, "fname": "Priya", "lname": "Sharma", "email": "priya@iilm.edu", "phone": "+91 9876543211", "type": "Faculty", "joined": "2024-01-01", "issuedCount": 0},
                    {"id": 3, "fname": "Arjun", "lname": "Mehta", "email": "arjun@email.com", "phone": "+91 9876543212", "type": "Public", "joined": "2024-01-01", "issuedCount": 0},
                ]
            return data
    return {
        'books': [
            {"id": 1, "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "isbn": "978-0743273565", "genre": "Fiction", "publisher": "Scribner", "year": 1925, "copies": 3, "available": 3, "color": "#2980b9", "emoji": "📖"},
            {"id": 2, "title": "Clean Code", "author": "Robert C. Martin", "isbn": "978-0132350884", "genre": "Technology", "publisher": "Prentice Hall", "year": 2008, "copies": 2, "available": 2, "color": "#2980b9", "emoji": "📖"},
            {"id": 3, "title": "Sapiens", "author": "Yuval Noah Harari", "isbn": "978-0062316097", "genre": "History", "publisher": "Harper", "year": 2011, "copies": 4, "available": 4, "color": "#2980b9", "emoji": "📖"},
        ],
        'members': [
            {"id": 1, "fname": "Neeraj", "lname": "Upadhyay", "email": "neeraj@iilm.edu", "phone": "+91 9876543210", "type": "Student", "joined": "2024-01-01", "issuedCount": 0},
            {"id": 2, "fname": "Priya", "lname": "Sharma", "email": "priya@iilm.edu", "phone": "+91 9876543211", "type": "Faculty", "joined": "2024-01-01", "issuedCount": 0},
            {"id": 3, "fname": "Arjun", "lname": "Mehta", "email": "arjun@email.com", "phone": "+91 9876543212", "type": "Public", "joined": "2024-01-01", "issuedCount": 0},
        ],
        'issued_books': [],
        'returns': []
    }

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

data = load_data()
books = data['books']
members = data['members']
issued_books = data['issued_books']
returns = data['returns']

# ================= BOOK APIs =================

@app.route("/books", methods=["GET"])
def get_books():
    return jsonify(books)

@app.route("/books", methods=["POST"])
def add_book():
    book = request.json
    # Find max id
    max_id = max([b.get('id', 0) for b in books], default=0)
    book["id"] = max_id + 1
    book["available"] = book.get("copies", 1)
    book["color"] = "#2980b9"  # Default color
    book["emoji"] = "📖"  # Default emoji
    books.append(book)
    save_data(data)
    return jsonify({"msg": "Book added"})

@app.route("/books/<isbn>", methods=["DELETE"])
def delete_book(isbn):
    global books
    books = [b for b in books if b.get('isbn') != isbn]
    save_data(data)
    return jsonify({"msg": "Deleted"})

# ================= MEMBER APIs =================

@app.route("/members", methods=["GET"])
def get_members():
    return jsonify(members)

@app.route("/members", methods=["POST"])
def add_member():
    member = request.json
    # Find max id
    max_id = max([m.get('id', 0) for m in members], default=0)
    member["id"] = max_id + 1
    member["joined"] = datetime.now().strftime("%Y-%m-%d")
    member["issuedCount"] = 0
    members.append(member)
    save_data(data)
    return jsonify({"msg": "Member added"})

@app.route("/members/<int:member_id>", methods=["DELETE"])
def delete_member(member_id):
    global members
    members = [m for m in members if m.get('id') != member_id]
    save_data(data)
    return jsonify({"msg": "Deleted"})

# ================= ISSUED BOOKS APIs =================

@app.route("/issued", methods=["GET"])
def get_issued():
    return jsonify(issued_books)

@app.route("/issued", methods=["POST"])
def issue_book():
    issue = request.json
    # Find max id
    max_id = max([i.get('id', 0) for i in issued_books], default=0)
    issue["id"] = max_id + 1
    issue["status"] = "issued"
    issued_books.append(issue)
    # Update book available count
    for b in books:
        if b['isbn'] == issue["book_isbn"]:
            b['available'] -= 1
            break
    # Update member issued count
    for m in members:
        if m['id'] == issue["member_id"]:
            m['issuedCount'] += 1
            break
    save_data(data)
    return jsonify({"msg": "Book issued"})

@app.route("/issued/<int:issue_id>", methods=["PUT"])
def return_book(issue_id):
    issue = next((i for i in issued_books if i['id'] == issue_id), None)
    if not issue:
        return jsonify({"msg": "Issue not found"}), 404
    
    # Calculate return details
    return_date = datetime.now()
    issued_date = datetime.strptime(issue["issue_date"], "%Y-%m-%d")
    due_date = datetime.strptime(issue["due_date"], "%Y-%m-%d")
    days_late = max(0, (return_date - due_date).days)
    fine = days_late * 10  # Assume 10 per day
    
    # Add to returns
    max_return_id = max([r.get('id', 0) for r in returns], default=0)
    return_record = {
        "id": max_return_id + 1,
        "book_title": issue["book_title"],
        "member_name": issue["member_name"],
        "issued_date": issue["issue_date"],
        "return_date": return_date.strftime("%Y-%m-%d"),
        "days_late": days_late,
        "fine": fine
    }
    returns.append(return_record)
    
    # Update issued book status
    issue["status"] = "returned"
    
    # Update book available count
    for b in books:
        if b['isbn'] == issue["book_isbn"]:
            b['available'] += 1
            break
    
    # Update member issued count
    for m in members:
        if m['id'] == issue["member_id"]:
            m['issuedCount'] -= 1
            break
    
    save_data(data)
    return jsonify({"msg": "Book returned"})

# ================= RETURNS APIs =================

@app.route("/returns", methods=["GET"])
def get_returns():
    return jsonify(returns)

# ================= DASHBOARD APIs =================

@app.route("/dashboard", methods=["GET"])
def get_dashboard():
    total_books = len(books)
    available_books = sum(b.get("available", 0) for b in books)
    total_members = len(members)
    issued_count = len([i for i in issued_books if i.get('status') == 'issued'])
    overdue_count = 0
    now = datetime.now()
    for i in issued_books:
        if i.get('status') == 'issued':
            due_date = datetime.strptime(i["due_date"], "%Y-%m-%d")
            if now > due_date:
                overdue_count += 1
    
    return jsonify({
        "total_books": total_books,
        "available_books": available_books,
        "total_members": total_members,
        "issued_books": issued_count,
        "overdue_books": overdue_count
    })

# ================= SERVE FRONTEND =================

@app.route('/')
def serve_index():
    return send_from_directory('..', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('..', path)

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)