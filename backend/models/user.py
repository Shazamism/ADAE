from flask_pymongo import PyMongo
from datetime import datetime
from config import Config

class UserModel:
    def __init__(self, mongo_client):
        self.collection = mongo_client.db.users

    def create_user(self, user_id):
        user = {
            "_id": user_id,
            "style": "visual",
            "math_tolerance": 0.2,
            "pace": "medium",
            "xp": 0,
            "level": 1,
            "unlocked_nodes": ["ml_intro"],
            "progress": {},
            "created_at": datetime.utcnow(),
            "last_active": datetime.utcnow()
        }
        try:
            self.collection.insert_one(user)
            return user
        except Exception:
            return self.get_user(user_id)

    def get_user(self, user_id):
        return self.collection.find_one({"_id": user_id})

    def update_user(self, user_id, update_data):
        self.collection.update_one({"_id": user_id}, {"$set": update_data})
        return self.get_user(user_id)

# Note: Initialization happens in app.py when Mongo is ready
