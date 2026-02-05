import json
import os
from pymongo import MongoClient

# الاتصال بـ MongoDB
client = MongoClient("mongodb://localhost:27017/")

data_folder = 'db'

# القواعد التي سنتعامل معها
databases = ["journal_user_db", "admin_db"]

# (اختياري) مسح القواعد القديمة لضمان عدم التكرار
# for db_name in databases:
#     client.drop_database(db_name)

for filename in os.listdir(data_folder):
    if filename.endswith('.json'):
        file_path = os.path.join(data_folder, filename)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f) # هنا تم تعريف data بشكل صحيح
            
        # تحديد القاعدة بناءً على اسم الملف
        if "journal" in filename or "mood" in filename:
            db = client["journal_user_db"]
        else:
            db = client["admin_db"]
            
        collection_name = filename.replace(".json", "")
        collection_obj = db[collection_name]
        
        # التأكد من إدخال البيانات فقط إذا كانت موجودة
        if data:
            if isinstance(data, list):
                collection_obj.insert_many(data) # تم تصحيح الاسم هنا
            else:
                collection_obj.insert_one(data)
            print(f"✅ Successfully imported: {filename}")

print("✅ All databases updated successfully!")