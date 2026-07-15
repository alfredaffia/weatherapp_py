from flask_login import UserMixin
from bson import ObjectId


class User(UserMixin):
    def __init__(self, user_doc):
        self._id = str(user_doc['_id'])
        self.username = user_doc.get('username', '')
        self.email = user_doc.get('email', '')
        self.password_hash = user_doc.get('password_hash', '')
        self.created_at = user_doc.get('created_at')

    def get_id(self):
        return self._id

    @staticmethod
    def from_db(user_doc):
        if user_doc:
            return User(user_doc)
        return None
