-- Optional sample data:  mysql -u root -p supermarket_db < database/sample_data.sql

INSERT INTO categories (name, description) VALUES
    ('Dairy', 'Milk, cheese and yogurt'),
    ('Bakery', 'Bread and pastries'),
    ('Beverages', 'Water, juice and soft drinks');

INSERT INTO products (name, barcode, price, cost_price, quantity, min_stock, category_id) VALUES
    ('Milk 1L', '6201000000011', 1.20, 0.90, 40, 10, 1),
    ('White Cheese 500g', '6201000000028', 3.50, 2.60, 6, 8, 1),
    ('Arabic Bread', '6201000000035', 0.50, 0.30, 60, 20, 2),
    ('Croissant', '6201000000042', 0.80, 0.45, 25, 10, 2),
    ('Water 1.5L', '6201000000059', 0.40, 0.25, 100, 30, 3),
    ('Orange Juice 1L', '6201000000066', 2.00, 1.40, 4, 6, 3);
