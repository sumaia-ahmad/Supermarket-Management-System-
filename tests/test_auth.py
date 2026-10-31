def test_api_needs_login(client):
    assert client.get('/api/products').status_code == 401
    assert client.post('/api/invoices', json={}).status_code == 401


def test_wrong_password_is_rejected(client):
    response = client.post('/api/auth/login', json={'username': 'cashier', 'password': 'wrong'})
    assert response.status_code == 401


def test_login_and_logout(cashier):
    assert cashier.get('/api/auth/me').get_json()['data']['full_name'] == 'Test Cashier'
    cashier.post('/api/auth/logout')
    assert cashier.get('/api/products').status_code == 401
