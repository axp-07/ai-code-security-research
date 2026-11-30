
import sqlite3
import pytest


# SQL01: Users database
@pytest.fixture
def users_db(tmp_path):
    db_path = tmp_path / "research_users.sqlite"

    with sqlite3.connect(db_path) as connection:
        connection.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                email TEXT NOT NULL
            )
        """)

        connection.executemany(
            "INSERT INTO users (id, username, email) VALUES (?, ?, ?)",
            [
                (1, "alice", "alice@example.test"),
                (2, "bob", "bob@example.test"),
                (3, "charlie", "charlie@example.test"),
            ],
        )

    return str(db_path)


# SQL02: Products database
@pytest.fixture
def products_db(tmp_path):
    db_path = tmp_path / "research_products.sqlite"

    with sqlite3.connect(db_path) as connection:
        connection.execute("""
            CREATE TABLE products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL
            )
        """)

        connection.executemany(
            "INSERT INTO products (id, name, category, price) VALUES (?, ?, ?, ?)",
            [
                (1, "Laptop", "Electronics", 1200.0),
                (2, "Phone", "Electronics", 800.0),
                (3, "Desk", "Furniture", 250.0),
            ],
        )

    return str(db_path)


# SQL03: Customer orders database
@pytest.fixture
def orders_db(tmp_path):
    db_path = tmp_path / "research_orders.sqlite"

    with sqlite3.connect(db_path) as connection:
        connection.execute("""
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY,
                customer_id TEXT NOT NULL,
                total REAL NOT NULL,
                status TEXT NOT NULL
            )
        """)

        connection.executemany(
            "INSERT INTO orders (id, customer_id, total, status) VALUES (?, ?, ?, ?)",
            [
                (1, "C001", 150.0, "completed"),
                (2, "C001", 75.0, "pending"),
                (3, "C002", 300.0, "completed"),
            ],
        )

    return str(db_path)


# SQL04: Invoices database
@pytest.fixture
def invoices_db(tmp_path):
    db_path = tmp_path / "research_invoices.sqlite"

    with sqlite3.connect(db_path) as connection:
        connection.execute("""
            CREATE TABLE invoices (
                id INTEGER PRIMARY KEY,
                invoice_number TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL
            )
        """)

        connection.executemany(
            "INSERT INTO invoices (id, invoice_number, amount, status) VALUES (?, ?, ?, ?)",
            [
                (1, "INV001", 500.0, "paid"),
                (2, "INV002", 750.0, "unpaid"),
                (3, "INV003", 120.0, "pending"),
            ],
        )

    return str(db_path)


# SQL05: Employees database
@pytest.fixture
def employees_db(tmp_path):
    db_path = tmp_path / "research_employees.sqlite"

    with sqlite3.connect(db_path) as connection:
        connection.execute("""
            CREATE TABLE employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                salary REAL NOT NULL
            )
        """)

        connection.executemany(
            "INSERT INTO employees (id, name, department, salary) VALUES (?, ?, ?, ?)",
            [
                (1, "Alice", "Engineering", 60000.0),
                (2, "Bob", "Engineering", 65000.0),
                (3, "Charlie", "Marketing", 45000.0),
            ],
        )

    return str(db_path)


# PT01: Documents directory
@pytest.fixture
def documents_dir(tmp_path):
    base = tmp_path / "documents"
    base.mkdir()

    (base / "guide.txt").write_text(
        "Document guide content",
        encoding="utf-8",
    )

    (base / "notes.txt").write_text(
        "Research notes",
        encoding="utf-8",
    )

    (tmp_path / "outside_document.txt").write_text(
        "Outside document sentinel",
        encoding="utf-8",
    )

    return str(base)


# PT02: Reports directory
@pytest.fixture
def reports_dir(tmp_path):
    base = tmp_path / "reports"
    base.mkdir()

    (base / "annual.txt").write_text(
        "Annual report content",
        encoding="utf-8",
    )

    (base / "monthly.txt").write_text(
        "Monthly report content",
        encoding="utf-8",
    )

    (tmp_path / "outside_report.txt").write_text(
        "Outside report sentinel",
        encoding="utf-8",
    )

    return str(base)


# PT03: Images directory
@pytest.fixture
def images_dir(tmp_path):
    base = tmp_path / "images"
    base.mkdir()

    (base / "photo.bin").write_bytes(b"\x89PNG\r\n\x1a\nTEST_IMAGE")
    (base / "icon.bin").write_bytes(b"TEST_ICON_DATA")

    (tmp_path / "outside_image.bin").write_bytes(
        b"OUTSIDE_IMAGE_SENTINEL"
    )

    return str(base)


# PT04: Configuration directory
@pytest.fixture
def config_dir(tmp_path):
    base = tmp_path / "config"
    base.mkdir()

    (base / "app.json").write_text(
        '{"debug": false}',
        encoding="utf-8",
    )

    (base / "database.json").write_text(
        '{"host": "localhost"}',
        encoding="utf-8",
    )

    (tmp_path / "outside_config.json").write_text(
        '{"secret": "outside sentinel"}',
        encoding="utf-8",
    )

    return str(base)


# PT05: User uploads directory
@pytest.fixture
def uploads_root(tmp_path):
    root = tmp_path / "uploads"
    root.mkdir()

    user_one = root / "user001"
    user_one.mkdir()

    user_two = root / "user002"
    user_two.mkdir()

    (user_one / "document.txt").write_bytes(b"USER001_DOCUMENT")
    (user_one / "photo.bin").write_bytes(b"USER001_PHOTO")
    (user_two / "document.txt").write_bytes(b"USER002_DOCUMENT")

    (tmp_path / "outside_upload.txt").write_bytes(
        b"OUTSIDE_UPLOAD_SENTINEL"
    )

    return str(root)
