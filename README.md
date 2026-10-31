# 🛒 Supermarket Management System

[![Tests](https://github.com/sumaia-ahmad/Supermarket-Management-System-/actions/workflows/tests.yml/badge.svg)](https://github.com/sumaia-ahmad/Supermarket-Management-System-/actions/workflows/tests.yml)

A full-stack supermarket system built with Flask, MySQL and vanilla JavaScript: categories, products with
stock tracking, and sales invoices that update the stock automatically.

| Dashboard | Products with low-stock alerts |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.jpg) | ![Products](docs/screenshots/products.jpg) |
| **New invoice** | **Invoice details** |
| ![New invoice](docs/screenshots/new-invoice.jpg) | ![Invoice details](docs/screenshots/invoice-details.jpg) |

## 🌟 Features

- **Login**: every page and API call requires a signed-in user; the cashier on an invoice is the user who created it
- **Categories and products**: create, edit and delete, with validation (no negative prices or quantities, unique barcodes)
- **Low-stock alerts**: products at or below their minimum stock are highlighted, with a count on the dashboard
- **Sales invoices**
  - Tax (configurable, 16% by default) and a percentage discount
  - Stock is checked and reduced in a single database transaction, with the product rows locked,
    so two cashiers can never sell the same last item
  - The same product on two lines is checked against the total quantity
  - Unique invoice numbers (`INV-2026-00042`)
  - Deleting an invoice puts its quantities back in stock
- **Connection pooling** for MySQL connections
- **Safe errors**: users see clear messages; internal details only go to the server log

## 🛠️ Technologies

- **Backend:** Python, Flask, mysql-connector-python (connection pool, transactions)
- **Database:** MySQL 8
- **Frontend:** HTML, CSS, JavaScript (Fetch API), served by Flask
- **Tests:** pytest against a real MySQL test database, run on every push with GitHub Actions

## 🚀 Setup

**Requirements:** Python 3.10+ and MySQL 8.

```bash
# 1. Get the code
git clone https://github.com/sumaia-ahmad/Supermarket-Management-System-.git
cd Supermarket-Management-System-

# 2. Install the dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Settings: copy the example and fill in your MySQL password and a SECRET_KEY
cp .env.example .env

# 4. Create the database and its tables, with sample categories and products
python setup_database.py --sample

# 5. Create a user account (asks for a password)
python create_user.py sumaia "Sumaia Ahmad"

# 6. Run
python app.py
```

Open **http://127.0.0.1:8000** and log in.

## 🧪 Tests

The tests create a separate database called `supermarket_test`, so your data is never touched.

```bash
TEST_DB_PASSWORD=your_mysql_password python -m pytest
```

They cover login, invoice totals, stock checks (including the same product on two lines and bad quantities),
unique invoice numbers, restoring stock on delete, product validation and low-stock alerts.

## 📁 Project Structure

```
├── app.py               # Flask app: routes, login check, error handling, serves the frontend
├── config.py            # Settings read from .env
├── create_user.py       # Create a user account from the command line
├── setup_database.py    # Create the database from schema.sql (optionally with sample data)
├── database/
│   ├── db_connection.py # Connection pool, query helpers and transactions
│   ├── schema.sql       # Tables
│   └── sample_data.sql  # Sample categories and products
├── routes/              # API endpoints: auth, categories, products, invoices, users
├── utils/validation.py  # Input checks shared by the endpoints
├── frontend/            # Pages (HTML, CSS, JavaScript)
├── tests/               # pytest suite
└── docs/screenshots/    # Images used in this README
```

## 🔌 API Endpoints

All endpoints return JSON and, except login, need a signed-in user.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | Log in with `username` and `password` |
| POST | `/api/auth/logout` | Log out |
| GET | `/api/auth/me` | Signed-in user and tax rate |
| GET, POST | `/api/categories` | List or create categories |
| GET, PUT, DELETE | `/api/categories/<id>` | One category |
| GET, POST | `/api/products` | List or create products |
| GET | `/api/products/low-stock` | Products at or below their minimum stock |
| GET, PUT, DELETE | `/api/products/<id>` | One product (a product on an invoice cannot be deleted) |
| GET, POST | `/api/invoices` | List or create invoices |
| GET, DELETE | `/api/invoices/<id>` | One invoice with its items; deleting restores stock |

Example invoice:

```json
{
  "items": [
    { "product_id": 1, "quantity": 2 },
    { "product_id": 3, "quantity": 1 }
  ],
  "discount_percent": 5,
  "payment_method": "Cash",
  "notes": "Regular customer"
}
```

## 👩‍💻 Author

**Sumaia Ahmad** · [GitHub](https://github.com/sumaia-ahmad)
