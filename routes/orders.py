import random
from datetime import datetime, timezone
import re
from flask import Blueprint, request, jsonify, session
from bson import ObjectId
from database import orders_col, menu_col, payments_col, serialize_doc, serialize_docs
from routes.auth import admin_required

orders_bp = Blueprint("orders", __name__)

VALID_STATUSES = ["Pending", "Confirmed", "Preparing", "Ready", "Completed", "Cancelled"]

def generate_order_number():
    """Generate a unique human-friendly order identifier: e.g. SB-20261116-4821"""
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    while True:
        rand_suffix = f"{random.randint(1000, 9999)}"
        order_num = f"SB-{date_str}-{rand_suffix}"
        if not orders_col().find_one({"order_number": order_num}):
            return order_num

@orders_bp.route("/api/orders", methods=["POST"])
def place_order():
    data = request.get_json(silent=True) or {}
    
    customer_name = data.get("customer_name", "").strip()
    customer_phone = data.get("customer_phone", "").strip()
    delivery_address = data.get("delivery_address", "").strip()
    order_type = data.get("order_type", "delivery").strip().lower()
    payment_method = data.get("payment_method", "cash_on_delivery").strip().lower()
    items_input = data.get("items", [])

    # Validation
    if not customer_name:
        return jsonify({"error": "Customer name is required."}), 400
    if not customer_phone:
        return jsonify({"error": "Phone number is required."}), 400
    if order_type not in ["delivery", "takeaway"]:
        return jsonify({"error": "Order type must be either 'delivery' or 'takeaway'."}), 400
    if order_type == "delivery" and not delivery_address:
        return jsonify({"error": "Delivery address is required for delivery orders."}), 400
    if payment_method not in ["cash_on_delivery", "pay_at_restaurant"]:
        return jsonify({"error": "Valid payment method is required."}), 400
    if not items_input or not isinstance(items_input, list):
        return jsonify({"error": "At least one food item must be in the order."}), 400

    # SERVER-SIDE PRICE CALCULATION AND AVAILABILITY CHECK
    # Never trust prices or totals submitted by the frontend!
    validated_items = []
    subtotal = 0.0

    for it in items_input:
        item_id = it.get("id") or it.get("menu_item_id")
        try:
            qty = int(it.get("quantity", 1))
            if qty <= 0:
                return jsonify({"error": "Item quantity must be at least 1."}), 400
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid item quantity."}), 400

        try:
            db_item = menu_col().find_one({"_id": ObjectId(item_id)})
        except Exception:
            return jsonify({"error": f"Invalid food item ID: {item_id}"}), 400

        if not db_item:
            return jsonify({"error": f"Food item not found for ID: {item_id}"}), 404

        if not db_item.get("available", True):
            return jsonify({"error": f"'{db_item['name']}' is currently out of stock or unavailable."}), 400

        item_price = float(db_item["price"])
        item_subtotal = item_price * qty
        subtotal += item_subtotal

        validated_items.append({
            "menu_item_id": str(db_item["_id"]),
            "name": db_item["name"],
            "price": item_price,
            "quantity": qty,
            "subtotal": item_subtotal,
            "image": db_item.get("image", "")
        })

    # Calculate delivery fee and total
    delivery_fee = 3000.0 if order_type == "delivery" else 0.0
    total = subtotal + delivery_fee

    # Customer ID if user is logged in
    customer_id = None
    if "user_id" in session:
        try:
            customer_id = ObjectId(session["user_id"])
        except Exception:
            customer_id = None

    order_number = generate_order_number()
    now = datetime.now(timezone.utc)

    order_doc = {
        "order_number": order_number,
        "customer_id": customer_id,
        "customer_name": customer_name,
        "customer_phone": customer_phone,
        "delivery_address": delivery_address if order_type == "delivery" else "Pickup at SmartBite Restaurant",
        "order_type": order_type,
        "items": validated_items,
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "total": total,
        "payment_method": payment_method,
        "order_status": "Pending",
        "created_at": now,
        "updated_at": now
    }

    order_result = orders_col().insert_one(order_doc)
    order_id = order_result.inserted_id

    # Create matching payment record in payments collection
    payment_doc = {
        "order_id": order_id,
        "order_number": order_number,
        "amount": total,
        "payment_method": payment_method,
        "payment_status": "Pending",
        "created_at": now
    }
    payments_col().insert_one(payment_doc)

    order_doc["id"] = str(order_id)
    return jsonify({
        "message": "Order placed successfully!",
        "order": serialize_doc(order_doc)
    }), 201

