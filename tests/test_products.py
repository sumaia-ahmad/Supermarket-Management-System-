def test_product_validation(cashier):
    assert cashier.post('/api/products', json={'name': 'Milk', 'price': -1}).status_code == 400
    assert cashier.post('/api/products', json={'name': 'Milk', 'price': 2, 'quantity': -5}).status_code == 400
    assert cashier.post('/api/products', json={'name': '', 'price': 2}).status_code == 400
    assert cashier.post('/api/products', json={'name': 'Milk', 'price': 2, 'category_id': 999}).status_code == 400
    assert cashier.post('/api/products', json={'name': 'Milk', 'price': '2.50', 'quantity': 4}).status_code == 201


def test_duplicate_barcode_is_rejected(cashier):
    cashier.post('/api/products', json={'name': 'Milk', 'price': 2, 'barcode': '123'})
    response = cashier.post('/api/products', json={'name': 'Juice', 'price': 3, 'barcode': '123'})
    assert response.status_code == 409


def test_low_stock_list(cashier, make_product):
    make_product(name='Milk', quantity=3, min_stock=5)
    make_product(name='Bread', quantity=20, min_stock=5)
    low = cashier.get('/api/products/low-stock').get_json()
    assert [p['name'] for p in low['data']] == ['Milk']


def test_product_on_an_invoice_cannot_be_deleted(cashier, make_product):
    milk = make_product(quantity=5)
    cashier.post('/api/invoices', json={'items': [{'product_id': milk, 'quantity': 1}]})
    assert cashier.delete(f'/api/products/{milk}').status_code == 409


def test_unexpected_errors_do_not_leak_details(cashier, monkeypatch):
    from database import Database

    def broken(*args, **kwargs):
        raise RuntimeError('secret internal detail')

    monkeypatch.setattr(Database, 'execute_query', broken)
    response = cashier.get('/api/categories')
    assert response.status_code == 500
    assert 'secret' not in response.get_json()['message']
