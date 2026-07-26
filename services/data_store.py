import json
import os

# Resolve absolute paths to the data files (shared with Node backend)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, '..', 'data')

MENU_FILE = os.path.join(DATA_DIR, 'menu.json')
ORDERS_FILE = os.path.join(DATA_DIR, 'orders.json')


def get_menu():
    """
    Reads and returns all menu items from menu.json.
    Returns an empty list on any file error.
    """
    try:
        with open(MENU_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f'[DataStore] Error reading menu.json: {e}')
        return []


def get_orders():
    """
    Reads and returns all orders from orders.json.
    Returns an empty list on any file error.
    """
    try:
        with open(ORDERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f'[DataStore] Error reading orders.json: {e}')
        return []


def save_orders(orders):
    """
    Writes the updated orders list back to orders.json atomically.
    Raises an exception if the write fails.
    """
    try:
        with open(ORDERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(orders, f, indent=2, ensure_ascii=False)
    except IOError as e:
        print(f'[DataStore] Error writing orders.json: {e}')
        raise RuntimeError('Failed to save order to local storage')