@orders_bp.route("/api/orders", methods=["GET"])
def get_orders():
    user_role = session.get("user_role")
    user_id = session.get("user_id")
    user_phone = session.get("user_phone")

    query = {}
    
    # Check if request has specific search or status query
    status_filter = request.args.get("status")
    search = request.args.get("search", "").strip()
    phone_filter = request.args.get("phone", "").strip()
    order_number_filter = request.args.get("order_number", "").strip()

    if user_role == "admin":
        # Admin can view all orders with optional filters
        if status_filter and status_filter.lower() != "all":
            query["order_status"] = status_filter
        if search:
            search_regex = re.compile(re.escape(search), re.IGNORECASE)
            query["$or"] = [
                {"order_number": {"$regex": search_regex}},
                {"customer_name": {"$regex": search_regex}},
                {"customer_phone": {"$regex": search_regex}},
                {"delivery_address": {"$regex": search_regex}}
            ]
        if phone_filter:
            query["customer_phone"] = phone_filter
        if order_number_filter:
            query["order_number"] = order_number_filter
    else:
        # Customer or guest
        if user_id:
            # Logged in customer: show their orders
            try:
                cust_obj_id = ObjectId(user_id)
                query["$or"] = [
                    {"customer_id": cust_obj_id},
                    {"customer_phone": user_phone}
                ]
            except Exception:
                query["customer_phone"] = user_phone
        else:
            # Guest must provide phone or order_number to see orders
            if not order_number_filter and not phone_filter:
                return jsonify({"error": "Order number or phone number required to track orders."}), 400
            if order_number_filter:
                query["order_number"] = order_number_filter
            if phone_filter:
                query["customer_phone"] = phone_filter

    orders = list(orders_col().find(query).sort("created_at", -1))
    return jsonify(serialize_docs(orders)), 200

@orders_bp.route("/api/orders/<id_or_number>", methods=["GET"])
def get_order_by_id_or_number(id_or_number):
    query = {}
    if id_or_number.startswith("SB-"):
        query = {"order_number": id_or_number}
    else:
        try:
            query = {"_id": ObjectId(id_or_number)}
        except Exception:
            query = {"order_number": id_or_number}

    order = orders_col().find_one(query)
    if not order:
        return jsonify({"error": "Order not found."}), 404

    # Security: check authorization
    user_role = session.get("user_role")
    user_id = session.get("user_id")
    user_phone = session.get("user_phone")

    if user_role != "admin":
        # Check if caller owns this order
        cust_id = str(order.get("customer_id")) if order.get("customer_id") else None
        cust_phone = order.get("customer_phone")
        
        # If user is logged in and matches, or if query is by direct order_number (tracking)
        if user_id:
            if cust_id != user_id and cust_phone != user_phone:
                return jsonify({"error": "Unauthorized to view this order."}), 403

    # Include payment info
    payment = payments_col().find_one({"order_id": order["_id"]})
    order_data = serialize_doc(order)
    order_data["payment"] = serialize_doc(payment)

    return jsonify(order_data), 200

@orders_bp.route("/api/orders/<id>/status", methods=["PUT"])
@admin_required
def update_order_status(id):
    try:
        obj_id = ObjectId(id)
    except Exception:
        return jsonify({"error": "Invalid order ID."}), 400

    order = orders_col().find_one({"_id": obj_id})
    if not order:
        return jsonify({"error": "Order not found."}), 404

    data = request.get_json(silent=True) or {}
    new_status = data.get("status", "").strip()

    if new_status not in VALID_STATUSES:
        return jsonify({
            "error": f"Invalid order status. Must be one of: {', '.join(VALID_STATUSES)}"
        }), 400

    now = datetime.now(timezone.utc)
    orders_col().update_one(
        {"_id": obj_id},
        {"$set": {
            "order_status": new_status,
            "updated_at": now
        }}
    )

    # Sync payment status
    if new_status == "Completed":
        payments_col().update_one(
            {"order_id": obj_id},
            {"$set": {"payment_status": "Paid", "updated_at": now}}
        )
    elif new_status == "Cancelled":
        payments_col().update_one(
            {"order_id": obj_id},
            {"$set": {"payment_status": "Cancelled", "updated_at": now}}
        )

    updated = orders_col().find_one({"_id": obj_id})
    payment = payments_col().find_one({"order_id": obj_id})

    res_data = serialize_doc(updated)
    res_data["payment"] = serialize_doc(payment)

    return jsonify({
        "message": f"Order status updated to {new_status}.",
        "order": res_data
    }), 200
