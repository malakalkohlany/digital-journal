# ======================= app.py =======================
from flask import Flask, flash, render_template, request, redirect, url_for, session
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId
import dashboard_queries as db_queries

# ---------------- INITIALIZATION ----------------
app = Flask(__name__)
app.secret_key = "mononote_secret_key"

# ---------------- DATABASE CONNECTION ----------------
client = MongoClient("mongodb://localhost:27017/")
admin_analytics_db = client["admin_analytics_db"]
journal_user_db = client["journal_user_db"]
auth_users = admin_analytics_db["auth_users"]

# ---------------- COLLECTION CONFIGURATION ----------------
USER_COLLECTIONS = ["journal_entries", "mood_logs"]
ADMIN_COLLECTIONS = ["usage_stats", "app_users"]

USER_FIELDS = {
    "journal_entries": ["title", "content", "created_at"],
    "mood_logs": ["mood_label", "mood_score", "date"],
}

ADMIN_FIELDS = {
    "usage_stats": ["user_id", "entries_count", "avg_mood"],
    "app_users": ["user_id", "last_active", "status"],
}

# ---------------- AUTHENTICATION ROUTES ----------------
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        user = auth_users.find_one({"username": username, "password": password})
        
        if user:
            session["auth_id"] = user["_id"]
            session["role"] = user["role"]
            session["app_uid"] = "u1"
            return redirect(url_for("overview"))
        
        return render_template("login.html", error="Invalid credentials")
    
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- PROTECTED ROUTES ----------------
def login_required(f):
    def wrapper(*args, **kwargs):
        if "role" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

# ---------------- OVERVIEW PAGE ----------------
@app.route("/overview")
@login_required
def overview():
    role = session["role"]
    u_id = session.get("app_uid")
    summary_cards = []
    chart_data = []
    
    if role == "employee":
        summary_cards = [
            {"title": "Total Users", "value": db_queries.get_total_users()},
            {"title": "Active Users", "value": db_queries.get_active_users()},
        ]
        # Admin gets 2 charts
        entries_per_user = db_queries.get_entries_per_user()
        chart_data = [
            {
                "id": "chart1",
                "title": "Entries per User",
                "type": "bar",
                "labels": [f"User {i+1}" for i in range(min(7, len(entries_per_user)))],
                "data": [entry["entries_count"] for entry in entries_per_user[:7]],
                "color": "#996299"  # Purple
            },
            {
                "id": "chart2", 
                "title": "User Activity Trend",
                "type": "line",
                "labels": ["Week 1", "Week 2", "Week 3", "Week 4"],
                "data": [45, 52, 48, 60],  # Example data
                "color": "#8db99a"  # Green
            }
        ]
    else:
        summary_cards = [
            {"title": "Total Entries", "value": db_queries.get_total_entries()},
            {"title": "Average Mood", "value": round(db_queries.get_average_mood(), 2)},
            {"title": "Weekly Activity", "value": db_queries.get_weekly_entries()},
        ]
        # User gets 2 charts
        chart_data = [
            {
                "id": "chart1",
                "title": "Mood History",
                "type": "line",
                "labels": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                "data": [6, 7, 5, 8, 6, 9, 7],
                "color": "#8db99a"  # Green
            },
            {
                "id": "chart2",
                "title": "Entries by Type",
                "type": "doughnut",
                "labels": ["Work", "Personal", "Goals", "Reflections"],
                "data": [30, 25, 20, 25],
                "color": "#996299"  # Purple
            }
        ]
    
    print("Chart data being sent:", chart_data)  # Debug print
    return render_template("overview.html", 
                          summary_cards=summary_cards, 
                          chart_data=chart_data)


#----------------- My journal --------------------
# Add these routes to your app.py

