# SmartBite Restaurant - Modern Ordering and Management System

A full-stack, responsive Restaurant Ordering and Management System built with **Python (Flask)**, **JavaScript**, **Bootstrap 5**, and connected to a live **MongoDB** NoSQL database via **PyMongo**.

Designed for academic demonstration of real NoSQL database architecture, practical REST API engineering, role-based security, and modern UI/UX design principles.

---

## 1. Project Introduction

**SmartBite Restaurant** is a modern dining and food delivery platform based in Kampala, Uganda. It showcases a complete customer-facing digital ordering experience coupled with an administrative back-office portal. The system models realistic restaurant operations: browsing categorized food items, calculating totals server-side using verified database prices, tracking order lifecycles in real time, and deriving live business intelligence metrics via MongoDB aggregation pipelines.

---

## 2. Problem Statement

Traditional paper-based or basic relational restaurant setups often suffer from:
1. **Rigid Schemas:** Menu items, combo deals, dietary attributes, and changing ingredients require painful database migrations in relational tables.
2. **Inflexible Order Historiography:** In relational setups, changes to a menu item's price often retroactively distort past orders unless complex historical snapshot tables are maintained.
3. **Disconnected Systems:** Orders taken by phone or cashier fail to offer customers real-time visibility into whether meals are pending, preparing, ready, or completed.
4. **Untrusted Client Totals:** Web shops that rely on prices submitted by client-side browser JavaScript expose restaurants to price-tampering vulnerabilities.

---

## 3. Project Objectives

1. **Demonstrate NoSQL Document Modeling:** Use MongoDB's document model with embedded document arrays (ordered items) alongside referenced documents (customer profiles, payments).
2. **Ensure Real Database Integration:** Eliminate hardcoded mock data. Every dish, category, user, order, and payment is stored and queried in MongoDB.
3. **Enforce Server-Side Integrity:** Guarantee that order subtotals, delivery fees, and grand totals are calculated server-side by fetching authoritative prices directly from MongoDB.
4. **Implement Secure Role-Based Access Control (RBAC):** Provide password hashing with Werkzeug and protect administrative routes from unauthorized access.
5. **Provide a Clean, Modern UI:** White background with dark green (`#1b4332`) and orange/gold accents, mobile-first responsive design, interactive cart, and stepper order tracking.

---

## 4. Technologies Used

### Frontend
- **HTML5 & CSS3:** Semantic markup with custom CSS variables, rounded cards, and smooth hover animations.
- **JavaScript (Vanilla ES6+):** Responsive cart management (`localStorage`), dynamic DOM rendering, and asynchronous `fetch()` API calls.
- **Bootstrap 5.3:** Responsive grid system, modals, toggles, form controls, and navbar components.
- **Font Awesome 6:** Iconography across menu categories, navigation, statuses, and metric cards.

### Backend
- **Python 3.12:** High-performance, clean backend execution.
- **Flask 3.x:** Lightweight, modular micro-framework using Blueprints (`auth`, `menu`, `orders`, `admin`).
- **Werkzeug Security:** Cryptographic password hashing (`scrypt`/`pbkdf2`) for tamper-proof credentials.
- **python-dotenv:** Environment variable isolation via `.env`.

### Database
- **MongoDB 8.x / 7.x:** Document-oriented NoSQL database.
- **PyMongo 4.x:** Official Python driver for MongoDB.
- **MongoDB Compass Compatibility:** Standard BSON/JSON structures and indexes for visual inspection.

---

## 5. System Features

### A. Customer Module
1. **Home Page (`/`)**:
   - Hero banner with call-to-action buttons (*Order Now*, *View Full Menu*).
   - Features grid (Lightning-Fast Delivery, Farm-Fresh Ingredients, Safe Payments).
   - Popular meals grid dynamically queried from MongoDB.
   - Special combo offer showcase.
