import time
import random
from datetime import datetime, timezone
from flask import request, jsonify
from services.data_store import get_menu, get_orders, save_orders

VALID_STATUSES = ['Pending', 'Confirmed', 'Preparing', 'Out for Delivery', 'Delivered', 'Cancelled']


def get_automated_status(order):
    """
    Calculates the live order status based on elapsed time since order creation.
    Mirrors the Node.js getAutomatedStatus() function exactly.

    Timeline:
        0  - 15 seconds  : Pending
        15 - 45 seconds  : Preparing
        45 - 90 seconds  : Out for Delivery
        > 90 seconds     : Delivered
    """
    if order.get('status') == 'Cancelled':
        return 'Cancelled'

    try:
        created_at_str = order.get('createdAt', '').replace('Z', '+00:00')
        created_at = datetime.fromisoformat(created_at_str)
        elapsed_seconds = (datetime.now(timezone.utc) - created_at).total_seconds()
    except (ValueError, TypeError):
        return order.get('status', 'Pending')

    if elapsed_seconds < 15:
        return 'Pending'
    elif elapsed_seconds < 45:
        return 'Preparing'
    elif elapsed_seconds < 90:
        return 'Out for Delivery'
    else:
        return 'Delivered'


def fetch_orders():
    """
    GET /api/orders
    Returns all orders with live automated status progression (newest first).
    """
    try:
        orders = get_orders()
        is_updated = False

        updated_orders = []
        for order in orders:
            if order.get('status') != 'Cancelled':
                auto_status = get_automated_status(order)
                if order.get('status') != auto_status:
                    order = {**order, 'status': auto_status}
                    is_updated = True
            updated_orders.append(order)

        if is_updated:
            save_orders(updated_orders)

        sorted_orders = list(reversed(updated_orders))

        return jsonify({
            'success': True,
            'count': len(sorted_orders),
            'data': sorted_orders
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to fetch orders',
            'message': str(e)
        }), 500


def create_order():
    """
    POST /api/orders
    Creates a new order with server-side price calculation and full validation.
    """
    try:
        body = request.get_json(silent=True) or {}

        customer_name = body.get('customerName', '')
        items = body.get('items', [])
        customer_phone = body.get('customerPhone', '')
        delivery_address = body.get('deliveryAddress', '')
        notes = body.get('notes', '')
        discount_amount = body.get('discountAmount', 0)

        # Validation 1: Customer name required
        if not customer_name or not isinstance(customer_name, str) or not customer_name.strip():
            return jsonify({'success': False, 'error': 'Customer name is required.'}), 400

        # Validation 2: At least one item required
        if not items or not isinstance(items, list) or len(items) == 0:
            return jsonify({
                'success': False,
                'error': 'At least one menu item must be selected for an order.'
            }), 400

        # Build menu lookup map
        menu_items = get_menu()
        menu_map = {item['id']: item for item in menu_items}

        calculated_total = 0.0
        validated_order_items = []

        # Validation 3: Verify each item and compute price server-side
        for order_item in items:
            target_id = order_item.get('id') or order_item.get('menuItemId')
            try:
                qty = int(order_item.get('quantity', 1))
            except (ValueError, TypeError):
                qty = 1

            if not target_id:
                return jsonify({'success': False, 'error': 'Invalid order payload. Missing item ID.'}), 400

            if qty <= 0:
                return jsonify({'success': False, 'error': 'Invalid quantity for item.'}), 400

            menu_item = menu_map.get(target_id)
            if not menu_item:
                return jsonify({
                    'success': False,
                    'error': f'Menu item with ID "{target_id}" does not exist.'
                }), 400

            item_total = round(menu_item['price'] * qty, 2)
            calculated_total += item_total

            validated_order_items.append({
                'menuItemId': menu_item['id'],
                'name': menu_item['name'],
                'category': menu_item['category'],
                'price': menu_item['price'],
                'quantity': qty,
                'itemTotal': item_total
            })

        # Apply delivery fee and discount
        applied_discount = float(discount_amount) if discount_amount else 0.0
        delivery_fee = 30.0 if calculated_total > 0 else 0.0
        final_total = max(0.0, round(calculated_total + delivery_fee - applied_discount, 2))

        # Build the new order object
        timestamp_ms = int(time.time() * 1000)
        rand_suffix = random.randint(0, 999)
        new_order = {
            'id': f'ord_{timestamp_ms}_{rand_suffix}',
            'customerName': customer_name.strip(),
            'customerPhone': customer_phone.strip() if customer_phone else None,
            'deliveryAddress': delivery_address.strip() if delivery_address else None,
            'notes': notes.strip() if notes else None,
            'items': validated_order_items,
            'discountAmount': applied_discount,
            'totalAmount': final_total,
            'status': 'Pending',
            'createdAt': datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        }

        existing_orders = get_orders()
        existing_orders.append(new_order)
        save_orders(existing_orders)

        return jsonify({
            'success': True,
            'message': 'Order placed successfully!',
            'data': new_order
        }), 201

    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to create order',
            'message': str(e)
        }), 500


def update_order_status(order_id):
    """
    PATCH /api/orders/<order_id>/status
    Manually updates the status of an existing order.
    """
    try:
        body = request.get_json(silent=True) or {}
        status = body.get('status', '')

        if status not in VALID_STATUSES:
            return jsonify({
                'success': False,
                'error': f'Invalid status "{status}". Must be one of: {", ".join(VALID_STATUSES)}'
            }), 400

        existing_orders = get_orders()
        order = next((o for o in existing_orders if o['id'] == order_id), None)

        if not order:
            return jsonify({'success': False, 'error': f'Order "{order_id}" not found.'}), 404

        order['status'] = status
        save_orders(existing_orders)

        return jsonify({
            'success': True,
            'message': f'Order status updated to "{status}"',
            'data': order
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to update order status',
            'message': str(e)
        }), 500


def delete_order(order_id):
    """
    DELETE /api/orders/<order_id>
    Cancels an order by marking its status as 'Cancelled'.
    """
    try:
        if not order_id:
            return jsonify({'success': False, 'error': 'Order ID is required.'}), 400

        existing_orders = get_orders()
        order_index = next(
            (i for i, o in enumerate(existing_orders) if o['id'] == order_id), None
        )

        if order_index is None:
            return jsonify({
                'success': False,
                'error': f'Order with ID "{order_id}" was not found.'
            }), 404

        existing_orders[order_index]['status'] = 'Cancelled'
        save_orders(existing_orders)

        return jsonify({
            'success': True,
            'message': f'Order "{order_id}" has been cancelled.',
            'data': existing_orders[order_index]
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to cancel order',
            'message': str(e)
        }), 500
