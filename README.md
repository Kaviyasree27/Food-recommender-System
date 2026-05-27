# 🍜 FoodieAI – Food Recommendation System

A Swiggy/Zomato-style food recommendation system built with Flask + ML (Content-Based Filtering).

## Project Structure

```
food-recommender/
├── app.py              ← Flask backend (routes)
├── recommender.py      ← ML recommendation logic
├── requirements.txt    ← Python dependencies
├── data/
│   └── foods.csv       ← Food dataset
├── templates/
│   └── index.html      ← Frontend HTML
└── static/
    ├── css/style.css   ← Swiggy-style CSS
    └── js/main.js      ← Frontend JavaScript
```

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python app.py
```

### 3. Open in browser
```
http://127.0.0.1:5000
```

## Features
- Content-Based Filtering using TF-IDF + Cosine Similarity
- Search by food name, cuisine, or description
- Filter by cuisine category
- Swiggy/Zomato-style card UI with images
- Veg/Non-veg indicators
- Similarity % badge on recommendations
- Responsive design

## API Endpoints
| Method | Route | Description |
|--------|-------|-------------|
| POST | `/api/recommend` | Get similar dishes (body: `{"food_name": "Biryani"}`) |
| GET  | `/api/search?q=` | Search foods by keyword |
| GET  | `/api/cuisine/<name>` | Filter by cuisine |
| GET  | `/api/category/<name>` | Filter by category |
| GET  | `/api/top` | Get top-rated items |
| GET  | `/api/all` | Get all items |

## ML Technique Used
**Content-Based Filtering** with TF-IDF Vectorizer + Cosine Similarity
- Combines food name, cuisine, category, and description into feature tags
- Computes pairwise similarity between all food items
- Returns top-N most similar items for any given food