2. **Menu Page (`/menu`)**:
   - Interactive category filter pills (*Breakfast*, *Main Dishes*, *Drinks*, *Desserts*).
   - Real-time search filter with instant UI updating.
   - Food availability switch (*In-Stock Only*).
   - Real-time stock status badge (*Available* vs *Sold Out*).
   - *Add to Cart* action with quantity persistence.
3. **Shopping Cart (`/cart`)**:
   - Detailed order table with item thumbnails and unit prices.
   - Increment/decrement quantity controls and item removal.
   - Real-time subtotal and estimated delivery fee calculation.
   - Stored in browser `localStorage` and synced with navbar badge.
4. **Checkout (`/checkout`)**:
   - Customer name and contact phone number.
   - Delivery address field (conditionally displayed for delivery orders).
   - Order type toggle: **Delivery** (UGX 3,000 fee) vs **Takeaway** (Free pickup).
   - Payment method toggle: **Cash on Delivery** vs **Pay at Restaurant**.
   - Live order summary.
   - Secure submission to `POST /api/orders` with immediate redirection to tracking.
5. **Live Order Tracking (`/tracking` and `/tracking/<order_number>`)**:
   - Search orders by order number (e.g. `SB-20261116-1001`) or customer phone number.
   - Visual 5-stage progress stepper:
     `Pending` &rarr; `Confirmed` &rarr; `Preparing` &rarr; `Ready` &rarr; `Completed` (or `Cancelled`).
   - Detailed itemized receipt with printable view.
   - Logged-in customer order history table.

### B. Administrator Module
1. **Admin Dashboard (`/admin/dashboard`)**:
   - Key Metric Cards: Total Orders, Completed Revenue (UGX), Registered Customers, Available Food Items.
   - Live Pipeline Counters: Pending, Confirmed, Preparing, Ready, Completed, Cancelled.
   - Recent Orders table with instant status update dropdown.
   - Sales by Category analytics computed via MongoDB Aggregation Pipelines.
2. **Menu Management (`/admin/menu`)**:
   - Complete CRUD operations: Add new dishes, edit pricing, update descriptions, and delete food items.
   - Inline Availability Switch: Toggle items between *In Stock* and *Sold Out* with instant MongoDB synchronization.
   - Real-time category and keyword search filter.
3. **Order Management (`/admin/orders`)**:
   - Filterable orders table by status tabs.
   - Quick-search by order number, customer name, or phone.
   - Inline status dropdown updates (`PUT /api/orders/<id>/status`).
   - Syncs payment status (marking an order `Completed` sets its payment to `Paid`).
   - Full order inspection modal.
4. **Customer Information (`/admin/customers`)**:
   - Aggregated customer list displaying full name, email, phone number, joined date, total orders placed, and lifetime spend in UGX.

---

## 6. MongoDB Database Design

Database Name: `smartbite_restaurant`

### Collections Schema

#### 1. `users`
Represents customer and administrator accounts.
```json
{
  "_id": ObjectId("..."),
  "full_name": "SmartBite Administrator",
  "email": "admin@smartbite.com",
  "phone": "+256 700 123 456",
  "password_hash": "scrypt:32768:8:1$...",
  "role": "admin",
  "created_at": ISODate("2026-11-16T19:31:00Z")
}
```
- **Indexes:**
  - `email` (Unique Index)
  - `role` (Ascending)

#### 2. `menu_items`
Stores the restaurant menu catalogue.
```json
{
  "_id": ObjectId("..."),
  "name": "Slow-Steamed Beef Luwombo",
  "description": "Uganda's royal masterpiece steamed tenderly inside banana leaves.",
  "category": "Main Dishes",
  "price": 22000,
  "image": "https://images.unsplash.com/...",
  "available": true,
  "created_at": ISODate("2026-11-16T19:31:00Z"),
  "updated_at": ISODate("2026-11-16T19:31:00Z")
}
```
- **Indexes:**
  - `category` (Ascending)
  - `available` (Ascending)
  - `name` (Ascending)

