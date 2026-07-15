from datetime import datetime


def make_search_entry(user_id, city, country):
    return {
        'user_id': user_id,
        'city': city,
        'country': country,
        'searched_at': datetime.utcnow()
    }
