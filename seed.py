from datetime import datetime, timezone, timedelta
from werkzeug.security import generate_password_hash
from bson import ObjectId
from database import (
    get_db, init_indexes, check_connection,
    users_col, menu_col, orders_col, payments_col, categories_col
)

def seed_database():
    ok, msg = check_connection()
    if not ok:
        print(f"[Error] {msg}")
        return

    print("[Seed] Initializing MongoDB database indexes...")
    init_indexes()

    # 1. Seed Categories
    categories = [
        {"name": "Breakfast", "description": "Fresh and energizing Ugandan breakfast dishes, morning tea and pastries."},
        {"name": "Main Dishes", "description": "Authentic, hearty Ugandan meals, traditional luwombos, steaks, stews and pilau."},
        {"name": "Drinks", "description": "Fresh tropical juices, iced teas, organic Ugandan coffee and sodas."},
        {"name": "Desserts", "description": "Sweet African pastries, honey-glazed treats and tropical fruit platters."}
    ]

    for cat in categories:
        categories_col().update_one(
            {"name": cat["name"]},
            {"$set": cat},
            upsert=True
        )
    print(f"[Seed] Categories seeded: {len(categories)}")

    # 2. Seed Users (Admin & Demo Customer)
    users = [
        {
            "full_name": "SmartBite Administrator",
            "email": "admin@smartbite.com",
            "phone": "+256 700 123 456",
            "password_hash": generate_password_hash("Admin@123"),
            "role": "admin",
            "created_at": datetime.now(timezone.utc)
        },
        {
            "full_name": "John Baptist Mukasa",
            "email": "customer@smartbite.com",
            "phone": "+256 772 987 654",
            "password_hash": generate_password_hash("Customer@123"),
            "role": "customer",
            "created_at": datetime.now(timezone.utc)
        },
        {
            "full_name": "Sarah Namutebi",
            "email": "sarah@gmail.com",
            "phone": "+256 788 112 233",
            "password_hash": generate_password_hash("Sarah@123"),
            "role": "customer",
            "created_at": datetime.now(timezone.utc)
        }
    ]

    for user in users:
        # Check if user exists by email
        existing = users_col().find_one({"email": user["email"]})
        if not existing:
            users_col().insert_one(user)
            print(f"[Seed] Created user: {user['email']} ({user['role']})")
        else:
            # Update role and details, keeping existing user
            users_col().update_one(
                {"email": user["email"]},
                {"$set": {
                    "full_name": user["full_name"],
                    "phone": user["phone"],
                    "role": user["role"]
                }}
            )

    # 3. Seed Menu Items (UGX Prices)
    menu_items = [
        # --- BREAKFAST (5 items) ---
        {
            "name": "Classic Ugandan Rolex",
            "description": "Warm fresh rolled chapati with a fluffy 3-egg omelette, diced tomatoes, sweet red onions and shredded cabbage.",
            "category": "Breakfast",
            "price": 5000,
            "image": "https://images.unsplash.com/photo-1626777552726-4a6b54c97e46?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Katogo with Offal & Matooke",
            "description": "Traditional Ugandan breakfast delicacy of steamed green bananas stewed tenderly with savory spiced offal and fresh herbs.",
            "category": "Breakfast",
            "price": 8500,
            "image": "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Golden Beef Samosas (Trio)",
            "description": "Crispy golden triangular pastry pockets stuffed with seasoned minced beef, garlic, scallions and aromatic spices with chili dip.",
            "category": "Breakfast",
            "price": 6000,
            "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Spiced African Milk Tea & Mandazi",
            "description": "Rich whole milk steeped with fresh ginger, cinnamon and cardamom pods, served alongside two soft golden fluffy mandazis.",
            "category": "Breakfast",
            "price": 6000,
            "image": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Fresh Boiled Cassava with G-Nut Stew",
            "description": "Soft tender boiled butter cassava served with rich, creamy Ugandan groundnut (peanut) dipping sauce.",
            "category": "Breakfast",
            "price": 7000,
            "image": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },

        # --- MAIN DISHES (8 items) ---
        {
            "name": "Matooke with Rich Groundnut Sauce",
            "description": "Finely mashed steamed green bananas enveloped in thick, silky groundnut sauce flavored with mushrooms and smoked fish essence.",
            "category": "Main Dishes",
            "price": 13000,
            "image": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Royal Chicken Pilau",
            "description": "Long-grain fragrant basmati rice cooked in chicken broth, infused with toasted cumin, cloves and garlic, served with spiced roast chicken and kachumbari.",
            "category": "Main Dishes",
            "price": 18000,
            "image": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Slow-Steamed Beef Luwombo",
            "description": "Uganda's royal masterpiece: tender prime beef chunks gently steamed inside smoked banana leaves with tomatoes, coriander and rich natural gravy.",
            "category": "Main Dishes",
            "price": 22000,
            "image": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Kampala Chips & Crispy Chicken",
            "description": "Deep-fried golden potato chips accompanied by two pieces of crunchy seasoned fried chicken, garlic sauce and fresh coleslaw.",
            "category": "Main Dishes",
            "price": 16000,
            "image": "https://images.unsplash.com/photo-1562967914-608f82629710?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Homestyle Beef Stew with Matooke & Rice",
            "description": "Hearty beef stew simmered with carrots, sweet bell peppers and rosemary, accompanied by steamed matooke and fragrant white rice.",
            "category": "Main Dishes",
            "price": 15000,
            "image": "https://images.unsplash.com/photo-1534939561126-855b8675edd7?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Whole Grilled Tilapia with Kachumbari & Fries",
            "description": "Fresh Lake Victoria tilapia charcoal-grilled to perfection with lemon herb butter, accompanied by zesty tomato onion salsa and chips.",
            "category": "Main Dishes",
            "price": 28000,
            "image": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Yellow Rice & Savory Beans Stew",
            "description": "A nutritious wholesome comfort plate of turmeric rice paired with slow-cooked red beans in coconut cream and steamed dodo greens.",
            "category": "Main Dishes",
            "price": 9500,
            "image": "https://images.unsplash.com/photo-1543339308-43e59d6b73a6?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Crispy Nile Perch Fillet with Tartar Dip",
            "description": "Fresh Lake Victoria Nile Perch fillet crusted with seasoned breadcrumbs, fried golden and served with hand-cut fries and lemon wedges.",
            "category": "Main Dishes",
            "price": 24000,
            "image": "https://images.unsplash.com/photo-1535400255456-984241443b29?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },

        # --- DRINKS (5 items) ---
        {
            "name": "Fresh Passion Fruit Juice (500ml)",
            "description": "Naturally extracted sweet and tangy Masaka passion fruit juice served chilled with ice.",
            "category": "Drinks",
            "price": 5000,
            "image": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Fresh Sugarcane & Ginger Cooler",
            "description": "Freshly crushed sugarcane juice infused with crushed root ginger, fresh lime and mint leaves.",
            "category": "Drinks",
            "price": 5500,
            "image": "https://images.unsplash.com/photo-1556881286-fc6915169721?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Hibiscus Spiced Herbal Drink (Zobo)",
            "description": "Ruby-red chilled infusion of organic roselle hibiscus petals, cloves, sweet pineapple extract and ginger.",
            "category": "Drinks",
            "price": 4500,
            "image": "https://images.unsplash.com/photo-1544787219-7f47ccb76574?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Mount Elgon Arabica French Press",
            "description": "Single-origin high-altitude specialty Ugandan Arabica coffee freshly ground and brewed in a French press.",
            "category": "Drinks",
            "price": 7000,
            "image": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Natural Mineral Water (1 Litre)",
            "description": "Pure bottled Ugandan spring mineral water, served chilled or at room temperature.",
            "category": "Drinks",
            "price": 3000,
            "image": "https://images.unsplash.com/photo-1548839140-29a749e1bc4e?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },

        # --- DESSERTS (4 items) ---
        {
            "name": "Warm Honey-Drizzled Mandazi",
            "description": "Three freshly fried fluffy cardamon mandazis drizzled with organic forest honey and dusted with cinnamon sugar.",
            "category": "Desserts",
            "price": 4500,
            "image": "https://images.unsplash.com/photo-1551024709-8f23befc6f87?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Tropical Sunshine Fruit Platter",
            "description": "Vibrant selection of ripe honey sweet pineapple, papaya (pawpaw), watermelon chunks and sweet yellow bananas.",
            "category": "Desserts",
            "price": 8000,
            "image": "https://images.unsplash.com/photo-1546793665-c74683f339c1?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Artisanal Mango Passion Sorbet",
            "description": "Handcrafted dairy-free frozen sorbet crafted with pure ripe mangoes and zesty passion fruit coulis.",
            "category": "Desserts",
            "price": 7500,
            "image": "https://images.unsplash.com/photo-1505394033641-40c6ad1178d7?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "name": "Crispy Banana Fritters with Cream",
            "description": "Sweet localized Ndizi ripe bananas battered and fried crisp, served with warm vanilla sweet cream.",
            "category": "Desserts",
            "price": 6500,
            "image": "https://images.unsplash.com/photo-1587314168485-3236d6710814?auto=format&fit=crop&w=700&q=80",
            "available": True,
            "created_at": datetime.now(timezone.utc)
        }
    ]

    for item in menu_items:
        menu_col().update_one(
            {"name": item["name"]},
            {"$set": item},
            upsert=True
        )
    print(f"[Seed] Menu items seeded: {len(menu_items)}")

    # 4. Seed Initial Orders to demonstrate Order Management and Dashboard Analytics
    customer = users_col().find_one({"email": "customer@smartbite.com"})
    cust_id = customer["_id"] if customer else None

    # Retrieve menu item IDs for seeding realistic orders
    pilau = menu_col().find_one({"name": "Royal Chicken Pilau"})
    rolex = menu_col().find_one({"name": "Classic Ugandan Rolex"})
    juice = menu_col().find_one({"name": "Fresh Passion Fruit Juice (500ml)"})
    luwombo = menu_col().find_one({"name": "Slow-Steamed Beef Luwombo"})
    chips_chicken = menu_col().find_one({"name": "Kampala Chips & Crispy Chicken"})

    sample_orders = [
        {
            "order_number": "SB-20261116-1001",
            "customer_id": cust_id,
            "customer_name": "John Baptist Mukasa",
            "customer_phone": "+256 772 987 654",
            "delivery_address": "Plot 14, Acacia Avenue, Kololo, Kampala",
            "order_type": "delivery",
            "items": [
                {
                    "menu_item_id": str(pilau["_id"]),
                    "name": pilau["name"],
                    "price": pilau["price"],
                    "quantity": 2,
                    "subtotal": pilau["price"] * 2
                },
                {
                    "menu_item_id": str(juice["_id"]),
                    "name": juice["name"],
                    "price": juice["price"],
                    "quantity": 2,
                    "subtotal": juice["price"] * 2
                }
            ],
            "subtotal": (pilau["price"] * 2) + (juice["price"] * 2),
            "delivery_fee": 3000,
            "total": (pilau["price"] * 2) + (juice["price"] * 2) + 3000,
            "payment_method": "cash_on_delivery",
            "order_status": "Completed",
            "created_at": datetime.now(timezone.utc) - timedelta(hours=5),
            "updated_at": datetime.now(timezone.utc) - timedelta(hours=4)
        },
        {
            "order_number": "SB-20261116-1002",
            "customer_id": cust_id,
            "customer_name": "John Baptist Mukasa",
            "customer_phone": "+256 772 987 654",
            "delivery_address": "Plot 14, Acacia Avenue, Kololo, Kampala",
            "order_type": "takeaway",
            "items": [
                {
                    "menu_item_id": str(luwombo["_id"]),
                    "name": luwombo["name"],
                    "price": luwombo["price"],
                    "quantity": 1,
                    "subtotal": luwombo["price"]
                },
                {
                    "menu_item_id": str(rolex["_id"]),
                    "name": rolex["name"],
                    "price": rolex["price"],
                    "quantity": 2,
                    "subtotal": rolex["price"] * 2
                }
            ],
            "subtotal": luwombo["price"] + (rolex["price"] * 2),
            "delivery_fee": 0,
            "total": luwombo["price"] + (rolex["price"] * 2),
            "payment_method": "pay_at_restaurant",
            "order_status": "Preparing",
            "created_at": datetime.now(timezone.utc) - timedelta(minutes=45),
            "updated_at": datetime.now(timezone.utc) - timedelta(minutes=30)
        },
        {
            "order_number": "SB-20261116-1003",
            "customer_id": None,
            "customer_name": "David Ochieng",
            "customer_phone": "+256 752 443 322",
            "delivery_address": "Bukoto Street, Ntinda Complex, Kampala",
            "order_type": "delivery",
            "items": [
                {
                    "menu_item_id": str(chips_chicken["_id"]),
                    "name": chips_chicken["name"],
                    "price": chips_chicken["price"],
                    "quantity": 2,
                    "subtotal": chips_chicken["price"] * 2
                }
            ],
            "subtotal": chips_chicken["price"] * 2,
            "delivery_fee": 3000,
            "total": (chips_chicken["price"] * 2) + 3000,
            "payment_method": "cash_on_delivery",
            "order_status": "Pending",
            "created_at": datetime.now(timezone.utc) - timedelta(minutes=15),
            "updated_at": datetime.now(timezone.utc) - timedelta(minutes=15)
        }
    ]

    for order_data in sample_orders:
        order_num = order_data["order_number"]
        existing = orders_col().find_one({"order_number": order_num})
        if not existing:
            res = orders_col().insert_one(order_data)
            # Create corresponding payment document
            payment_status = "Paid" if order_data["order_status"] == "Completed" else "Pending"
            payments_col().insert_one({
                "order_id": res.inserted_id,
                "amount": order_data["total"],
                "payment_method": order_data["payment_method"],
                "payment_status": payment_status,
                "created_at": order_data["created_at"]
            })
            print(f"[Seed] Seeded sample order: {order_num}")

    print("[Seed] Database seeding completed successfully!")

if __name__ == "__main__":
    seed_database()
