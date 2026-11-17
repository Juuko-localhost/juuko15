from functools import wraps
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from bson import ObjectId
from database import users_col, serialize_doc

auth_bp = Blueprint("auth", __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Authentication required. Please log in."}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Authentication required. Please log in."}), 401
        if session.get("user_role") != "admin":
            return jsonify({"error": "Access denied. Administrator privileges required."}), 403
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    
    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip().lower()
    phone = data.get("phone", "").strip()
    password = data.get("password", "")

    # Input validation
    if not full_name:
        return jsonify({"error": "Full name is required."}), 400
    if not email or "@" not in email:
        return jsonify({"error": "A valid email address is required."}), 400
    if not phone:
        return jsonify({"error": "Phone number is required."}), 400
    if not password or len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    # Check for duplicate user
    if users_col().find_one({"email": email}):
        return jsonify({"error": "An account with this email address already exists."}), 409

    # Create new customer user
    new_user = {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "password_hash": generate_password_hash(password),
        "role": "customer",
        "created_at": datetime.now(timezone.utc)
    }

    result = users_col().insert_one(new_user)
    user_id = str(result.inserted_id)

    # Establish session
    session["user_id"] = user_id
    session["user_name"] = full_name
    session["user_email"] = email
    session["user_phone"] = phone
    session["user_role"] = "customer"

    return jsonify({
        "message": "Registration successful.",
        "user": {
            "id": user_id,
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "role": "customer"
        }
    }), 201

@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = users_col().find_one({"email": email})
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    user_id = str(user["_id"])
    role = user.get("role", "customer")

    session["user_id"] = user_id
    session["user_name"] = user.get("full_name", "")
    session["user_email"] = user.get("email", "")
    session["user_phone"] = user.get("phone", "")
    session["user_role"] = role

    return jsonify({
        "message": "Login successful.",
        "user": {
            "id": user_id,
            "full_name": user.get("full_name", ""),
            "email": user.get("email", ""),
            "phone": user.get("phone", ""),
            "role": role
        }
    }), 200

@auth_bp.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Successfully logged out."}), 200

@auth_bp.route("/api/me", methods=["GET"])
def get_current_user():
    if "user_id" not in session:
        return jsonify({"authenticated": False}), 200

    try:
        user = users_col().find_one({"_id": ObjectId(session["user_id"])})
        if not user:
            session.clear()
            return jsonify({"authenticated": False}), 200

        user_data = serialize_doc(user)
        user_data.pop("password_hash", None)
        return jsonify({
            "authenticated": True,
            "user": user_data
        }), 200
    except Exception:
        session.clear()
        return jsonify({"authenticated": False}), 200
