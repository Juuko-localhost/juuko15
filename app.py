import os
from flask import Flask, render_template, session, redirect, url_for, jsonify, request
from werkzeug.exceptions import HTTPException
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from config import Config
from database import check_connection, init_indexes, menu_col, users_col
from seed import seed_database
from routes.auth import auth_bp
from routes.menu import menu_bp
from routes.orders import orders_bp
from routes.admin import admin_bp

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    # Initialize MongoDB Indexes
    try:
        ok, msg = check_connection()
        if ok:
            print(f"[SmartBite App] {msg}")
            init_indexes()
            if menu_col().count_documents({}) == 0 and users_col().count_documents({}) == 0:
                print("[SmartBite App] Empty database detected; running initial seed...")
                seed_database()
        else:
            print(f"[SmartBite App WARNING] {msg}")
    except Exception as e:
        print(f"[SmartBite App WARNING] Could not verify MongoDB on startup: {e}")

    # Register API Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(admin_bp)

    # Context processor for templates
    @app.context_processor
    def inject_user():
        return {
            "current_user": {
                "id": session.get("user_id"),
                "name": session.get("user_name"),
                "email": session.get("user_email"),
                "phone": session.get("user_phone"),
                "role": session.get("user_role")
            } if "user_id" in session else None,
            "restaurant_name": "SmartBite Restaurant",
            "currency": "UGX"
        }

    # --- Customer Page Routes ---
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/menu")
    def menu():
        return render_template("menu.html")

    @app.route("/cart")
    def cart():
        return render_template("cart.html")

    @app.route("/checkout")
    def checkout():
        return render_template("checkout.html")

    @app.route("/tracking")
    @app.route("/tracking/<order_number>")
    def tracking(order_number=None):
        return render_template("tracking.html", order_number=order_number)

    @app.route("/login")
    def login_page():
        if "user_id" in session:
            if session.get("user_role") == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("menu"))
        return render_template("login.html")

    @app.route("/register")
    def register_page():
        if "user_id" in session:
            return redirect(url_for("menu"))
        return render_template("register.html")

    # --- Admin Page Routes ---
    @app.route("/admin")
    @app.route("/admin/dashboard")
    def admin_dashboard():
        if "user_id" not in session or session.get("user_role") != "admin":
            return redirect(url_for("login_page", next="/admin/dashboard"))
        return render_template("admin_dashboard.html")

    @app.route("/admin/menu")
    def manage_menu():
        if "user_id" not in session or session.get("user_role") != "admin":
            return redirect(url_for("login_page", next="/admin/menu"))
        return render_template("manage_menu.html")

    @app.route("/admin/orders")
    def manage_orders():
        if "user_id" not in session or session.get("user_role") != "admin":
            return redirect(url_for("login_page", next="/admin/orders"))
        return render_template("manage_orders.html")

    @app.route("/admin/customers")
    def manage_customers():
        if "user_id" not in session or session.get("user_role") != "admin":
            return redirect(url_for("login_page", next="/admin/customers"))
        return render_template("customers.html")

    # System Health Route
    @app.route("/api/health")
    def health_check():
        db_ok, db_msg = check_connection()
        return jsonify({
            "status": "healthy" if db_ok else "database_error",
            "database_connected": db_ok,
            "database_message": db_msg,
            "restaurant": "SmartBite Restaurant"
        }), 200 if db_ok else 503

    # Error handling
    @app.errorhandler(ServerSelectionTimeoutError)
    @app.errorhandler(PyMongoError)
    def handle_database_error(e):
        app.logger.exception("MongoDB error: %s", e)
        if request.path.startswith("/api/"):
            return jsonify({
                "error": "Database connection error. Please ensure MongoDB is running and accessible."
            }), 503
        return render_template("index.html"), 503

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        if request.path.startswith("/api/"):
            return jsonify({"error": e.description or e.name}), e.code
        if e.code == 404:
            return render_template("index.html"), 404
        return render_template("index.html"), e.code or 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(e):
        app.logger.exception("Unhandled error: %s", e)
        if request.path.startswith("/api/"):
            message = f"Server error: {str(e)}" if app.debug else "Internal server error."
            return jsonify({"error": message}), 500
        if app.debug:
            raise e
        return render_template("index.html"), 500

    return app

app = create_app()

if __name__ == "__main__":
    port = Config.PORT
    debug = Config.DEBUG
    print(f"==================================================")
    print(f"  SmartBite Restaurant Server Starting on Port {port}")
    print(f"  MongoDB: {Config.MONGO_URI}")
    print(f"  Database: {Config.DB_NAME}")
    print(f"==================================================")
    app.run(host="0.0.0.0", port=port, debug=debug)
