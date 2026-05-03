import os, json, sqlite3
from datetime import datetime
from flask import Flask, request, jsonify, render_template, g
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin1234')
DB_PATH = os.environ.get('DB_PATH', 'orders.db')

# ─── DB ──────────────────────────────────────────────────────────────
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA journal_mode=WAL')
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db: db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.executescript('''
            CREATE TABLE IF NOT EXISTS system_state (
                key TEXT PRIMARY KEY,
                value TEXT
            );
            CREATE TABLE IF NOT EXISTS orders (
                branch TEXT PRIMARY KEY,
                order_no TEXT,
                order_date TEXT,
                items TEXT,
                note TEXT,
                submitted INTEGER DEFAULT 0,
                submitted_at TEXT
            );
            CREATE TABLE IF NOT EXISTS order_nums (
                branch TEXT PRIMARY KEY,
                order_no TEXT
            );
        ''')
        # defaults
        db.execute("INSERT OR IGNORE INTO system_state VALUES ('order_open','1')")
        db.execute("INSERT OR IGNORE INTO system_state VALUES ('remark','')")
        db.commit()

# ─── HELPERS ─────────────────────────────────────────────────────────
def get_state_val(key):
    db = get_db()
    row = db.execute("SELECT value FROM system_state WHERE key=?", (key,)).fetchone()
    return row['value'] if row else None

def set_state_val(key, value):
    get_db().execute("INSERT OR REPLACE INTO system_state VALUES (?,?)", (key, str(value)))
    get_db().commit()

def require_admin():
    auth = request.headers.get('X-Admin-Password','')
    if auth != ADMIN_PASSWORD:
        return jsonify({'error':'Unauthorized'}), 401
    return None

# ─── ROUTES ──────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

# System state
@app.route('/api/state', methods=['GET'])
def api_get_state():
    return jsonify({
        'order_open': get_state_val('order_open') == '1',
        'remark': get_state_val('remark') or ''
    })

@app.route('/api/state', methods=['POST'])
def api_set_state():
    err = require_admin()
    if err: return err
    data = request.json
    if 'order_open' in data:
        set_state_val('order_open', '1' if data['order_open'] else '0')
    if 'remark' in data:
        set_state_val('remark', data['remark'])
    return jsonify({'ok': True})

# Admin login check
@app.route('/api/admin/login', methods=['POST'])
def api_admin_login():
    data = request.json or {}
    if data.get('password') == ADMIN_PASSWORD:
        return jsonify({'ok': True})
    return jsonify({'ok': False, 'error': 'รหัสผ่านไม่ถูกต้อง'}), 401

# Orders
@app.route('/api/orders', methods=['GET'])
def api_get_orders():
    err = require_admin()
    if err: return err
    db = get_db()
    rows = db.execute("SELECT * FROM orders").fetchall()
    result = {}
    for r in rows:
        result[r['branch']] = {
            'orderNo': r['order_no'],
            'date': r['order_date'],
            'items': json.loads(r['items'] or '{}'),
            'note': r['note'] or '',
            'submitted': bool(r['submitted']),
            'submittedAt': r['submitted_at'] or ''
        }
    return jsonify(result)

@app.route('/api/orders/<branch>', methods=['GET'])
def api_get_branch_order(branch):
    db = get_db()
    r = db.execute("SELECT * FROM orders WHERE branch=?", (branch,)).fetchone()
    if not r:
        return jsonify(None)
    return jsonify({
        'orderNo': r['order_no'],
        'date': r['order_date'],
        'items': json.loads(r['items'] or '{}'),
        'note': r['note'] or '',
        'submitted': bool(r['submitted']),
        'submittedAt': r['submitted_at'] or ''
    })

@app.route('/api/orders/<branch>', methods=['POST'])
def api_save_order(branch):
    data = request.json
    db = get_db()
    submitted = data.get('submitted', False)
    submitted_at = datetime.now().isoformat() if submitted else None
    db.execute("""
        INSERT OR REPLACE INTO orders
        (branch, order_no, order_date, items, note, submitted, submitted_at)
        VALUES (?,?,?,?,?,?,?)
    """, (
        branch,
        data.get('orderNo', ''),
        data.get('date', datetime.now().strftime('%Y-%m-%d')),
        json.dumps(data.get('items', {}), ensure_ascii=False),
        data.get('note', ''),
        1 if submitted else 0,
        submitted_at
    ))
    db.commit()
    return jsonify({'ok': True})

@app.route('/api/orders/<branch>', methods=['DELETE'])
def api_delete_order(branch):
    err = require_admin()
    if err: return err
    get_db().execute("DELETE FROM orders WHERE branch=?", (branch,))
    get_db().commit()
    return jsonify({'ok': True})

@app.route('/api/orders', methods=['DELETE'])
def api_clear_orders():
    err = require_admin()
    if err: return err
    get_db().execute("DELETE FROM orders")
    get_db().execute("DELETE FROM order_nums")
    get_db().commit()
    return jsonify({'ok': True})

# Order numbers
@app.route('/api/order-nums', methods=['GET'])
def api_get_order_nums():
    db = get_db()
    rows = db.execute("SELECT * FROM order_nums").fetchall()
    return jsonify({r['branch']: r['order_no'] for r in rows})

@app.route('/api/order-nums', methods=['POST'])
def api_save_order_nums():
    err = require_admin()
    if err: return err
    data = request.json  # {branch: orderNo}
    db = get_db()
    for branch, num in data.items():
        db.execute("INSERT OR REPLACE INTO order_nums VALUES (?,?)", (branch, num))
    db.commit()
    return jsonify({'ok': True})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)

# Init DB on startup
init_db()
