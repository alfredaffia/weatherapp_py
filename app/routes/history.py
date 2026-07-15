from flask import Blueprint, render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app import mongo

history_bp = Blueprint('history', __name__, url_prefix='/history')


@history_bp.route('/')
@login_required
def history():
    entries = list(mongo.db.search_history.find(
        {'user_id': current_user._id}
    ).sort('searched_at', -1).limit(50))
    return render_template('dashboard/history.html', history=entries)


@history_bp.route('/clear', methods=['POST'])
@login_required
def clear_history():
    mongo.db.search_history.delete_many({'user_id': current_user._id})
    flash('Search history cleared.', 'success')
    return redirect(url_for('history.history'))
