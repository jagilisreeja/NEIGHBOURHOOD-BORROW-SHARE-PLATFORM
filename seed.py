"""
seed.py - fills the database with sample users, items and borrow requests.

Run:  python seed.py          (WARNING: erases existing data)
All sample users have the password:  password123
"""
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

import db
from app import create_app

D = lambda n: (date.today() + timedelta(days=n)).isoformat()   # date n days from today

# name, email, phone, neighbourhood, city, pincode, lat, lng, bio
USERS = [
    ("Asha Rao",     "asha@example.com",  "+91 90000 00001", "Green Park",    "Sampletown", "100001", 51.5000, -0.1200, "Gardener and DIY fan."),
    ("Ben Carter",   "ben@example.com",   "+91 90000 00002", "Green Park",    "Sampletown", "100001", 51.5030, -0.1240, "Loves baking and cycling."),
    ("Chitra Nair",  "chitra@example.com","+91 90000 00003", "Lake View",     "Sampletown", "100002", 51.5120, -0.1100, "Final-year engineering student."),
    ("Dev Malhotra", "dev@example.com",   "+91 90000 00004", "Lake View",     "Sampletown", "100002", 51.5100, -0.1130, "Weekend hiker."),
    ("Emma Wilson",  "emma@example.com",  "+91 90000 00005", "Maple Heights", "Sampletown", "100003", 51.5400, -0.0900, "Book club organiser."),
    ("Farid Khan",   "farid@example.com", "+91 90000 00006", "Maple Heights", "Sampletown", "100003", 51.5380, -0.0950, "Camping and board games."),
]

CATEGORY = {"Books": 1, "Textbooks": 2, "Tools": 3, "Household Appliances": 4, "Kitchen": 5,
            "Electronics": 6, "Sports & Outdoors": 7, "Toys & Games": 8, "Other": 9}

# owner email, category, title, description, condition, max_days, available_until
ITEMS = [
    ("asha@example.com", "Tools", "Cordless drill", "18V drill with 2 batteries and a bit set.", "Good", 5, None),
    ("asha@example.com", "Tools", "Garden hedge trimmer", "Electric, 50 cm blade. Needs an extension cord.", "Good", 3, None),
    ("asha@example.com", "Textbooks", "Engineering Mathematics (3rd ed.)", "Clean copy, no highlighting.", "Like new", 14, None),
    ("ben@example.com", "Kitchen", "Stand mixer", "Great for bread dough and cakes.", "Good", 4, None),
    ("ben@example.com", "Household Appliances", "Pressure cooker (5 L)", "Stainless steel, includes spare gasket.", "Good", 7, None),
    ("ben@example.com", "Sports & Outdoors", "Bicycle pump", "Works with all valve types.", "Fair", 7, None),
    ("chitra@example.com", "Textbooks", "Data Structures & Algorithms", "Some pencil notes in margins.", "Fair", 21, None),
    ("chitra@example.com", "Electronics", "Scientific calculator", "Casio FX-991. Fresh batteries.", "Good", 30, None),
    ("dev@example.com", "Sports & Outdoors", "Trekking poles (pair)", "Adjustable, lightweight.", "Good", 10, None),
    ("dev@example.com", "Tools", "Ladder (6 ft)", "Foldable aluminium ladder. Pickup only.", "Good", 2, D(60)),
    ("emma@example.com", "Books", "Classic novels box set", "Six paperback classics.", "Good", 21, None),
    ("emma@example.com", "Household Appliances", "Steam iron", "Works perfectly. Currently paused.", "Good", 3, None),
    ("farid@example.com", "Sports & Outdoors", "2-person camping tent", "Waterproof, easy setup.", "Like new", 7, None),
    ("farid@example.com", "Toys & Games", "Board game bundle", "Chess, Ludo, Scrabble and cards.", "Good", 14, None),
]

# item title, borrower email, start, end, status, message, extra
REQUESTS = [
    ("Cordless drill",                    "ben@example.com",    D(2),   D(4),   "pending",  "Need it to put up shelves.", {}),
    ("Engineering Mathematics (3rd ed.)", "chitra@example.com", D(-10), D(-3),  "borrowed", "Exam preparation.",        {"handed_over_at": D(-10)}),
    ("Pressure cooker (5 L)",             "dev@example.com",    D(-2),  D(3),   "borrowed", "Cooking for guests.",     {"handed_over_at": D(-2)}),
    ("2-person camping tent",             "emma@example.com",   D(-20), D(-15), "returned", "Weekend camping.",        {"returned_on": D(-15)}),
    ("Stand mixer",                       "asha@example.com",   D(1),   D(3),   "accepted", "Baking for a party.",     {}),
    ("Trekking poles (pair)",             "farid@example.com",  D(5),   D(8),   "pending",  "Hill trip.",              {}),
    ("Scientific calculator",             "dev@example.com",    D(-8),  D(-6),  "rejected", "For an exam.",            {"owner_note": "Sorry, I need it that week."}),
    ("Board game bundle",                 "ben@example.com",    D(3),   D(6),   "cancelled","Game night.",             {}),
]


def seed():
    db.init_db()
    pw = generate_password_hash("password123")
    uid = {}
    for name, email, phone, area, city, pin, lat, lng, bio in USERS:
        uid[email] = db.execute(
            """INSERT INTO users (name,email,password_hash,phone,neighbourhood,city,pincode,latitude,longitude,bio)
               VALUES (?,?,?,?,?,?,?,?,?,?)""", (name, email, pw, phone, area, city, pin, lat, lng, bio))

    iid = {}
    for owner, cat, title, desc, cond, days, until in ITEMS:
        available = 0 if title == "Steam iron" else 1
        iid[title] = db.execute(
            """INSERT INTO items (owner_id,category_id,title,description,condition,is_available,available_until,max_loan_days)
               VALUES (?,?,?,?,?,?,?,?)""", (uid[owner], CATEGORY[cat], title, desc, cond, available, until, days))

    for title, borrower, start, end, status, msg, extra in REQUESTS:
        db.execute(
            """INSERT INTO borrow_requests (item_id,borrower_id,start_date,return_date,message,status,
                                            owner_note,handed_over_at,returned_on)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (iid[title], uid[borrower], start, end, msg, status,
             extra.get("owner_note"), extra.get("handed_over_at"), extra.get("returned_on")))


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        seed()
    print("Sample data created. Log in with asha@example.com / password123")
