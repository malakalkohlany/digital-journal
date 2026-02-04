from pymongo import MongoClient
from datetime import datetime, timedelta

# [1] Connection to the database
client = MongoClient("mongodb://localhost:27017/")
journal_user_db = client["journal_user_db"]
admin_analytics_db = client["admin_analytics_db"]

# [2] Define collections
journal_entries = journal_user_db["journal_entries"]
mood_logs = journal_user_db["mood_logs"]
app_users = admin_analytics_db["app_users"]

# 📊 Regular User Queries [2]
def get_total_entries(user_id):
    """Counts how many times a user has written in their journal."""
    return journal_entries.count_documents({'user_id': user_id})

def get_average_mood(user_id):
    """Calculates the average mood score using an aggregation pipeline."""
    pipeline = [
        {'$match': {'user_id': user_id}},
        {'$group': {'_id': None, 'avg_mood': {'$avg': '$mood_score'}}}
    ]
    result = journal_entries.aggregate(pipeline)
    return next(result, {}).get('avg_mood', 0)

def get_weekly_entries(user_id):
    """Counts entries made within the last 7 days."""
    start_of_week = datetime.now() - timedelta(days=7)
    return journal_entries.count_documents({
        'user_id': user_id,
        'created_at': {'$gte': start_of_week}
    })

# 📈 Employee (Admin) Queries [3]
def get_total_users():
    """Returns the total number of users in the system."""
    return app_users.count_documents({})

def get_active_users():
    """Returns the number of users with an 'active' status."""
    return app_users.count_documents({'status': 'active'})

def get_entries_per_user():
    """Aggregates the number of journal entries for every user."""
    pipeline = [
        {'$group': {'_id': '$user_id', 'entries_count': {'$sum': 1}}}
    ]
    return list(journal_entries.aggregate(pipeline))

#indexes
def create_indexes():
    journal_entries.create_index([('user_id', 1)])
    journal_entries.create_index([('created_at', 1)])
    app_users.create_index([('status', 1)])