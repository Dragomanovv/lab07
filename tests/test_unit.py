import pytest
from app import validate_product

def test_valid_product():
    # Arrange & Act
    data = {'title': 'Телефон', 'price': 15000}
    errors = validate_product(data)
    # Assert
    assert errors == []

def test_empty_title():
    assert "Поле title обов'язкове" in validate_product({'title': '  ', 'price': 100})

def test_negative_price():
    assert "Поле price має бути невід'ємним числом" in validate_product({'title': 'Телефон', 'price': -50})

def test_missing_data():
    assert len(validate_product(None)) == 2

@pytest.mark.parametrize('price', [0, 99.99, 1000000])
def test_correct_prices(price):
    assert validate_product({'title': 'Товар', 'price': price}) == []