#### 3. `orders`
Stores customer orders with embedded item snapshots.
```json
{
  "_id": ObjectId("..."),
  "order_number": "SB-20261116-1001",
  "customer_id": ObjectId("..."),
  "customer_name": "John Baptist Mukasa",
  "customer_phone": "+256 772 987 654",
  "delivery_address": "Plot 14, Acacia Avenue, Kololo, Kampala",
  "order_type": "delivery",
  "items": [
    {
      "menu_item_id": "6739...",
      "name": "Royal Chicken Pilau",
      "price": 18000,
      "quantity": 2,
      "subtotal": 36000,
      "image": "https://..."
    }
  ],
  "subtotal": 36000.0,
  "delivery_fee": 3000.0,
  "total": 39000.0,
  "payment_method": "cash_on_delivery",
  "order_status": "Completed",
  "created_at": ISODate("2026-11-16T14:30:00Z"),
  "updated_at": ISODate("2026-11-16T15:15:00Z")
}
```
- **Indexes:**
  - `order_number` (Unique Index)
  - `order_status` (Ascending)
  - `customer_id` (Ascending)
  - `created_at` (Descending)

#### 4. `payments`
Tracks monetary transactions associated with orders.
```json
{
  "_id": ObjectId("..."),
  "order_id": ObjectId("..."),
  "order_number": "SB-20261116-1001",
  "amount": 39000.0,
  "payment_method": "cash_on_delivery",
  "payment_status": "Paid",
  "created_at": ISODate("2026-11-16T14:30:00Z")
}
```
- **Indexes:**
  - `order_id` (Ascending)
  - `payment_status` (Ascending)

#### 5. `categories`
Stores standardized menu categories.
```json
{
  "_id": ObjectId("..."),
  "name": "Main Dishes",
  "description": "Authentic, hearty Ugandan meals, traditional luwombos, and pilau."
}
```
- **Indexes:**
  - `name` (Unique Index)

---

## 7. Installation and Setup Instructions

### Prerequisites
- **Python 3.10+**
- **MongoDB Server** (Community or Enterprise, running on port 27017)
- **MongoDB Compass** (optional, recommended for visual database inspection)

### Step 1: Clone or Navigate to the Project
```bash
cd C:\Users\JUUKO\.gemini\antigravity\scratch\smartbite_restaurant
```

### Step 2: Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Ensure your `.env` contains:
```env
SECRET_KEY=smartbite_secret_key_academic_2026_nosql_project
MONGO_URI=mongodb://localhost:27017/
DB_NAME=smartbite_restaurant
PORT=5000
DEBUG=True
```

### Step 3: Install Required Dependencies
```bash
pip install -r requirements.txt
```
*(Dependencies: `Flask`, `pymongo`, `python-dotenv`, `Werkzeug`)*

### Step 4: Populate MongoDB with Sample Data
Run the seeding script to create collections, indexes, initial administrator, customer accounts, and 22 Ugandan dishes:
```bash
python seed.py
```
Expected output:
```text
[Seed] Initializing MongoDB database indexes...
[Database] All MongoDB indexes verified/created successfully.
[Seed] Categories seeded: 4
[Seed] Created user: admin@smartbite.com (admin)
[Seed] Created user: customer@smartbite.com (customer)
[Seed] Created user: sarah@gmail.com (customer)
[Seed] Menu items seeded: 22
[Seed] Seeded sample order: SB-20261116-1001
[Seed] Database seeding completed successfully!
```

### Step 5: Run the Flask Web Application
```bash
python app.py
```
The server will start at: **`http://localhost:5000`**

---

## 8. Default Login Credentials

### Administrator Account
- **URL:** `http://localhost:5000/login`
- **Email:** `admin@smartbite.com`
- **Password:** `Admin@123`
- **Role:** `admin` (Unlocks `/admin/dashboard`, `/admin/menu`, `/admin/orders`, `/admin/customers`)

### Demo Customer Account
- **URL:** `http://localhost:5000/login`
- **Email:** `customer@smartbite.com`
- **Password:** `Customer@123`
- **Role:** `customer`

