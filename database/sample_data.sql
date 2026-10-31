-- Sample categories and products, loaded by:  python setup_database.py --sample

INSERT INTO categories (name, description) VALUES
    ('Dairy', 'Milk, cheese and yogurt'),
    ('Bakery', 'Bread and pastries'),
    ('Beverages', 'Water, juice and soft drinks'),
    ('Pantry', 'Rice, pasta, oil and canned food'),
    ('Cleaning', 'Detergents and household supplies');

INSERT INTO products (name, barcode, price, cost_price, quantity, min_stock, category_id, expiry_date) VALUES
    ('Milk 1L', '6201000000011', 1.20, 0.90, 40, 10, 1, '2026-11-12'),
    ('White Cheese 500g', '6201000000028', 3.50, 2.60, 6, 8, 1, '2026-11-25'),
    ('Yogurt 1kg', '6201000000035', 1.80, 1.30, 22, 10, 1, '2026-11-10'),
    ('Arabic Bread', '6201000000042', 0.50, 0.30, 60, 20, 2, NULL),
    ('Croissant', '6201000000059', 0.80, 0.45, 25, 10, 2, NULL),
    ('Ka''ak', '6201000000066', 1.00, 0.60, 18, 8, 2, NULL),
    ('Water 1.5L', '6201000000073', 0.40, 0.25, 100, 30, 3, NULL),
    ('Orange Juice 1L', '6201000000080', 2.00, 1.40, 4, 6, 3, '2027-02-01'),
    ('Cola 330ml', '6201000000097', 0.60, 0.38, 48, 24, 3, '2027-05-01'),
    ('Rice 2kg', '6201000000103', 3.20, 2.40, 30, 10, 4, '2027-09-01'),
    ('Pasta 500g', '6201000000110', 0.90, 0.55, 45, 15, 4, '2027-06-01'),
    ('Olive Oil 1L', '6201000000127', 7.50, 5.80, 12, 5, 4, '2027-12-01'),
    ('Tomato Paste 400g', '6201000000134', 1.10, 0.70, 7, 10, 4, '2028-01-01'),
    ('Dish Soap 750ml', '6201000000141', 1.60, 1.05, 20, 8, 5, NULL),
    ('Laundry Powder 3kg', '6201000000158', 6.00, 4.40, 9, 4, 5, NULL);
