# FoodieBite — Flask REST API Backend

A lightweight, robust Python Flask REST API for the Mini Restaurant Ordering App. Features local JSON file storage (`menu.json`, `orders.json`), server-side price calculation, strict validation, and automated order status progression.

---

## Project Structure

```
flask-backend/
├── app.py                   # Main Flask application entry point
├── requirements.txt         # Dependencies (Flask, Flask-CORS, python-dotenv)
├── .env                     # Environment configuration (PORT=5001)
├── .gitignore               # Ignored files (venv, pycache, .env)
├── data/
│   ├── menu.json            # Pre-populated menu item database
│   └── orders.json          # Persistent order records storage
├── routes/
│   ├── __init__.py
│   ├── menu_routes.py       # Menu endpoints (GET /api/menu with search & filters)
│   └── order_routes.py      # Order management endpoints (GET, POST, PATCH, DELETE)
└── services/
    ├── __init__.py
    └── data_store.py        # Asynchronous JSON file read/write layer
```

---

## Features & Implementation Details

1. **Server-Side Price Security**:
   - Order totals are calculated strictly on the server by looking up item unit prices from `menu.json`. Client-supplied price values are ignored to prevent price tampering.

2. **Automated Order Status Tracking**:
   - Computes realistic delivery status progression dynamically based on time elapsed since order creation:
     - `0 – 15 seconds`: **Pending**
     - `15 – 45 seconds`: **Preparing**
     - `45 – 90 seconds`: **Out for Delivery**
     - `> 90 seconds`: **Delivered**

3. **CORS & Environment Setup**:
   - Pre-configured with `Flask-CORS` to handle requests from Expo / React Native mobile apps seamlessly.

---

## API Reference

| Endpoint | Method | Query / Body Params | Description |
|:---|:---|:---|:---|
| `GET /health` | `GET` | None | Backend health check & server timestamp |
| `GET /api/menu` | `GET` | `?category=Main Course&search=burger` | Fetch all menu items with category & search filtering |
| `GET /api/orders` | `GET` | None | Fetch all placed orders (newest first, with live status update) |
| `POST /api/orders` | `POST` | `{ customerName, items, ... }` | Create a new order (validates items & calculates server price) |
| `PATCH /api/orders/<id>/status` | `PATCH` | `{ status: "Preparing" }` | Update order status manually |
| `DELETE /api/orders/<id>` | `DELETE` | None | Cancel/delete an order by ID |

---

### Example Order Request (`POST /api/orders`)

```json
{
  "customerName": "Vishal Vishwakarma",
  "customerPhone": "+91 98765 43210",
  "deliveryAddress": "123 MG Road, Apartment 4B",
  "notes": "Extra spicy please",
  "discountAmount": 50,
  "items": [
    { "id": "item-1", "quantity": 2 },
    { "id": "item-5", "quantity": 1 }
  ]
}
```

### Example Order Response (`201 Created`)

```json
{
  "success": true,
  "message": "Order placed successfully!",
  "data": {
    "id": "ord_1784953639286_997",
    "customerName": "Vishal Vishwakarma",
    "items": [
      {
        "menuItemId": "item-1",
        "name": "Artisanal Espresso",
        "category": "Beverages",
        "price": 299,
        "quantity": 2,
        "itemTotal": 598
      },
      {
        "menuItemId": "item-5",
        "name": "Truffle Mushroom Burger",
        "category": "Main Course",
        "price": 549,
        "quantity": 1,
        "itemTotal": 549
      }
    ],
    "discountAmount": 50,
    "totalAmount": 1127,
    "status": "Pending",
    "createdAt": "2026-07-26T09:00:00.000Z"
  }
}
```

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.8+** installed on your system
- `pip` (Python package manager)

---

### Step 1 — Navigate to the Flask Backend Directory

```bash
cd flask-backend
```

---

### Step 2 — Create and Activate a Virtual Environment

#### On Windows (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### On macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4 — Run the Flask Server

```bash
python app.py
```

> ✅ Server will start at: **`http://localhost:5001`**
>
> Test the health endpoint by visiting: `http://localhost:5001/health`

---

## 🧪 Connecting Mobile App (Expo) to Flask Backend

In your mobile app's `src/services/api.ts`, update the API port to `5001`:

```typescript
const getBaseUrl = (): string => {
  const debuggerHost = Constants.expoConfig?.hostUri;
  if (debuggerHost) {
    const host = debuggerHost.split(':')[0];
    if (host) {
      return `http://${host}:5001/api`;
    }
  }

  if (Platform.OS === 'android') {
    return 'http://10.0.2.2:5001/api';
  }
  return 'http://localhost:5001/api';
};
```

---

## Assumptions & Design Choices

1. **JSON File Storage**: Used `json` standard module with safe read/writes for zero database overhead.
2. **Server-Side Price Calculation**: Ensures total order cost is always mathematically accurate and secured against client tampering.
3. **Port 5001**: Pre-configured to run on port `5001` so it can run alongside Node.js backend (port `5000`) without port conflict.

---

## License

This project is created for evaluation purposes. All rights reserved.