*(Note: The login screen also features one-click "Demo Login" shortcut buttons for quick testing).*

---

## 9. Inspecting Records with MongoDB Compass

To visually inspect the data stored in MongoDB:
1. Open **MongoDB Compass**.
2. Connect to URI: `mongodb://localhost:27017`
3. Click on the database named **`smartbite_restaurant`**.
4. You will see five collections:
   - `menu_items`: Inspect dishes, edit prices, check `available` booleans.
   - `orders`: Review placed orders and embedded `items` document arrays.
   - `users`: View hashed passwords and roles.
   - `payments`: Review transactions and statuses.
   - `categories`: Inspect category descriptions.
5. In the **Indexes** tab of any collection, verify the custom indexes created by `init_indexes()`.

---

## 10. Running the Automated Test Suite

To verify all components (MongoDB connection, registration, login, server-side pricing, admin status update, menu CRUD, and aggregations):
```bash
python test_system.py
```
Expected output:
```text
Ran 9 tests in ~1.7s
OK
[PASS] Test 1: MongoDB connection verified.
[PASS] Test 2: Menu loaded from MongoDB (22 items found).
[PASS] Test 3: Customer registration saved in MongoDB & duplicates prevented.
[PASS] Test 4: Customer and Admin login verified.
[PASS] Test 5: Order placed & calculated server-side.
[PASS] Test 6: Admin order status & synced payment update verified.
[PASS] Test 7: Admin Menu CRUD operations verified.
[PASS] Test 8: Dashboard stats verified.
[PASS] Test 9: Customer aggregations verified.
```

---

## 11. REST API Reference

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/register` | Public | Register new customer account |
| `POST` | `/api/login` | Public | Authenticate user & start session |
| `POST` | `/api/logout` | Authenticated | Terminate session |
| `GET` | `/api/me` | Public | Get current logged-in user profile |
| `GET` | `/api/menu` | Public | List menu items (supports `?category=`, `?search=`, `?available=`) |
| `GET` | `/api/menu/<id>` | Public | Get specific dish details |
| `POST` | `/api/menu` | Admin | Create a new food item |
| `PUT` | `/api/menu/<id>` | Admin | Update food item or availability |
| `DELETE`| `/api/menu/<id>` | Admin | Delete food item from MongoDB |
| `GET` | `/api/categories` | Public | List all food categories |
| `POST` | `/api/orders` | Public / Customer | Place new order with server-calculated prices |
| `GET` | `/api/orders` | Customer / Admin | List orders (filtered by role) |
| `GET` | `/api/orders/<id_or_number>`| Customer / Admin | Get order details by ID or order number |
| `PUT` | `/api/orders/<id>/status` | Admin | Update status & synchronize payment |
| `GET` | `/api/admin/dashboard` | Admin | Get real-time dashboard analytics |
| `GET` | `/api/customers` | Admin | Get registered customers with spend aggregation |
| `GET` | `/api/health` | Public | System and MongoDB health check |

---

## 12. Security Architecture

1. **Password Hashing:** Passwords are never stored in plaintext; they are securely hashed using Werkzeug's `generate_password_hash` (`scrypt`/`pbkdf2`) before being stored in the `users` collection.
2. **Server-Side Price Validation:** Client-submitted prices and totals are completely ignored. The backend retrieves the authoritative price from MongoDB for each item, verifying availability before computing order totals.
3. **Role-Based Access Control:** Administrative API endpoints (`/api/admin/*`, `/api/menu` modifications, order status updates) are protected by the `@admin_required` decorator.
4. **Order Access Control:** Customers can only view their own orders; administrators can view all orders.
5. **NoSQL Injection Prevention:** All queries use PyMongo's typed BSON structures and ObjectId validation.

---

## 13. Academic Project Details

- **Institution / Course:** Academic NoSQL Database Project
- **Application Name:** SmartBite Restaurant System
- **Database Engine:** MongoDB NoSQL Database
- **Currency:** Ugandan Shillings (UGX)
