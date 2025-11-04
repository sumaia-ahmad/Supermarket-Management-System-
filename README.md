# 🛒 Supermarket Management API

A full-stack supermarket management system built with Flask, MySQL, and vanilla JavaScript.

## 🌟 Features

- **Categories Management**: Create, read, update, and delete product categories
- **Products Management**: Full CRUD operations for products with stock tracking
- **Invoice System**: Create invoices with automatic stock reduction and tax calculation
- **Connection Pooling**: Efficient database connection management
- **REST API**: Clean RESTful API architecture
- **Responsive Frontend**: Modern, user-friendly interface

## 🛠️ Technologies Used

### Backend
- **Flask**: Python web framework
- **MySQL**: Relational database
- **Flask-CORS**: Cross-origin resource sharing
- **mysql-connector-python**: MySQL database connector with connection pooling

### Frontend
- **HTML5/CSS3**: Structure and styling
- **JavaScript (ES6+)**: Client-side logic
- **Fetch API**: HTTP requests

## 📋 Prerequisites

- Python 3.8+
- MySQL 5.7+ or MariaDB
- pip (Python package manager)

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/sumaia-ahmad/supermarket-api.git
cd supermarket-api
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Database Setup

Create a MySQL database:
```sql
CREATE DATABASE supermarket_db;
USE supermarket_db;
```

Create the required tables:
```sql
-- Categories Table
CREATE TABLE categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products Table
CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    category_id INT,
    price DECIMAL(10, 2) NOT NULL,
    quantity INT NOT NULL DEFAULT 0,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);

-- Invoices Table
CREATE TABLE invoices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_number VARCHAR(50) NOT NULL UNIQUE,
    subtotal DECIMAL(10, 2) NOT NULL,
    tax_percentage DECIMAL(5, 2) NOT NULL,
    tax_amount DECIMAL(10, 2) NOT NULL,
    discount DECIMAL(10, 2) DEFAULT 0,
    total DECIMAL(10, 2) NOT NULL,
    payment_method VARCHAR(50) DEFAULT 'Cash',
    notes TEXT,
    cashier_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Invoice Items Table
CREATE TABLE invoice_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_id INT NOT NULL,
    product_id INT NOT NULL,
    product_name VARCHAR(200) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);
```

### 4. Configure Database Connection

Edit `config.py` and update your database credentials:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'your_username',
    'password': 'your_password',
    'database': 'supermarket_db'
}
```

**⚠️ Important**: Never commit `.env` or `config.py` with real credentials to GitHub!

### 5. Run the Application

```bash
python app.py
```

The API will be available at: `http://127.0.0.1:8000`

### 6. Access the Frontend

Open `frontend/index.html` in your browser, or use a local server:
```bash
cd frontend
python -m http.server 3000
```

Then visit: `http://localhost:3000`

## 📁 Project Structure

```
supermarket-api/
├── app.py                  # Main Flask application
├── config.py              # Configuration file
├── requirements.txt       # Python dependencies
├── database/
│   ├── __init__.py
│   ├── db_connection.py   # Database connection pooling
│   └── update_schema.sql  # Database schema updates
├── routes/
│   ├── categories.py      # Categories API endpoints
│   ├── products.py        # Products API endpoints
│   └── invoices.py        # Invoices API endpoints
└── frontend/
    ├── index.html         # Dashboard
    ├── categories.html    # Categories management
    ├── products.html      # Products management
    ├── invoices.html      # Invoice creation
    ├── css/
    │   └── style.css      # Styling
    └── js/
        ├── categories.js  # Categories logic
        ├── products.js    # Products logic
        └── invoices.js    # Invoices logic
```

## 🔌 API Endpoints

### Categories
- `GET /api/categories` - Get all categories
- `GET /api/categories/<id>` - Get single category
- `POST /api/categories` - Create category
- `PUT /api/categories/<id>` - Update category
- `DELETE /api/categories/<id>` - Delete category

### Products
- `GET /api/products` - Get all products
- `GET /api/products/<id>` - Get single product
- `POST /api/products` - Create product
- `PUT /api/products/<id>` - Update product
- `DELETE /api/products/<id>` - Delete product

### Invoices
- `GET /api/invoices` - Get all invoices
- `GET /api/invoices/<id>` - Get single invoice with items
- `POST /api/invoices` - Create invoice
- `DELETE /api/invoices/<id>` - Delete invoice

## 💡 Key Features Explained

### Connection Pooling
The application uses MySQL connection pooling for efficient database connections, reducing overhead and improving performance.

### Invoice System
- Automatic invoice numbering (INV-YEAR-XXX)
- Tax calculation (16%)
- Discount support
- Automatic stock reduction
- Transaction-based operations (rollback on error)

### Error Handling
Comprehensive error handling with meaningful messages for:
- Database connection failures
- Validation errors
- Stock insufficiency
- Missing required fields

## 🧪 Testing

Example invoice creation:
```json
{
  "cashier_name": "John Doe",
  "payment_method": "Cash",
  "discount": 5,
  "notes": "Customer requested gift wrapping",
  "items": [
    {
      "product_id": 1,
      "quantity": 2
    },
    {
      "product_id": 3,
      "quantity": 1
    }
  ]
}
```

## 🔒 Security Notes

- Never commit sensitive files (`.env`, `config.py` with credentials)
- Use `.gitignore` to exclude sensitive files
- In production, use environment variables for configuration
- Implement authentication and authorization
- Use HTTPS in production

## 🐛 Troubleshooting

### Invoice Creation Fails
If you get "cashier_name is required" error:
1. Run the SQL update script in `database/update_schema.sql`
2. Make sure all required fields are filled in the frontend

### Database Connection Error
1. Check MySQL is running
2. Verify credentials in `config.py`
3. Ensure database exists

## 📝 License

This project is open source and available for educational purposes.

## 👩‍💻 Author

**Sumaia Ahmad**
- GitHub: [@sumaia-ahmad](https://github.com/sumaia-ahmad)
- Email: somayaahmad013@gmail.com

## 🙏 Acknowledgments

Built as a learning project to demonstrate:
- Flask REST API development
- MySQL database design
- Frontend-backend integration
- Connection pooling
- Transaction management
