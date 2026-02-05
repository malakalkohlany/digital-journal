# ================= dashboard_queries.py =================
from pymongo import MongoClient
from datetime import datetime, timedelta

# ---------------- DATABASE CONNECTION ----------------
client = MongoClient("mongodb://localhost:27017/")
journal_user_db = client["journal_user_db"]
admin_analytics_db = client["admin_analytics_db"]

# ---------------- COLLECTIONS ----------------
journal_entries = journal_user_db["journal_entries"]
mood_logs = journal_user_db["mood_logs"]
app_users = admin_analytics_db["app_users"]

# ---------------- USER QUERIES ----------------
def get_total_entries(user_id):
    return journal_entries.count_documents({"user_id": user_id})

def get_average_mood(user_id):
    pipeline = [
        {"$match": {"user_id": user_id}},
        {"$group": {"_id": None, "avg_mood": {"$avg": "$mood_score"}}},
    ]
    result = list(journal_entries.aggregate(pipeline))
    return result[0].get("avg_mood", 0) if result else 0

def get_weekly_entries(user_id):
    start_of_week = datetime.now() - timedelta(days=7)
    return journal_entries.count_documents({
        "user_id": user_id,
        "created_at": {"$gte": start_of_week},
    })

# ---------------- ADMIN QUERIES ----------------
def get_total_users():
    return app_users.count_documents({})

def get_active_users():
    return app_users.count_documents({"status": "active"})

def get_entries_per_user():
    pipeline = [{"$group": {"_id": "$user_id", "entries_count": {"$sum": 1}}}]
    return list(journal_entries.aggregate(pipeline))

# Add to dashboard_queries.py
def get_mood_history(user_id, days=7):
    """Get mood scores for the last N days"""
    pipeline = [
        {"$match": {"user_id": user_id}},
        {"$sort": {"created_at": -1}},
        {"$limit": days},
        {"$project": {"mood_score": 1, "created_at": 1}}
    ]
    return list(journal_entries.aggregate(pipeline))

def get_entries_by_category(user_id):
    """Get entries grouped by category/tags"""
    pipeline = [
        {"$match": {"user_id": user_id}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}}
    ]
    return list(journal_entries.aggregate(pipeline))

# ---------------- INDEX CREATION ----------------
def create_indexes():
    journal_entries.create_index([("user_id", 1)])
    journal_entries.create_index([("created_at", 1)])
    app_users.create_index([("status", 1)])