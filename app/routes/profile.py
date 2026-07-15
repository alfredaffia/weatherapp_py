from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from bson import ObjectId
from app import mongo
from app.services.auth_service import check_password, hash_password

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')


@profile_bp.route('/', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        current_pw = request.form.get('current_password', '')
        new_pw = request.form.get('new_password', '')
        confirm_pw = request.form.get('confirm_password', '')

        user_doc = mongo.db.users.find_one({'_id': ObjectId(current_user._id)})

        updates = {}
        if username and username != current_user.username:
            existing = mongo.db.users.find_one({'username': username})
            if existing:
                flash('Username already taken.', 'error')
                return redirect(url_for('profile.profile'))
            updates['username'] = username

        if current_pw:
            if not check_password(current_pw, user_doc['password_hash']):
                flash('Current password is incorrect.', 'error')
                return redirect(url_for('profile.profile'))
            if new_pw != confirm_pw:
                flash('New passwords do not match.', 'error')
                return redirect(url_for('profile.profile'))
            if len(new_pw) < 6:
                flash('New password must be at least 6 characters.', 'error')
                return redirect(url_for('profile.profile'))
            updates['password_hash'] = hash_password(new_pw)

        if updates:
            mongo.db.users.update_one({'_id': ObjectId(current_user._id)}, {'$set': updates})
            flash('Profile updated successfully.', 'success')
        else:
            flash('No changes made.', 'info')

        return redirect(url_for('profile.profile'))

    return render_template('dashboard/profile.html')
