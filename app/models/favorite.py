from datetime import datetime


def make_favorite(user_id, city, country, label=None):
    return {
        'user_id': user_id,
        'city': city,
        'country': country,
        'label': label or city,
        'created_at': datetime.utcnow()
    }
