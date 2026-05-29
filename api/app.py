from flask import Flask, jsonify
from clickhouse_driver import Client
import redis
import time
import sys

app = Flask(__name__)

# Подключение к ClickHouse с обработкой ошибок
try:
    ch = Client(host='localhost', port=9000)
    ch.execute('SELECT 1')
    print("✓ Connected to ClickHouse", file=sys.stderr)
except Exception as e:
    print(f"✗ ClickHouse connection error: {e}", file=sys.stderr)
    ch = None

# Подключение к Redis с обработкой ошибок
try:
    r = redis.Redis(host='localhost', port=6379, decode_responses=True)
    r.ping()
    print("✓ Connected to Redis", file=sys.stderr)
except Exception as e:
    print(f"✗ Redis connection error: {e}", file=sys.stderr)
    r = None

# Корневой маршрут (главная страница)
@app.route('/')
def home():
    return jsonify({
        "status": "running",
        "message": "RealTime Event Analytics Platform (REAP)",
        "services": {
            "clickhouse": ch is not None,
            "redis": r is not None
        },
        "available_endpoints": {
            "GET /": "This help page",
            "GET /top_products": "Top 10 products from Redis cache",
            "GET /stats/{event_type}/{hours_back}": "Analytics from ClickHouse (event_type: view/cart/purchase)",
            "GET /health": "Health check"
        }
    })

# Топ продуктов из Redis
@app.route('/top_products')
def top_products():
    if r is None:
        return jsonify({
            "error": "Redis not connected",
            "message": "Make sure Redis container is running: docker-compose up -d"
        }), 503
    
    try:
        data = r.zrevrange('top_products_last_5min', 0, 9, withscores=True)
        if not data:
            return jsonify({
                "message": "No data yet. Waiting for consumer to process events...",
                "data": []
            })
        
        result = [{'product': p, 'views': int(s)} for p, s in data]
        return jsonify({
            "source": "Redis Cache",
            "updated": "last 5 minutes",
            "data": result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Статистика из ClickHouse
@app.route('/stats/<event_type>/<int:hours_back>')
def stats(event_type, hours_back):
    if ch is None:
        return jsonify({
            "error": "ClickHouse not connected",
            "message": "Make sure ClickHouse container is running: docker-compose up -d"
        }), 503
    
    try:
        ts = int(time.time()) - hours_back * 3600
        q = '''
        SELECT toStartOfHour(toDateTime(timestamp)) AS hour,
               count() AS events,
               uniq(user_id) AS users
        FROM user_events
        WHERE event_type = %(type)s
          AND timestamp > %(ts)s
        GROUP BY hour
        ORDER BY hour
        LIMIT 100
        '''
        res = ch.execute(q, {'type': event_type, 'ts': ts})
        
        if not res:
            return jsonify({
                "message": f"No data for '{event_type}' in the last {hours_back} hours",
                "data": []
            })
        
        return jsonify({
            "event_type": event_type,
            "hours_back": hours_back,
            "source": "ClickHouse Analytics",
            "data": [{'hour': str(h), 'events': e, 'users': u} for h, e, u in res]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Проверка здоровья
@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "timestamp": int(time.time()),
        "services": {
            "clickhouse": ch is not None,
            "redis": r is not None
        }
    })

# Обработчик ошибки 404
@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "error": "Not Found",
        "message": "Available endpoints: /, /top_products, /stats/{type}/{hours}, /health"
    }), 404

if __name__ == '__main__':
    print("\n" + "="*60, file=sys.stderr)
    print("REAP API Server Starting...", file=sys.stderr)
    print("="*60, file=sys.stderr)
    app.run(host='0.0.0.0', port=5000, debug=True)
