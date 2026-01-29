from pymongo import MongoClient
from datetime import datetime, timedelta

# الاتصال بقاعدة البيانات
client = MongoClient("mongodb://localhost:27017/")
journal_db = client["journal_user_db"]
admin_db = client["admin_db"]

journal_entries = journal_db["journal_entries"]
mood_logs = journal_db["mood_logs"]
app_users = admin_db["app_users"]

# 📊 استعلامات المستخدم العادي
def get_total_entries(user_id):
    return journal_entries.count_documents({'user_id': user_id})

def get_average_mood(user_id):
    pipeline = [
        {'$match': {'user_id': user_id}},
        {'$group': {'_id': None, 'avg_mood': {'$avg': '$mood_score'}}}
    ]
    result = mood_logs.aggregate(pipeline)
    return next(result, {}).get('avg_mood', 0)

def get_weekly_entries(user_id):
    start_of_week = datetime.now() - timedelta(days=7)
    return journal_entries.count_documents({
        'user_id': user_id,
        'created_at': {'$gte': start_of_week}
    })

# 📈 استعلامات الموظف (admin)
def get_total_users():
    return app_users.count_documents({})

def get_active_users():
    return app_users.count_documents({'status': 'active'})

def get_entries_per_user():
    pipeline = [
        {'$group': {'_id': '$user_id', 'entries_count': {'$sum': 1}}}
    ]
    return list(journal_entries.aggregate(pipeline))

# ⚙️ إضافة الفهارس لتحسين الأداء
def create_indexes():
    journal_entries.create_index([('user_id', 1)])
    journal_entries.create_index([('created_at', 1)])
    mood_logs.create_index([('user_id', 1)])
    app_users.create_index([('status', 1)])
