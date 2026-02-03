"""
Flask API Backend for Multi-Tier Application
Provides REST endpoints with PostgreSQL storage and Redis caching
"""

import os
import json
from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
import redis

app = Flask(__name__)
CORS(app)

# Configuration from environment variables
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@db:5432/appdb')
REDIS_URL = os.getenv('REDIS_URL', 'redis://redis:6379/0')
CACHE_TTL = int(os.getenv('CACHE_TTL', 300))

# Initialize Redis client
redis_client = None

def get_redis():
    """Get Redis connection with lazy initialization"""
    global redis_client
    if redis_client is None:
        redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    return redis_client

def get_db_connection():
    """Create a new database connection"""
    conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    return conn

def init_db():
    """Initialize database tables"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    cur.close()
    conn.close()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint for container orchestration"""
    health = {
        'status': 'healthy',
        'service': 'backend-api',
        'database': 'unknown',
        'cache': 'unknown'
    }

    # Check database connection
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT 1')
        cur.close()
        conn.close()
        health['database'] = 'connected'
    except Exception as e:
        health['database'] = f'error: {str(e)}'
        health['status'] = 'degraded'

    # Check Redis connection
    try:
        get_redis().ping()
        health['cache'] = 'connected'
    except Exception as e:
        health['cache'] = f'error: {str(e)}'
        health['status'] = 'degraded'

    status_code = 200 if health['status'] == 'healthy' else 503
    return jsonify(health), status_code

@app.route('/api/items', methods=['GET'])
def get_items():
    """Get all items with Redis caching"""
    cache_key = 'items:all'

    # Try cache first
    try:
        cached = get_redis().get(cache_key)
        if cached:
            return jsonify({'items': json.loads(cached), 'source': 'cache'})
    except Exception:
        pass

    # Fetch from database
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM items ORDER BY created_at DESC')
    items = cur.fetchall()
    cur.close()
    conn.close()

    # Convert to list of dicts for JSON serialization
    items_list = [dict(item) for item in items]
    for item in items_list:
        if item.get('created_at'):
            item['created_at'] = item['created_at'].isoformat()

    # Cache the result
    try:
        get_redis().setex(cache_key, CACHE_TTL, json.dumps(items_list))
    except Exception:
        pass

    return jsonify({'items': items_list, 'source': 'database'})

@app.route('/api/items', methods=['POST'])
def create_item():
    """Create a new item"""
    data = request.get_json()

    if not data or 'name' not in data:
        return jsonify({'error': 'Name is required'}), 400

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO items (name, description) VALUES (%s, %s) RETURNING *',
        (data['name'], data.get('description', ''))
    )
    item = dict(cur.fetchone())
    conn.commit()
    cur.close()
    conn.close()

    if item.get('created_at'):
        item['created_at'] = item['created_at'].isoformat()

    # Invalidate cache
    try:
        get_redis().delete('items:all')
    except Exception:
        pass

    return jsonify(item), 201

@app.route('/api/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """Get a single item by ID"""
    cache_key = f'items:{item_id}'

    # Try cache first
    try:
        cached = get_redis().get(cache_key)
        if cached:
            return jsonify({'item': json.loads(cached), 'source': 'cache'})
    except Exception:
        pass

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM items WHERE id = %s', (item_id,))
    item = cur.fetchone()
    cur.close()
    conn.close()

    if not item:
        return jsonify({'error': 'Item not found'}), 404

    item_dict = dict(item)
    if item_dict.get('created_at'):
        item_dict['created_at'] = item_dict['created_at'].isoformat()

    # Cache the result
    try:
        get_redis().setex(cache_key, CACHE_TTL, json.dumps(item_dict))
    except Exception:
        pass

    return jsonify({'item': item_dict, 'source': 'database'})

@app.route('/api/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Delete an item by ID"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM items WHERE id = %s RETURNING id', (item_id,))
    deleted = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    if not deleted:
        return jsonify({'error': 'Item not found'}), 404

    # Invalidate caches
    try:
        get_redis().delete('items:all', f'items:{item_id}')
    except Exception:
        pass

    return jsonify({'message': 'Item deleted successfully'})

# Initialize database tables on startup (runs under both gunicorn and direct execution)
with app.app_context():
    init_db()

if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)
