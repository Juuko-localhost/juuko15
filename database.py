from datetime import datetime
from bson import ObjectId
from pymongo import MongoClient, ASCENDING, DESCENDING
from config import Config

_client = None
_db = None

def get_client():
    global _client
    if _client is None:
        _client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
    return _client

def get_db():
    global _db
    if _db is None:
        client = get_client()
        _db = client[Config.DB_NAME]
    return _db

def check_connection():
    """Verify that MongoDB is connected and accessible."""
    try:
        client = get_client()
        client.admin.command('ping')
        return True, "MongoDB connection established successfully."
    except Exception as e:
        return False, f"Failed to connect to MongoDB: {str(e)}"

# Collection shortcuts
def users_col():
    return get_db()["users"]

def menu_col():
    return get_db()["menu_items"]

def orders_col():
    return get_db()["orders"]

def payments_col():
    return get_db()["payments"]

def categories_col():
    return get_db()["categories"]

def init_indexes():
    """Create indexes for performance and data integrity."""
    db = get_db()
    
    # Users collection indexes
    db["users"].create_index([("email", ASCENDING)], unique=True)
    db["users"].create_index([("role", ASCENDING)])
    
    # Menu items indexes
    db["menu_items"].create_index([("category", ASCENDING)])
    db["menu_items"].create_index([("available", ASCENDING)])
    db["menu_items"].create_index([("name", ASCENDING)])
    
    # Orders collection indexes
    db["orders"].create_index([("order_number", ASCENDING)], unique=True)
    db["orders"].create_index([("order_status", ASCENDING)])
    db["orders"].create_index([("customer_id", ASCENDING)])
    db["orders"].create_index([("created_at", DESCENDING)])
    
    # Payments collection indexes
    db["payments"].create_index([("order_id", ASCENDING)])
    db["payments"].create_index([("payment_status", ASCENDING)])
    
    # Categories collection indexes
    db["categories"].create_index([("name", ASCENDING)], unique=True)
    
    print("[Database] All MongoDB indexes verified/created successfully.")

def serialize_doc(doc):
    """Convert MongoDB document to a JSON-serializable dictionary."""
    if not doc:
        return None
    
    result = {}
    for key, value in doc.items():
        if key == "_id":
            result["id"] = str(value)
        elif isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, datetime):
            result[key] = value.isoformat()
        elif isinstance(value, list):
            result[key] = [
                serialize_doc(item) if isinstance(item, dict)
                else str(item) if isinstance(item, ObjectId)
                else item.isoformat() if isinstance(item, datetime)
                else item
                for item in value
            ]
        elif isinstance(value, dict):
            result[key] = serialize_doc(value)
        else:
            result[key] = value
            
    return result

def serialize_docs(docs):
    """Serialize a list or cursor of MongoDB documents."""
    return [serialize_doc(doc) for doc in docs]
