from flask import Flask, jsonify
import time
import random

app = Flask(__name__)

# Генерация тестовых данных
def generate_mock_top_products():
    products = [f"product_{i}" for i in range(1, 11)]
    return [{"product": p, "views": random.randint(50, 500)} for p in products]

def generate_mock_stats(event_type, hours):
    data = []
    for i in range(min(hours, 24)):
        data.append({
            "hour": f"2026-05-29 {14 - i:02d}:00",
            "events": random.randint(100, 1000),
            "users": random.randint(20, 200)
        })
    return data

@app.route('/')
def home():
    return jsonify({
        "status": "running",
        "message": "REAP API (Demo Mode - Mock Data)",
        "mode": "DEMO - No Docker required",
        "endpoints": {
            "GET /": "This help",
            "GET /top_products": "Mock top products",
            "GET /stats/{type}/{hours}": "Mock statistics",
            "GET /health": "Health check"
        }
    })

@app.route('/top_products')
def top_products():
    return jsonify({
        "source": "Mock Data (Demo Mode)",
        "message": "Real implementation would use Redis cache",
        "data": generate_mock_top_products()
    })

@app.route('/stats/<event_type>/<int:hours_back>')
def stats(event_type, hours_back):
    return jsonify({
        "event_type": event_type,
        "hours_back": hours_back,
        "source": "Mock Data (Demo Mode)",
        "message": "Real implementation would query ClickHouse",
        "data": generate_mock_stats(event_type, hours_back)
    })

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "timestamp": time.time(),
        "mode": "DEMO"
    })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("REAP API - DEMO MODE (No Docker Required)")
    print("="*50)
    print("Available endpoints:")
    print("  - http://localhost:5000/")
    print("  - http://localhost:5000/top_products")
    print("  - http://localhost:5000/stats/view/24")
    print("  - http://localhost:5000/health")
    print("="*50 + "\n")
    app.run(host='0.0.0.0', port=5000, debug=True)