@app.route("/my_journal")
@login_required
def my_journal():
    if session.get("role") != "user":
        return redirect(url_for("overview"))
    
    # Get page number from query parameter, default to 1
    page = int(request.args.get('page', 1))
    entries_per_page = 6  # Show 6 entries per page
    
    user_id = session.get("app_uid")
    
    # Count total entries
    total_entries = journal_user_db["journal_entries"].count_documents({"user_id": user_id})
    
    # Calculate pagination
    total_pages = max(1, (total_entries + entries_per_page - 1) // entries_per_page)  # Ceiling division
    page = min(max(1, page), total_pages)  # Ensure page is within bounds
    skip = (page - 1) * entries_per_page
    
    # Get paginated entries
    entries_cursor = journal_user_db["journal_entries"].find(
        {"user_id": user_id}
    ).sort("created_at", -1).skip(skip).limit(entries_per_page)
    
    # Convert cursor to list
    entries = []
    for entry in entries_cursor:
        entry["_id"] = str(entry["_id"])
        entries.append(entry)
    
    return render_template(
        "my_journal.html",
        entries=entries,
        current_page=page,
        total_pages=total_pages,
        total_entries=total_entries
    )

@app.route("/save_journal_entry", methods=["POST"])
@login_required
def save_journal_entry():
    if session.get("role") != "user":
        return redirect(url_for("overview"))
    
    entry_id = request.form.get("entry_id")
    title = request.form.get("title")
    content = request.form.get("content")
    mood = request.form.get("mood")
    mood_score = request.form.get("mood_score")
    tags = request.form.get("tags", "").split(",")
    
    # Clean up tags
    tags = [tag.strip() for tag in tags if tag.strip()]
    
    entry_data = {
        "user_id": session.get("app_uid"),
        "title": title,
        "content": content,
        "mood": mood,
        "mood_score": int(mood_score) if mood_score else 5,
        "tags": tags,
        "last_updated": datetime.now()
    }
    
    if entry_id:
        # Update existing entry
        journal_user_db["journal_entries"].update_one(
            {"_id": entry_id, "user_id": session.get("app_uid")},
            {"$set": entry_data}
        )
        flash("Entry updated successfully!", "success")
    else:
        # Create new entry
        entry_data["created_at"] = datetime.now()
        journal_user_db["journal_entries"].insert_one(entry_data)
        flash("New entry created!", "success")
    
    return redirect(url_for("my_journal"))

@app.route("/delete_journal_entry", methods=["POST"])
@login_required
def delete_journal_entry():
    if session.get("role") != "user":
        return redirect(url_for("overview"))
    
    entry_id = request.form.get("entry_id")
    
    if entry_id:
        journal_user_db["journal_entries"].delete_one(
            {"_id": entry_id, "user_id": session.get("app_uid")}
        )
        flash("Entry deleted successfully!", "success")
    
    return redirect(url_for("my_journal"))

# ---------------- MANAGEMENT PAGE ----------------
@app.route("/management")
@login_required
def management():
    role = session["role"]

    page = int(request.args.get('page', 1))
    items_per_page = 5
    
    if role == "employee":
        db = admin_analytics_db
        collections = ADMIN_COLLECTIONS
        fields_map = ADMIN_FIELDS
        query_filter = {}
    else:
        db = journal_user_db
        collections = USER_COLLECTIONS
        fields_map = USER_FIELDS
        query_filter = {"user_id": session.get("app_uid")}
    
    tables = {}
    pagination_info = {}
    
    for collection_name in collections:
        collection = db[collection_name]
        
        # Count total documents
        total_docs = collection.count_documents({})
        
        # Calculate pagination
        total_pages = (total_docs + items_per_page - 1) // items_per_page  # Ceiling division
        skip = (page - 1) * items_per_page
        
        # Get paginated documents
        documents = list(collection.find({}).skip(skip).limit(items_per_page))
        
        allowed_fields = fields_map.get(collection_name, [])
        filtered_docs = []
        
        for doc in documents:
            filtered_doc = {"_id": str(doc.get("_id"))}
            for field in allowed_fields:
                if field in doc:
                    filtered_doc[field] = doc[field]
                else:
                    filtered_doc[field] = ""
            filtered_docs.append(filtered_doc)
        
        tables[collection_name] = filtered_docs
        
        # Store pagination info for this table
        pagination_info[collection_name] = {
            'current_page': page,
            'total_pages': total_pages,
            'total_docs': total_docs,
            'has_prev': page > 1,
            'has_next': page < total_pages,
            'items_per_page': items_per_page
        }
    
    return render_template("management.html", 
                          role=role, 
                          tables=tables, 
                          pagination=pagination_info,
                          current_page=page)

# ---------------- DATABASE OPERATIONS ----------------
@app.route("/create_db", methods=["POST"])
def create_db():
    if session.get("role") == "employee":
        new_db_name = request.form.get("db_name")
        collection_name = request.form.get("collection_name", "init_col")  # Default or custom
        
        if new_db_name:
            try:
                # Create database with specified collection
                client[new_db_name][collection_name].insert_one({
                    "created_at": datetime.now(),
                    "created_by": session.get("username", "admin"),
                    "type": "initialization_record",
                    "status": "active"
                })
                flash(f"Database '{new_db_name}' with collection '{collection_name}' created successfully!", "success")
            except Exception as e:
                flash(f"Error creating database: {str(e)}", "error")
    return redirect(url_for("management"))

@app.route("/save_document", methods=["POST"])
def save_document():
    collection_name = request.form.get("collection")
    doc_id = request.form.get("doc_id")
    
    db = journal_user_db if session.get("role") != "employee" else admin_analytics_db
    collection = db[collection_name]
    
    document = {}
    for key in request.form:
        if key not in ["collection", "doc_id"]:
            document[key] = request.form[key]
    
    if doc_id:
        collection.update_one({"_id": doc_id}, {"$set": document})
    else:
        new_id = f"{collection_name[:2]}{collection.count_documents({}) + 1}"
        document["_id"] = new_id
        collection.insert_one(document)
    
    return redirect(url_for("management"))

@app.route("/delete_document", methods=["POST"])
def delete_document():
    collection_name = request.form.get("collection")
    doc_id = request.form.get("doc_id")
    
    db = journal_user_db if session.get("role") != "employee" else admin_analytics_db
    collection = db[collection_name]
    collection.delete_one({"_id": doc_id})
    
    return redirect(url_for("management"))

# ---------------- APPLICATION STARTUP ----------------
if __name__ == "__main__":
    db_queries.create_indexes()
    app.run(debug=True)