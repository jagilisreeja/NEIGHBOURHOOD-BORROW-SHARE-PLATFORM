# 🤝 Neighbourhood Borrow & Share Platform

A web app where neighbours **lend and borrow** everyday items (books, textbooks, tools, appliances…). Built with **Python (Flask)**, **SQLite**, **HTML, CSS and JavaScript**. Mobile-friendly, beginner-friendly, and only one dependency (Flask).

## Features
| Requirement | Where |
|---|---|
| Register, log in, manage profile | `routes/auth.py`, `routes/profile.py` |
| List items with photo, description, availability | `routes/items.py`, `templates/items/form.html` |
| Nearby search, categories, filters, sorting | `/items` (keyword, category, condition, area, distance, availability) |
| Borrow requests with start/return dates | `routes/borrow.py` (validates dates and overlaps) |
| Owner accepts / rejects | request detail page |
| Track borrowed, returned, overdue | dashboard + Requests page (status filters) |
| Secure borrower/lender details | email & phone revealed only while a loan is accepted/active |
| Dashboard, responsive UI | `templates/dashboard.html`, `static/css/style.css` |

## Folder structure
```
borrow_share/
├── app.py              # app factory + error handlers + CSRF check   (run this)
├── config.py           # settings (secret key, upload limits, DB path)
├── db.py               # SQLite helper functions
├── schema.sql          # database design (tables, indexes, categories)
├── seed.py             # sample users, items and requests
├── utils.py            # login_required, photo validation, distance, helpers
├── requirements.txt
├── routes/
│   ├── main.py         # home page + dashboard
│   ├── auth.py         # register / login / logout
│   ├── profile.py      # edit profile, change password, public profile
│   ├── items.py        # add/edit/delete, browse & search
│   └── borrow.py       # requests and loan life-cycle
├── templates/          # Jinja2 HTML pages (base.html, _macros.html, auth/, items/, requests/, profile/)
├── static/css/style.css, static/js/app.js, static/uploads/   # styles, scripts, uploaded photos
├── instance/           # created automatically: SQLite database + secret key
├── tests/test_app.py   # 13 automated tests
└── docs/PROJECT_REPORT.md
```

## Installation (Python 3.9+)
```bash
cd borrow_share
python -m venv venv
venv\Scripts\activate           # Windows
source venv/bin/activate        # Linux / macOS
pip install -r requirements.txt
```

## Step-by-step execution
1. **Load sample data:** `python seed.py` (creates the database; erases existing data).
2. **(Optional) run the tests:** `python tests/test_app.py` → ends with `All 13 tests passed.`
3. **Start the server:** `python app.py`
4. Open **http://127.0.0.1:5000**
5. Log in as **asha@example.com** / **password123** (all sample users use this password: ben@, chitra@, dev@, emma@, farid@ `@example.com`).
6. Dashboard: Asha has a pending request, an **overdue** textbook, and an accepted outgoing request.
7. **Browse** → search "mixer", filter by category, try *Within 1 km* + *Nearest*.
8. Open an item → **Request to borrow** with dates.
9. Log out, log in as **ben@example.com**, open *Requests → Requests for my items*, then **Accept**. Use *Mark handed over* and later *Mark returned*.
10. Open the request page as the accepted borrower/lender: **email and phone appear only now**.
11. **Profile**: set latitude/longitude (or "Use my current location") to enable distance filters.
12. **My items → List an item**: upload a JPG/PNG photo (max 3 MB).

To start fresh, delete `instance/borrowshare.db` and run `python seed.py` again (or start empty: just run `python app.py`).

## Loan life-cycle
`pending → accepted → borrowed → returned`, or `rejected` / `cancelled`.
**Overdue** is calculated, not stored: a *borrowed* loan whose return date has passed.
An overdue item stays blocked for new requests until it is marked returned.

## Security measures
Hashed passwords · CSRF token on every form · parameterised SQL · login-attempt limiting · safe `next` redirects · uploads checked by extension **and** file content, renamed randomly, 3 MB cap · owner/borrower permission checks on every action (outsiders get 404/403) · contact details hidden until a loan is active · HttpOnly + SameSite cookies · Jinja auto-escaping prevents XSS.
For real deployment: set `SECRET_KEY` and `COOKIE_SECURE=1`, use HTTPS, run with gunicorn/waitress and `debug=False`.

## Troubleshooting
| Problem | Fix |
|---|---|
| `ModuleNotFoundError: flask` | activate the venv and run `pip install -r requirements.txt` |
| Can't log in with sample users | run `python seed.py` first |
| "Session expired" (400 page) | reload the page and resubmit (CSRF token refreshed) |
| Distance filter says to add location | add latitude/longitude in *Profile* |
| Port 5000 busy | change the port: `app.run(debug=True, port=5001)` in `app.py` |

## Known limitations
No e-mail notifications, in-app chat or ratings; photos are stored on local disk; the login limiter is in memory (resets on restart); "nearby" uses straight-line distance. See *Future scope* in the report.
