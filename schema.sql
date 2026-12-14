-- Database design for the Neighbourhood Borrow & Share Platform (SQLite)
PRAGMA foreign_keys = OFF;
DROP TABLE IF EXISTS borrow_requests;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;
PRAGMA foreign_keys = ON;

CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,              -- never store plain passwords
    phone         TEXT,
    neighbourhood TEXT NOT NULL,
    city          TEXT,
    pincode       TEXT,
    latitude      REAL,                       -- optional, used for "nearby" search
    longitude     REAL,
    bio           TEXT,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE categories (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    icon TEXT NOT NULL                        -- emoji shown when an item has no photo
);

CREATE TABLE items (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category_id    INTEGER NOT NULL REFERENCES categories(id),
    title          TEXT NOT NULL,
    description    TEXT,
    condition      TEXT NOT NULL DEFAULT 'Good' CHECK (condition IN ('New','Like new','Good','Fair')),
    photo          TEXT,                      -- file name inside static/uploads
    is_available   INTEGER NOT NULL DEFAULT 1 CHECK (is_available IN (0,1)),
    available_from TEXT,                      -- YYYY-MM-DD (optional)
    available_until TEXT,                     -- YYYY-MM-DD (optional)
    max_loan_days  INTEGER NOT NULL DEFAULT 7 CHECK (max_loan_days BETWEEN 1 AND 90),
    created_at     TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE borrow_requests (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id       INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    borrower_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    start_date    TEXT NOT NULL,
    return_date   TEXT NOT NULL,
    message       TEXT,
    status        TEXT NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending','accepted','rejected','cancelled','borrowed','returned')),
    owner_note    TEXT,
    created_at    TEXT NOT NULL DEFAULT (datetime('now')),
    decided_at    TEXT,
    handed_over_at TEXT,
    returned_on   TEXT
);

CREATE INDEX idx_items_owner     ON items(owner_id);
CREATE INDEX idx_items_category  ON items(category_id);
CREATE INDEX idx_req_item        ON borrow_requests(item_id, status);
CREATE INDEX idx_req_borrower    ON borrow_requests(borrower_id);

INSERT INTO categories (name, icon) VALUES
 ('Books','📚'), ('Textbooks','🎓'), ('Tools','🔧'), ('Household Appliances','🏠'),
 ('Kitchen','🍳'), ('Electronics','🔌'), ('Sports & Outdoors','⛺'),
 ('Toys & Games','🧩'), ('Other','📦');
