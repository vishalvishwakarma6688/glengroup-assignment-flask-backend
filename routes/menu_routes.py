from flask import request, jsonify
from services.data_store import get_menu


def fetch_menu():
    """
    GET /api/menu
    Returns all menu items with optional filtering by category and/or search query.

    Query params:
        category (str): Filter items by category name (case-insensitive)
        search   (str): Search items by name, description, or category
    """
    try:
        menu_items = get_menu()

        category = request.args.get('category', '').strip()
        search = request.args.get('search', '').strip().lower()

        # Filter by category (ignore if 'All' or empty)
        if category and category.lower() != 'all':
            menu_items = [
                item for item in menu_items
                if item.get('category', '').lower() == category.lower()
            ]

        # Filter by search query across name, description, category
        if search:
            menu_items = [
                item for item in menu_items
                if search in item.get('name', '').lower()
                or search in item.get('description', '').lower()
                or search in item.get('category', '').lower()
            ]

        return jsonify({
            'success': True,
            'count': len(menu_items),
            'data': menu_items
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to fetch menu items',
            'message': str(e)
        }), 500
