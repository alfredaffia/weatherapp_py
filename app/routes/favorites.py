from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from bson import ObjectId
from app import mongo
from app.models import make_favorite

favorites_bp = Blueprint('favorites', __name__, url_prefix='/favorites')


@favorites_bp.route('/')
@login_required
def favorites():
    favs = list(mongo.db.favorites.find({'user_id': current_user._id}).sort('created_at', -1))
    return render_template('dashboard/favorites.html', favorites=favs)


@favorites_bp.route('/add', methods=['POST'])
@login_required
def add_favorite():
    city = request.form.get('city', '').strip()
    country = request.form.get('country', '').strip()
    label = request.form.get('label', '').strip() or city

    if not city:
        flash('City name is required.', 'error')
        return redirect(url_for('weather.weather'))

    # Avoid duplicates
    existing = mongo.db.favorites.find_one({'user_id': current_user._id, 'city': city})
    if existing:
        flash(f'{city} is already in your favorites.', 'info')
        return redirect(url_for('weather.weather', city=city))

    fav = make_favorite(current_user._id, city, country, label)
    mongo.db.favorites.insert_one(fav)
    flash(f'{city} added to favorites.', 'success')
    return redirect(url_for('weather.weather', city=city))


@favorites_bp.route('/edit/<fav_id>', methods=['POST'])
@login_required
def edit_favorite(fav_id):
    label = request.form.get('label', '').strip()
    try:
        mongo.db.favorites.update_one(
            {'_id': ObjectId(fav_id), 'user_id': current_user._id},
            {'$set': {'label': label}}
        )
        flash('Favorite updated.', 'success')
    except Exception:
        flash('Could not update favorite.', 'error')
    return redirect(url_for('favorites.favorites'))


@favorites_bp.route('/delete/<fav_id>', methods=['POST'])
@login_required
def delete_favorite(fav_id):
    try:
        mongo.db.favorites.delete_one({'_id': ObjectId(fav_id), 'user_id': current_user._id})
        flash('Favorite removed.', 'success')
    except Exception:
        flash('Could not remove favorite.', 'error')
    return redirect(url_for('favorites.favorites'))
