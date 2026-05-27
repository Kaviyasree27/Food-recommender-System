from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_login import LoginManager, current_user, login_required
from models import db, User
from auth import auth
from profile import profile_bp
from recommender import (
    get_recommendations_by_name,
    get_recommendations_by_cuisine,
    get_recommendations_by_category,
    get_top_rated,
    get_all_foods,
    get_cuisines,
    get_categories,
    search_foods,
)
import os

app = Flask(__name__)

# ── Config ────────────────────────────────────────────────────────────────────

app.config['SECRET_KEY']                     = 'foodieai-super-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI']        = 'sqlite:///foodieai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['REMEMBER_COOKIE_DURATION']       = 60 * 60 * 24 * 30   # 30 days

# ── Extensions ────────────────────────────────────────────────────────────────

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view    = 'auth.login'
login_manager.login_message = 'Please log in to continue.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ── Blueprints ────────────────────────────────────────────────────────────────

app.register_blueprint(auth)
app.register_blueprint(profile_bp)

# ── Create DB tables on first run ─────────────────────────────────────────────

with app.app_context():
    db.create_all()

# ── Pages ─────────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    # 🔒 Redirect unauthenticated users to login
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))

    top_foods  = get_top_rated(8)
    cuisines   = get_cuisines()
    categories = get_categories()
    return render_template('index.html',
                           top_foods=top_foods,
                           cuisines=cuisines,
                           categories=categories)

# ── API Routes ────────────────────────────────────────────────────────────────

@app.route('/api/recommend', methods=['POST'])
@login_required
def recommend():
    data      = request.get_json()
    food_name = data.get('food_name', '').strip()
    if not food_name:
        return jsonify({'error': 'Food name is required'}), 400
    results = get_recommendations_by_name(food_name)
    return jsonify({'recommendations': results, 'query': food_name})


@app.route('/api/search', methods=['GET'])
@login_required
def search():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({'results': []})
    results = search_foods(query)
    return jsonify({'results': results})


@app.route('/api/cuisine/<cuisine_name>', methods=['GET'])
@login_required
def by_cuisine(cuisine_name):
    results = get_recommendations_by_cuisine(cuisine_name)
    return jsonify({'results': results, 'cuisine': cuisine_name})


@app.route('/api/category/<category_name>', methods=['GET'])
@login_required
def by_category(category_name):
    results = get_recommendations_by_category(category_name)
    return jsonify({'results': results, 'category': category_name})


@app.route('/api/top', methods=['GET'])
@login_required
def top_rated():
    results = get_top_rated(8)
    return jsonify({'results': results})




@app.route('/api/ai-assistant', methods=['POST'])
@login_required
def ai_assistant():
    data = request.get_json()
    message = data.get('message', '').strip()

    if not message:
        return jsonify({'reply': 'Tell me what food you are craving 🍜'})

    query = message.lower()

    spicy_keywords = ['spicy', 'hot', 'masala']
    sweet_keywords = ['sweet', 'dessert']
    healthy_keywords = ['healthy', 'diet', 'light']

    if any(word in query for word in spicy_keywords):
        results = get_recommendations_by_category('Spicy')[:3]
        intro = '🔥 Here are some spicy picks you might love:'
    elif any(word in query for word in sweet_keywords):
        results = get_recommendations_by_category('Dessert')[:3]
        intro = '🍰 Craving something sweet? Try these:'
    elif any(word in query for word in healthy_keywords):
        results = search_foods('salad')[:3]
        intro = '🥗 Healthy and light recommendations for you:'
    else:
        results = search_foods(message)[:3]
        intro = f'🤖 AI foodie assistant found these for "{message}":'

    if not results:
        return jsonify({'reply': '😕 I could not find matching dishes. Try searching by cuisine, taste, or dish name.'})

    food_list = '\n'.join([
        f"• {food['name']} ({food['cuisine']}) ⭐ {food['rating']}"
        for food in results
    ])

    return jsonify({'reply': f'{intro}\n\n{food_list}'})

@app.route('/api/all', methods=['GET'])
@login_required
def all_foods():
    results = get_all_foods()
    return jsonify({'results': results})


if __name__ == '__main__':
    app.run(debug=True)