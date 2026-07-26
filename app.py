import os
import time
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

app = Flask(__name__)

# Enable CORS for all origins (required for Expo mobile app requests)
CORS(app)

PORT = int(os.getenv('PORT', 5001))

# ---------------------------------------------------------------------------
# Import route functions directly — avoids Flask 3.x blueprint double-register
# ---------------------------------------------------------------------------
from routes.menu_routes import fetch_menu
from routes.order_routes import fetch_orders, create_order, update_order_status, delete_order


# ---------------------------------------------------------------------------
# Request Logger
# ---------------------------------------------------------------------------
@app.before_request
def log_request():
    timestamp = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    print(f'[{timestamp}] {request.method} {request.path}')


# ---------------------------------------------------------------------------
# Health Check
# ---------------------------------------------------------------------------
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'OK',
        'uptime': round(time.process_time(), 2),
        'timestamp': datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    }), 200


# ---------------------------------------------------------------------------
# Menu Routes  (both /api/menu and /menu prefixes)
# ---------------------------------------------------------------------------
@app.route('/api/menu', methods=['GET'])
@app.route('/api/menu/', methods=['GET'])
@app.route('/menu', methods=['GET'])
@app.route('/menu/', methods=['GET'])
def api_fetch_menu():
    return fetch_menu()


# ---------------------------------------------------------------------------
# Order Routes  (both /api/orders and /orders prefixes)
# ---------------------------------------------------------------------------
@app.route('/api/orders', methods=['GET'])
@app.route('/api/orders/', methods=['GET'])
@app.route('/orders', methods=['GET'])
@app.route('/orders/', methods=['GET'])
def api_fetch_orders():
    return fetch_orders()


@app.route('/api/orders', methods=['POST'])
@app.route('/api/orders/', methods=['POST'])
@app.route('/orders', methods=['POST'])
@app.route('/orders/', methods=['POST'])
def api_create_order():
    return create_order()


@app.route('/api/orders/<order_id>/status', methods=['PATCH'])
@app.route('/orders/<order_id>/status', methods=['PATCH'])
def api_update_order_status(order_id):
    return update_order_status(order_id)


@app.route('/api/orders/<order_id>', methods=['DELETE'])
@app.route('/orders/<order_id>', methods=['DELETE'])
def api_delete_order(order_id):
    return delete_order(order_id)


# ---------------------------------------------------------------------------
# 404 Handler
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def not_found(e):
    return jsonify({
        'success': False,
        'error': f'Route {request.path} not found.'
    }), 404


# ---------------------------------------------------------------------------
# Global Error Handler
# ---------------------------------------------------------------------------
@app.errorhandler(Exception)
def handle_exception(e):
    print(f'[Server] Unhandled error: {e}')
    return jsonify({
        'success': False,
        'error': 'Internal Server Error',
        'message': str(e)
    }), 500


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    print('=============================================')
    print(f'  Flask Restaurant Backend  —  port {PORT}')
    print(f'  Health  : http://localhost:{PORT}/health')
    print(f'  Menu    : http://localhost:{PORT}/api/menu')
    print(f'  Orders  : http://localhost:{PORT}/api/orders')
    print('=============================================')
    app.run(host='0.0.0.0', port=PORT, debug=True)
