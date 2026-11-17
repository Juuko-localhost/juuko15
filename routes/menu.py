from datetime import datetime, timezone
import re
from flask import Blueprint, request, jsonify
from bson import ObjectId
from database import menu_col, categories_col, serialize_doc, serialize_docs
from routes.auth import admin_required

menu_bp = Blueprint("menu", __name__)

@menu_bp.route("/api/categories", methods=["GET"])
def get_categories():
    categories = list(categories_col().find().sort("name", 1))
    return jsonify(serialize_docs(categories)), 200

@menu_bp.route("/api/categories", methods=["POST"])
@admin_required
def add_category():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    description = data.get("description", "").strip()

    if not name:
        return jsonify({"error": "Category name is required."}), 400

    if categories_col().find_one({"name": name}):
        return jsonify({"error": "Category already exists."}), 409

    cat_doc = {
        "name": name,
        "description": description
    }
    result = categories_col().insert_one(cat_doc)
    cat_doc["id"] = str(result.inserted_id)
    return jsonify({"message": "Category created.", "category": serialize_doc(cat_doc)}), 201

@menu_bp.route("/api/menu", methods=["GET"])
def get_menu():
    query = {}
    
    # Category filter
    category = request.args.get("category")
    if category and category.lower() != "all":
        query["category"] = category

    # Availability filter
    available = request.args.get("available")
    if available is not None:
        if available.lower() in ("true", "1"):
            query["available"] = True
        elif available.lower() in ("false", "0"):
            query["available"] = False

    # Search filter
    search = request.args.get("search", "").strip()
    if search:
        search_regex = re.compile(re.escape(search), re.IGNORECASE)
        query["$or"] = [
            {"name": {"$regex": search_regex}},
            {"description": {"$regex": search_regex}},
            {"category": {"$regex": search_regex}}
        ]

    items = list(menu_col().find(query).sort("name", 1))
    return jsonify(serialize_docs(items)), 200

@menu_bp.route("/api/menu/<id>", methods=["GET"])
def get_menu_item(id):
    try:
        item = menu_col().find_one({"_id": ObjectId(id)})
        if not item:
            return jsonify({"error": "Food item not found."}), 404
        return jsonify(serialize_doc(item)), 200
    except Exception:
        return jsonify({"error": "Invalid food item ID format."}), 400

@menu_bp.route("/api/menu", methods=["POST"])
@admin_required
def create_menu_item():
    data = request.get_json(silent=True) or {}
    
    name = data.get("name", "").strip()
    description = data.get("description", "").strip()
    category = data.get("category", "").strip()
    price = data.get("price")
    image = data.get("image", "").strip()
    available = bool(data.get("available", True))

    if not name:
        return jsonify({"error": "Food name is required."}), 400
    if not category:
        return jsonify({"error": "Food category is required."}), 400
    try:
        price = float(price)
        if price <= 0:
            return jsonify({"error": "Price must be greater than zero."}), 400
    except (TypeError, ValueError):
        return jsonify({"error": "Valid numeric price in UGX is required."}), 400

    # Default placeholder image if none provided
    if not image:
        image = "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=700&q=80"

    new_item = {
        "name": name,
        "description": description,
        "category": category,
        "price": price,
        "image": image,
        "available": available,
        "created_at": datetime.now(timezone.utc)
    }

    result = menu_col().insert_one(new_item)
    new_item["id"] = str(result.inserted_id)

    # Make sure category exists in categories collection
    categories_col().update_one(
        {"name": category},
        {"$setOnInsert": {"name": category, "description": f"{category} selections"}},
        upsert=True
    )

    return jsonify({
        "message": "Food item added successfully.",
        "item": serialize_doc(new_item)
    }), 201

@menu_bp.route("/api/menu/<id>", methods=["PUT"])
@admin_required
def update_menu_item(id):
    try:
        obj_id = ObjectId(id)
    except Exception:
        return jsonify({"error": "Invalid item ID."}), 400

    existing = menu_col().find_one({"_id": obj_id})
    if not existing:
        return jsonify({"error": "Food item not found."}), 404

    data = request.get_json(silent=True) or {}
    update_fields = {}

    if "name" in data:
        name = data["name"].strip()
        if not name:
            return jsonify({"error": "Name cannot be empty."}), 400
        update_fields["name"] = name

    if "description" in data:
        update_fields["description"] = data["description"].strip()

    if "category" in data:
        cat = data["category"].strip()
        if not cat:
            return jsonify({"error": "Category cannot be empty."}), 400
        update_fields["category"] = cat

    if "price" in data:
        try:
            price = float(data["price"])
            if price <= 0:
                return jsonify({"error": "Price must be greater than zero."}), 400
            update_fields["price"] = price
        except (TypeError, ValueError):
            return jsonify({"error": "Valid numeric price in UGX is required."}), 400

    if "image" in data:
        update_fields["image"] = data["image"].strip()

    if "available" in data:
        update_fields["available"] = bool(data["available"])

    update_fields["updated_at"] = datetime.now(timezone.utc)

    menu_col().update_one({"_id": obj_id}, {"$set": update_fields})
    updated = menu_col().find_one({"_id": obj_id})

    return jsonify({
        "message": "Food item updated successfully.",
        "item": serialize_doc(updated)
    }), 200

@menu_bp.route("/api/menu/<id>", methods=["DELETE"])
@admin_required
def delete_menu_item(id):
    try:
        obj_id = ObjectId(id)
    except Exception:
        return jsonify({"error": "Invalid item ID."}), 400

    result = menu_col().delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        return jsonify({"error": "Food item not found."}), 404

    return jsonify({"message": "Food item deleted successfully."}), 200
