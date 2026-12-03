def test_get_products(client):
    response = client.get('/api/v1/products')
    assert response.status_code == 200
    # У базі вже є 2 товари (додаються при ініціалізації)
    assert len(response.json) >= 2

def test_create_product(client):
    # Arrange
    product = {'title': 'Новий Товар', 'price': 500}
    # Act
    response = client.post('/api/v1/products', json=product)
    # Assert
    assert response.status_code == 201
    assert response.json['title'] == 'Новий Товар'

def test_create_invalid_product(client):
    response = client.post('/api/v1/products', json={'title': ''})
    assert response.status_code == 400

def test_get_single_product(client):
    # ID 1 існує за замовчуванням
    response = client.get('/api/v1/products/1')
    assert response.status_code == 200
    assert 'title' in response.json

def test_get_unknown_product(client):
    response = client.get('/api/v1/products/999')
    assert response.status_code == 404