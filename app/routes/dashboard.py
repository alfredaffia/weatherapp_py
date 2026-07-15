from flask import Blueprint, render_template
from flask_login import login_required, current_user
from datetime import datetime
from app import mongo

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def dashboard():
    recent = list(mongo.db.search_history.find(
        {'user_id': current_user._id}
    ).sort('searched_at', -1).limit(5))

    favorites = list(mongo.db.favorites.find({'user_id': current_user._id}))

    return render_template('dashboard/dashboard.html',
                           recent=recent,
                           favorites=favorites,
                           now=datetime.now())
