def stock(db, product_id):
    db.execute("SELECT quantity FROM products WHERE id = %s", (product_id,))
    return db.fetchone()['quantity']


def test_invoice_totals_reduce_stock_and_record_the_cashier(cashier, db, make_product):
    milk = make_product(price='2.00', quantity=10)
    response = cashier.post('/api/invoices', json={
        'items': [{'product_id': milk, 'quantity': 3}], 'discount_percent': 50
    })
    assert response.status_code == 201
    body = response.get_json()
    assert body['total'] == '3.60'  # 6.00 + 10% tax (0.60) - 50% discount (3.00)
    invoice = cashier.get(f"/api/invoices/{body['invoice_id']}").get_json()['data']
    assert invoice['subtotal'] == '6.00'
    assert invoice['tax_amount'] == '0.60'
    assert invoice['discount'] == '3.00'
    assert invoice['cashier_name'] == 'Test Cashier'
    assert stock(db, milk) == 7


def test_invoice_numbers_are_unique_and_follow_the_id(cashier, make_product):
    milk = make_product(quantity=10)
    first = cashier.post('/api/invoices', json={'items': [{'product_id': milk, 'quantity': 1}]}).get_json()
    second = cashier.post('/api/invoices', json={'items': [{'product_id': milk, 'quantity': 1}]}).get_json()
    assert first['invoice_number'] != second['invoice_number']
    assert first['invoice_number'].endswith(f"{first['invoice_id']:05d}")


def test_not_enough_stock_is_rejected_and_nothing_is_saved(cashier, db, make_product):
    milk = make_product(quantity=2)
    response = cashier.post('/api/invoices', json={'items': [{'product_id': milk, 'quantity': 3}]})
    assert response.status_code == 400
    assert 'Insufficient stock' in response.get_json()['message']
    assert stock(db, milk) == 2
    db.execute("SELECT COUNT(*) AS n FROM invoices")
    assert db.fetchone()['n'] == 0


def test_same_product_on_two_lines_is_checked_against_the_total(cashier, db, make_product):
    milk = make_product(quantity=5)
    response = cashier.post('/api/invoices', json={'items': [
        {'product_id': milk, 'quantity': 3}, {'product_id': milk, 'quantity': 3}
    ]})
    assert response.status_code == 400
    assert stock(db, milk) == 5


def test_bad_quantities_and_discounts_are_rejected(cashier, db, make_product):
    milk = make_product(quantity=5)
    for item in ({'product_id': milk, 'quantity': -2}, {'product_id': milk, 'quantity': 0},
                 {'product_id': milk, 'quantity': 1.5}):
        assert cashier.post('/api/invoices', json={'items': [item]}).status_code == 400
    too_big = cashier.post('/api/invoices', json={
        'items': [{'product_id': milk, 'quantity': 1}], 'discount_percent': 150
    })
    assert too_big.status_code == 400
    assert stock(db, milk) == 5


def test_deleting_an_invoice_puts_the_stock_back(cashier, db, make_product):
    milk = make_product(quantity=10)
    bread = make_product(name='Bread', quantity=10)
    invoice_id = cashier.post('/api/invoices', json={'items': [
        {'product_id': milk, 'quantity': 4}, {'product_id': bread, 'quantity': 2}
    ]}).get_json()['invoice_id']

    assert cashier.delete(f'/api/invoices/{invoice_id}').status_code == 200
    assert stock(db, milk) == 10
    assert stock(db, bread) == 10
    assert cashier.get(f'/api/invoices/{invoice_id}').status_code == 404
