use journal_user_db
db.createCollection("journal_entries")
db.createCollection("mood_logs")

use admin_analytics_db
db.createCollection("app_users")
db.createCollection("usage_stats")
db.createCollection("auth_users")