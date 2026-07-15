from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app import mongo

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')


@settings_bp.route('/', methods=['GET', 'POST'])
@login_required
def settings():
    user_settings = mongo.db.settings.find_one({'user_id': current_user._id})

    if request.method == 'POST':
        unit = request.form.get('unit', 'metric')
        dark_mode = request.form.get('dark_mode') == 'on'
        default_city = request.form.get('default_city', '').strip()

        mongo.db.settings.update_one(
            {'user_id': current_user._id},
            {'$set': {'unit': unit, 'dark_mode': dark_mode, 'default_city': default_city}},
            upsert=True
        )
        flash('Settings saved.', 'success')
        return redirect(url_for('settings.settings'))

    return render_template('dashboard/settings.html', settings=user_settings)


@settings_bp.route('/toggle-dark-mode', methods=['POST'])
@login_required
def toggle_dark_mode():
    user_settings = mongo.db.settings.find_one({'user_id': current_user._id})
    current_mode = user_settings.get('dark_mode', False) if user_settings else False
    mongo.db.settings.update_one(
        {'user_id': current_user._id},
        {'$set': {'dark_mode': not current_mode}},
        upsert=True
    )
    return {'dark_mode': not current_mode}, 200
