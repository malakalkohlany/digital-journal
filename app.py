from flask import Flask, render_template, request, redirect, url_for, session
import dashboard_queries as db_queries
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId

client = MongoClient("mongodb://localhost:27017/")
admin_analytics_db = client["admin_analytics_db"]
journal_user_db = client["journal_user_db"]
auth_users = admin_analytics_db["auth_users"] 

# Initialize Flask app with the correct name variable
app = Flask(__name__)
app.secret_key = "mononote_secret_key"

#--------------------------------
#------------ Login -------------
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        user = auth_users.find_one({"username": username, "password": password})
        if user:
            session["user_id"] = str(user["_id"])
            session["role"] = user.get("role")
            return redirect(url_for("overview"))
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

#--------------------------------
#------------ Logout ------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

#--------------------------------
#---------- Overview ------------
@app.route("/overview")
def overview():
    if "user_id" not in session:
        return redirect(url_for("login"))

    role = session["role"]
    u_id = session["user_id"]
    summary_cards = []
    charts = []

    if role == "employee":
        # Admin metrics using dashboard.py queries
        summary_cards = [
            {"title": "Total Users", "value": db_queries.get_total_users()},
            {"title": "Active Users", "value": db_queries.get_active_users()}
        ]
        charts = [{"title": "Entries per User", "placeholder": "Admin_Chart_Data"}]
    else:
        # Regular user metrics
        summary_cards = [
            {"title": "Total Entries", "value": db_queries.get_total_entries(u_id)},
            {"title": "Average Mood", "value": round(db_queries.get_average_mood(u_id), 2)},
            {"title": "Weekly Activity", "value": db_queries.get_weekly_entries(u_id)}
        ]
        charts = [{"title": "Mood History", "placeholder": "User_Chart_Data"}]

    return render_template("overview.html", summary_cards=summary_cards, charts=charts)

#--------------------------------
#--------- Management -----------
# -------------------- MANAGEMENT --------------------
@app.route("/management")
def management():
    if "user_id" not in session:
        return redirect(url_for("login"))
    
    role = session["role"]

    if role == "employee":
        headers = ["username", "role"]
        documents = list(auth_users.find({}, {"password": 0}))  # hide passwords
        collection_name = "User Management"

    else:
        headers = ["title", "content", "created_at"]
        journal_entries = journal_user_db["journal_entries"]

        query_user_id = session["user_id"]  # ObjectId if fixed login
        documents = list(journal_entries.find({"user_id": query_user_id}))
        collection_name = "My Journal"

    for doc in documents:
        doc["_id"] = str(doc["_id"])
        for key in doc:
            if isinstance(doc[key], datetime):
                doc[key] = doc[key].strftime("%Y-%m-%d %H:%M")

    print(f"[DEBUG] Role={role}, Docs={len(documents)}")

    return render_template(
        "management.html",
        role=role,
        headers=headers,
        documents=documents,
        collection_name=collection_name
    )


#--------------------------------
#---------- Create db -----------
@app.route("/create_db", methods=["POST"])
def create_db():
    if session.get("role") == "employee":
        new_db_name = request.form.get("db_name")
        client[new_db_name]["init_col"].insert_one({"created_at": datetime.now()})
    return redirect(url_for("management"))

#--------------------------------
#---------- Indexes ------------
db_queries.create_indexes()

#--------------------------------
#---------- Run App ------------
if __name__ == "__main__":
    app.run(debug=True)

