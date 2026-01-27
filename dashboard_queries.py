from pymongo import MongoClient
from bson import SON

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["stationary_store"]

# -------------------------------
# Overview Page Functions
# -------------------------------

# 1️⃣ Count total orders
def count_total_orders():
    try:
        return db.orders.count_documents({})
    except Exception as e:
        print("Error counting orders:", e)
        return 0

# 2️⃣ Count total clients
def count_total_clients():
    try:
        return db.customers.count_documents({})
    except Exception as e:
        print("Error counting clients:", e)
        return 0

# 3️⃣ Count total stock (from products collection)
def count_total_stock():
    try:
        pipeline = [
            {"$group": {"_id": None, "total_stock": {"$sum": "$quantity"}}}
        ]
        result = list(db.products.aggregate(pipeline))
        return result[0]["total_stock"] if result else 0
    except Exception as e:
        print("Error counting stock:", e)
        return 0

# 4️⃣ Calculate total profit (sum of all orders)
def calculate_total_profit():
    try:
        pipeline = [
            {"$group": {"_id": None, "total_profit": {"$sum": "$total_price"}}}
        ]
        result = list(db.orders.aggregate(pipeline))
        return result[0]["total_profit"] if result else 0
    except Exception as e:
        print("Error calculating profit:", e)
        return 0

# 5️⃣ Top 5 products by sales
def top_5_products():
    try:
        pipeline = [
            {"$group": {"_id": "$product_id", "total_sold": {"$sum": "$quantity"}}},
            {"$sort": SON([("total_sold", -1)])},
            {"$limit": 5}
        ]
        return list(db.orders.aggregate(pipeline))
    except Exception as e:
        print("Error getting top products:", e)
        return []

# 6️⃣ Top 5 clients by spending
def top_5_clients():
    try:
        pipeline = [
            {"$group": {"_id": "$customer_id", "total_spent": {"$sum": "$total_price"}}},
            {"$sort": SON([("total_spent", -1)])},
            {"$limit": 5}
        ]
        return list(db.orders.aggregate(pipeline))
    except Exception as e:
        print("Error getting top clients:", e)
        return []

# 7️⃣ Sales over time (for chart)
def sales_over_time():
    try:
        pipeline = [
            {"$group": {"_id": "$order_date", "sales": {"$sum": "$total_price"}}},
            {"$sort": SON([("_id", 1)])}
        ]
        return list(db.orders.aggregate(pipeline))
    except Exception as e:
        print("Error getting sales over time:", e)
        return []

# 8️⃣ Stock by category (for chart)
def stock_by_category():
    try:
        pipeline = [
            {"$group": {"_id": "$category", "stock": {"$sum": "$quantity"}}},
            {"$sort": SON([("stock", -1)])}
        ]
        return list(db.products.aggregate(pipeline))
    except Exception as e:
        print("Error getting stock by category:", e)
        return []
