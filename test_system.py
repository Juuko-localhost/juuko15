import unittest
import json
from bson import ObjectId
from app import create_app
from database import get_db, check_connection

class SmartBiteSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()
        cls.db = get_db()

    def test_01_mongodb_connection(self):
        """1. Verify Flask connects successfully to MongoDB."""
        ok, msg = check_connection()
        self.assertTrue(ok, f"MongoDB connection failed: {msg}")
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["database_connected"])
        print("  [PASS] Test 1: MongoDB connection verified.")

    def test_02_menu_items_load_from_mongodb(self):
        """2. Verify menu items load directly from MongoDB."""
        response = self.client.get("/api/menu")
        self.assertEqual(response.status_code, 200)
        items = response.get_json()
        self.assertGreaterEqual(len(items), 20)
        print(f"  [PASS] Test 2: Menu loaded from MongoDB ({len(items)} items found).")

    def test_03_customer_registration(self):
        """3. Verify customer registration saves users in MongoDB."""
        test_email = "test_user_qa@smartbite.com"
        # Cleanup any existing test user
        self.db["users"].delete_one({"email": test_email})

        payload = {
            "full_name": "QA Test Customer",
            "email": test_email,
            "phone": "+256 701 999 888",
            "password": "Password@123"
        }
        response = self.client.post("/api/register", json=payload)
        self.assertEqual(response.status_code, 201)
        res_data = response.get_json()
        self.assertIn("user", res_data)
        self.assertEqual(res_data["user"]["email"], test_email)

        # Verify directly in MongoDB
        db_user = self.db["users"].find_one({"email": test_email})
        self.assertIsNotNone(db_user)
        self.assertEqual(db_user["full_name"], "QA Test Customer")
        self.assertEqual(db_user["role"], "customer")

        # Test duplicate prevention
        dup_res = self.client.post("/api/register", json=payload)
        self.assertEqual(dup_res.status_code, 409)
        print("  [PASS] Test 3: Customer registration saved in MongoDB & duplicates prevented.")

    def test_04_user_login(self):
        """4. Verify customer and admin login works."""
        # Test Customer login
        cust_payload = {"email": "customer@smartbite.com", "password": "Customer@123"}
        cust_res = self.client.post("/api/login", json=cust_payload)
        self.assertEqual(cust_res.status_code, 200)
        cust_data = cust_res.get_json()
        self.assertEqual(cust_data["user"]["role"], "customer")

        # Test Admin login
        admin_payload = {"email": "admin@smartbite.com", "password": "Admin@123"}
        admin_res = self.client.post("/api/login", json=admin_payload)
        self.assertEqual(admin_res.status_code, 200)
        admin_data = admin_res.get_json()
        self.assertEqual(admin_data["user"]["role"], "admin")
        print("  [PASS] Test 4: Customer and Admin login verified.")

    def test_05_place_order_server_side_calculation(self):
        """5. Verify customer can place orders with server-side price calculation."""
        # Find 2 real items in MongoDB
        item1 = self.db["menu_items"].find_one({"name": "Classic Ugandan Rolex"})
        item2 = self.db["menu_items"].find_one({"name": "Fresh Passion Fruit Juice (500ml)"})
        self.assertIsNotNone(item1)
        self.assertIsNotNone(item2)

        order_payload = {
            "customer_name": "Test Orderer",
            "customer_phone": "+256 700 999 000",
            "delivery_address": "Bukoto Street, Plot 5",
            "order_type": "delivery",
            "payment_method": "cash_on_delivery",
            "items": [
                {"id": str(item1["_id"]), "quantity": 2},
                {"id": str(item2["_id"]), "quantity": 1}
            ]
        }

        response = self.client.post("/api/orders", json=order_payload)
        self.assertEqual(response.status_code, 201)
        res_data = response.get_json()
        order = res_data["order"]

        # Expected totals: (Rolex price * 2) + (Juice price * 1) + 3000 delivery fee
        expected_subtotal = (item1["price"] * 2) + item2["price"]
        expected_total = expected_subtotal + 3000.0

        self.assertEqual(order["subtotal"], expected_subtotal)
        self.assertEqual(order["total"], expected_total)
        self.assertEqual(order["order_status"], "Pending")

        # Verify saved in MongoDB collection 'orders'
        db_order = self.db["orders"].find_one({"order_number": order["order_number"]})
        self.assertIsNotNone(db_order)

        # Verify corresponding payment record in MongoDB collection 'payments'
        db_payment = self.db["payments"].find_one({"order_id": db_order["_id"]})
        self.assertIsNotNone(db_payment)
        self.assertEqual(db_payment["amount"], expected_total)
        print(f"  [PASS] Test 5: Order placed & calculated server-side ({order['order_number']}).")
        return order["id"]

    def test_06_admin_order_status_update(self):
        """6. Verify admin can update order statuses in MongoDB."""
        # Log in as admin
        self.client.post("/api/login", json={"email": "admin@smartbite.com", "password": "Admin@123"})

        # Get an order
        order = self.db["orders"].find_one()
        self.assertIsNotNone(order)
        order_id = str(order["_id"])

        # Update to Preparing
        res = self.client.put(f"/api/orders/{order_id}/status", json={"status": "Preparing"})
        self.assertEqual(res.status_code, 200)

        # Verify in DB
        updated = self.db["orders"].find_one({"_id": ObjectId(order_id)})
        self.assertEqual(updated["order_status"], "Preparing")

        # Update to Completed and verify payment is marked Paid
        res2 = self.client.put(f"/api/orders/{order_id}/status", json={"status": "Completed"})
        self.assertEqual(res2.status_code, 200)

        payment = self.db["payments"].find_one({"order_id": ObjectId(order_id)})
        self.assertEqual(payment["payment_status"], "Paid")
        print("  [PASS] Test 6: Admin order status & synced payment update verified.")

    def test_07_admin_manage_menu_crud(self):
        """7. Verify administrator can Add, Update, and Delete food items."""
        # Log in as admin
        self.client.post("/api/login", json={"email": "admin@smartbite.com", "password": "Admin@123"})

        # CREATE
        new_dish = {
            "name": "Test Enva Nva Fish Roll",
            "category": "Main Dishes",
            "price": 14000,
            "description": "Crispy seasoned fish rolls with avocado salsa.",
            "image": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=700&q=80",
            "available": True
        }
        res_create = self.client.post("/api/menu", json=new_dish)
        self.assertEqual(res_create.status_code, 201)
        created_id = res_create.get_json()["item"]["id"]

        # READ
        res_read = self.client.get(f"/api/menu/{created_id}")
        self.assertEqual(res_read.status_code, 200)
        self.assertEqual(res_read.get_json()["name"], new_dish["name"])

        # UPDATE
        res_update = self.client.put(f"/api/menu/{created_id}", json={
            "price": 15500,
            "available": False
        })
        self.assertEqual(res_update.status_code, 200)
        db_item = self.db["menu_items"].find_one({"_id": ObjectId(created_id)})
        self.assertEqual(db_item["price"], 15500)
        self.assertFalse(db_item["available"])

        # DELETE
        res_delete = self.client.delete(f"/api/menu/{created_id}")
        self.assertEqual(res_delete.status_code, 200)
        deleted_item = self.db["menu_items"].find_one({"_id": ObjectId(created_id)})
        self.assertIsNone(deleted_item)
        print("  [PASS] Test 7: Admin Menu CRUD operations verified.")

    def test_08_admin_dashboard_metrics(self):
        """8. Verify admin dashboard statistics calculate from real MongoDB data."""
        self.client.post("/api/login", json={"email": "admin@smartbite.com", "password": "Admin@123"})
        response = self.client.get("/api/admin/dashboard")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()

        self.assertIn("total_orders", data)
        self.assertIn("total_revenue", data)
        self.assertIn("registered_customers", data)
        self.assertIn("available_food_items", data)
        self.assertIn("status_counts", data)
        self.assertGreater(data["total_orders"], 0)
        print(f"  [PASS] Test 8: Dashboard stats verified (Orders: {data['total_orders']}, Revenue: UGX {data['total_revenue']}).")

    def test_09_customer_aggregations(self):
        """9. Verify admin customers endpoint aggregates order counts and spend."""
        self.client.post("/api/login", json={"email": "admin@smartbite.com", "password": "Admin@123"})
        response = self.client.get("/api/customers")
        self.assertEqual(response.status_code, 200)
        customers = response.get_json()
        self.assertGreater(len(customers), 0)
        self.assertIn("total_orders", customers[0])
        self.assertIn("total_spent", customers[0])
        print(f"  [PASS] Test 9: Customer aggregations verified ({len(customers)} customers).")

    @classmethod
    def tearDownClass(cls):
        # Clean up test user
        cls.db["users"].delete_one({"email": "test_user_qa@smartbite.com"})

if __name__ == "__main__":
    print("==================================================")
    print("  RUNNING SMARTBITE RESTAURANT SYSTEM TEST SUITE  ")
    print("==================================================")
    unittest.main()
