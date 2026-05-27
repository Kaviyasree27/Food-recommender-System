from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, Favourite, Order
from datetime import datetime

profile_bp = Blueprint('profile', __name__)


# ── Profile Page ──────────────────────────────────────────────────────────────

@profile_bp.route('/profile')
@login_required
def profile():
    favourites = Favourite.query.filter_by(user_id=current_user.id)\
                                .order_by(Favourite.added_at.desc()).all()
    orders     = Order.query.filter_by(user_id=current_user.id)\
                            .order_by(Order.ordered_at.desc()).limit(20).all()
    return render_template('profile.html',
                           user=current_user,
                           favourites=favourites,
                           orders=orders)


# ── Update Profile ────────────────────────────────────────────────────────────

@profile_bp.route('/api/profile/update', methods=['POST'])
@login_required
def update_profile():
    data      = request.get_json()
    full_name = data.get('full_name', '').strip()
    phone     = data.get('phone', '').strip()

    if full_name:
        current_user.full_name = full_name
    current_user.phone = phone
    db.session.commit()
    return jsonify({'success': True, 'message': 'Profile updated!'})


# ── Toggle Favourite ──────────────────────────────────────────────────────────

@profile_bp.route('/api/favourite/toggle', methods=['POST'])
@login_required
def toggle_favourite():
    data = request.get_json()
    food_id = data.get('food_id')

    existing = Favourite.query.filter_by(
        user_id=current_user.id, food_id=food_id
    ).first()

    if existing:
        db.session.delete(existing)
        db.session.commit()
        return jsonify({'success': True, 'action': 'removed'})
    else:
        fav = Favourite(
            user_id     = current_user.id,
            food_id     = int(food_id),
            food_name   = data.get('food_name', ''),
            food_image  = data.get('food_image', ''),
            food_price  = float(data.get('food_price', 0)),
            food_rating = float(data.get('food_rating', 0)),
            cuisine     = data.get('cuisine', ''),
            restaurant  = data.get('restaurant', ''),
        )
        db.session.add(fav)
        db.session.commit()
        return jsonify({'success': True, 'action': 'added'})


# ── Get Favourites (for heart icon state) ────────────────────────────────────

@profile_bp.route('/api/favourite/list', methods=['GET'])
@login_required
def list_favourites():
    favs = Favourite.query.filter_by(user_id=current_user.id).all()
    return jsonify({'favourite_ids': [f.food_id for f in favs]})


# ── Add Order ─────────────────────────────────────────────────────────────────

@profile_bp.route('/api/order/add', methods=['POST'])
@login_required
def add_order():
    data     = request.get_json()
    quantity = int(data.get('quantity', 1))
    price    = float(data.get('food_price', 0))

    order = Order(
        user_id      = current_user.id,
        food_id      = int(data.get('food_id', 0)),
        food_name    = data.get('food_name', ''),
        food_image   = data.get('food_image', ''),
        food_price   = price,
        cuisine      = data.get('cuisine', ''),
        restaurant   = data.get('restaurant', ''),
        quantity     = quantity,
        total_amount = price * quantity,
        status       = 'Delivered',
    )
    db.session.add(order)
    db.session.commit()
    return jsonify({'success': True, 'order_id': order.id})