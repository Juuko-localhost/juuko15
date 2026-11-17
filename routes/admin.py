from datetime import datetime, timezone
from flask import Blueprint, jsonify
from database import orders_col, users_col, menu_col, payments_col, serialize_docs
from routes.auth import admin_required

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/api/admin/dashboard", methods=["GET"])
@admin_required
def get_dashboard_stats():
    # 1. Total Orders count
    total_orders = orders_col().count_documents({})

    # 2. Total Revenue: sum of `total` for Completed orders
    rev_pipeline = [
        {"$match": {"order_status": "Completed"}},
        {"$group": {"_id": None, "total_revenue": {"$sum": "$total"}}}
    ]
    rev_result = list(orders_col().aggregate(rev_pipeline))
    total_revenue = rev_result[0]["total_revenue"] if rev_result else 0.0

    # 3. Customer count (registered users with role == 'customer')
    registered_customers = users_col().count_documents({"role": "customer"})

    # 4. Food items count and available food items count
    total_food_items = menu_col().count_documents({})
    available_food_items = menu_col().count_documents({"available": True})

    # 5. Status counts
    status_counts = {
        "Pending": orders_col().count_documents({"order_status": "Pending"}),
        "Confirmed": orders_col().count_documents({"order_status": "Confirmed"}),
        "Preparing": orders_col().count_documents({"order_status": "Preparing"}),
        "Ready": orders_col().count_documents({"order_status": "Ready"}),
        "Completed": orders_col().count_documents({"order_status": "Completed"}),
        "Cancelled": orders_col().count_documents({"order_status": "Cancelled"})
    }

    # 6. Recent Orders (latest 6)
    recent_orders = list(orders_col().find().sort("created_at", -1).limit(6))

    # 7. Category Popularity / Sales Breakdown
    category_pipeline = [
        {"$unwind": "$items"},
        {"$lookup": {
            "from": "menu_items",
            "let": {"item_name": "$items.name"},
            "pipeline": [
                {"$match": {"$expr": {"$eq": ["$name", "$$item_name"]}}},
                {"$project": {"category": 1}}
            ],
            "as": "menu_info"
        }},
        {"$unwind": {"path": "$menu_info", "preserveNullAndEmptyArrays": True}},
        {"$group": {
            "_id": {"$ifNull": ["$menu_info.category", "Other"]},
            "count": {"$sum": "$items.quantity"},
            "revenue": {"$sum": "$items.subtotal"}
        }},
        {"$sort": {"revenue": -1}}
    ]
    category_sales = list(orders_col().aggregate(category_pipeline))
    formatted_sales = [{"category": row["_id"], "items_sold": row["count"], "revenue": row["revenue"]} for row in category_sales]

    return jsonify({
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "registered_customers": registered_customers,
        "available_food_items": available_food_items,
        "total_food_items": total_food_items,
        "pending_orders": status_counts["Pending"],
        "status_counts": status_counts,
        "recent_orders": serialize_docs(recent_orders),
        "sales_by_category": formatted_sales
    }), 200

@admin_bp.route("/api/customers", methods=["GET"])
@admin_required
def get_customers():
    # Retrieve registered customers with their order aggregates
    pipeline = [
        {"$match": {"role": "customer"}},
        {"$lookup": {
            "from": "orders",
            "localField": "_id",
            "foreignField": "customer_id",
            "as": "customer_orders"
        }},
        {"$project": {
            "id": {"$toString": "$_id"},
            "full_name": 1,
            "email": 1,
            "phone": 1,
            "created_at": 1,
            "total_orders": {"$size": "$customer_orders"},
            "total_spent": {
                "$sum": {
                    "$map": {
                        "input": {
                            "$filter": {
                                "input": "$customer_orders",
                                "as": "ord",
                                "cond": {"$ne": ["$$ord.order_status", "Cancelled"]}
                            }
                        },
                        "as": "active_ord",
                        "in": "$$active_ord.total"
                    }
                }
            }
        }},
        {"$sort": {"created_at": -1}}
    ]

    customers = list(users_col().aggregate(pipeline))
    for c in customers:
        if "_id" in c:
            del c["_id"]
        if "created_at" in c and isinstance(c["created_at"], datetime):
            c["created_at"] = c["created_at"].isoformat()

    return jsonify(customers), 200
