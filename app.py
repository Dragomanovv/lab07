from flask import Flask, request, jsonify, render_template_string, g
import sqlite3

app = Flask(__name__)
app.config['DATABASE'] = 'db.sqlite'

# --- 1. РОБОТА З БАЗОЮ ДАНИХ ---
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.executescript('''
        CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, price REAL);
    ''')
    count = db.execute('SELECT COUNT(*) FROM products').fetchone()[0]
    if count == 0:
        db.execute("INSERT INTO products (title, price) VALUES ('Ноутбук Lenovo', 25000)")
        db.execute("INSERT INTO products (title, price) VALUES ('Мишка Logitech', 1200)")
        db.commit()

# --- 2. ФУНКЦІЯ ДЛЯ UNIT ТЕСТІВ ---
def validate_product(data):
    errors = []
    if not data or 'title' not in data or not str(data.get('title', '')).strip():
        errors.append("Поле title обов'язкове")
    price = (data or {}).get('price')
    if not isinstance(price, (int, float)) or price < 0:
        errors.append("Поле price має бути невід'ємним числом")
    return errors

# --- 3. API ---
@app.route('/api/v1/products', methods=['GET'])
def api_get_products():
    db = get_db()
    rows = db.execute('SELECT * FROM products').fetchall()
    return jsonify([dict(row) for row in rows]), 200

@app.route('/api/v1/products', methods=['POST'])
def api_create_product():
    data = request.get_json(silent=True)
    
    errors = validate_product(data)
    if errors:
        return jsonify({'error': errors}), 400
    
    db = get_db()
    cursor = db.execute('INSERT INTO products (title, price) VALUES (?, ?)', (data['title'], data['price']))
    db.commit()
    return jsonify({'id': cursor.lastrowid, 'title': data['title'], 'price': data['price']}), 201

@app.route('/api/v1/products/<int:product_id>', methods=['GET'])
def api_get_single_product(product_id):
    db = get_db()
    row = db.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    if row is None:
        return jsonify({'error': 'Товар не знайдено'}), 404
    return jsonify(dict(row)), 200

# --- 4. СТОРІНКА ---
HTML_PAGE = """
<!DOCTYPE html><html><head><meta charset="UTF-8"><title>Лаба 7</title></head>
<body><h1>Працює!</h1><p>Сторінка для перевірки.</p></body></html>
"""
@app.route('/api-demo')
def api_demo():
    return render_template_string(HTML_PAGE)

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True)