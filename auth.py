from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
import random

auth = Blueprint('auth', __name__)

AVATAR_COLORS = [
    '#FC8019', '#E23744', '#60B246', '#1BA672',
    '#0D6EFD', '#6F42C1', '#FD7E14', '#20C997',
]

# ── Signup ────────────────────────────────────────────────────────────────────

@auth.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    if request.method == 'POST':
        data      = request.get_json() if request.is_json else request.form
        username  = data.get('username', '').strip()
        email     = data.get('email', '').strip().lower()
        password  = data.get('password', '')
        full_name = data.get('full_name', '').strip()

        errors = {}
        if not username or len(username) < 3:
            errors['username'] = 'Username must be at least 3 characters.'
        if not email or '@' not in email:
            errors['email'] = 'Enter a valid email address.'
        if not password or len(password) < 6:
            errors['password'] = 'Password must be at least 6 characters.'
        if User.query.filter_by(username=username).first():
            errors['username'] = 'Username already taken.'
        if User.query.filter_by(email=email).first():
            errors['email'] = 'Email already registered.'

        if errors:
            if request.is_json:
                return jsonify({'success': False, 'errors': errors}), 400
            return render_template('auth.html', mode='signup', errors=errors,
                                   form_data={'username': username, 'email': email, 'full_name': full_name})

        user = User(
            username     = username,
            email        = email,
            full_name    = full_name,
            avatar_color = random.choice(AVATAR_COLORS),
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user, remember=True)

        if request.is_json:
            return jsonify({'success': True, 'redirect': url_for('home')})
        return redirect(url_for('home'))

    return render_template('auth.html', mode='signup', errors={}, form_data={})


# ── Login ─────────────────────────────────────────────────────────────────────

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    # ✅ Pick up logout flash message if present
    logged_out = request.args.get('logged_out', False)

    if request.method == 'POST':
        data       = request.get_json() if request.is_json else request.form
        identifier = data.get('identifier', '').strip()
        password   = data.get('password', '')
        remember   = data.get('remember', False)
        if isinstance(remember, str):
            remember = remember.lower() in ('true', '1', 'on')

        user = (User.query.filter_by(username=identifier).first() or
                User.query.filter_by(email=identifier.lower()).first())

        if not user or not user.check_password(password):
            error = 'Invalid username/email or password.'
            if request.is_json:
                return jsonify({'success': False, 'errors': {'general': error}}), 401
            return render_template('auth.html', mode='login', errors={'general': error},
                                   form_data={'identifier': identifier})

        login_user(user, remember=remember)

        next_page = request.args.get('next')
        if request.is_json:
            return jsonify({'success': True, 'redirect': next_page or url_for('home')})
        return redirect(next_page or url_for('home'))

    return render_template('auth.html', mode='login', errors={}, form_data={},
                           logged_out=logged_out)


# ── Logout ────────────────────────────────────────────────────────────────────

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    # ✅ Redirect to login with logged_out flag so we can show a message
    return redirect(url_for('auth.login', logged_out=1))