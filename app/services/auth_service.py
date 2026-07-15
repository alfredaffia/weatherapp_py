import bcrypt
from datetime import datetime
from bson import ObjectId
from app.models import default_settings


def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def register_user(mongo, username, email, password):
    # Check duplicates
    if mongo.db.users.find_one({'email': email}):
        return None, 'Email already registered.'
    if mongo.db.users.find_one({'username': username}):
        return None, 'Username already taken.'

    user_doc = {
        'username': username,
        'email': email,
        'password_hash': hash_password(password),
        'created_at': datetime.utcnow()
    }
    result = mongo.db.users.insert_one(user_doc)
    user_id = str(result.inserted_id)

    # Create default settings for new user
    settings = default_settings(user_id)
    mongo.db.settings.insert_one(settings)

    return user_id, None


def get_user_by_email(mongo, email):
    return mongo.db.users.find_one({'email': email})


def get_user_by_id(mongo, user_id):
    try:
        return mongo.db.users.find_one({'_id': ObjectId(user_id)})
    except Exception:
        return None
