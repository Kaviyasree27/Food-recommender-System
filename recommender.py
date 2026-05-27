import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import random

# ──────────────────────────────────────────────────────────────────────────────
# LOAD DATA
# ──────────────────────────────────────────────────────────────────────────────

df = pd.read_csv('data/foods.csv')
df = df.reset_index(drop=True)

# ──────────────────────────────────────────────────────────────────────────────
# FEATURE ENGINEERING
# ──────────────────────────────────────────────────────────────────────────────

def build_tags(row):

    # Higher weights = more importance

    name_part = (str(row['name']) + ' ') * 5

    cuisine_part = (str(row['cuisine']) + ' ') * 4

    category_part = (str(row['category']) + ' ') * 5

    description_part = (str(row['description']) + ' ') * 2

    restaurant_part = (str(row['restaurant']) + ' ') * 1

    # Better veg/nonveg separation
    veg_part = (
        'vegetarian veg paneer dosa idli mushroom salad dessert'
        if str(row['veg']).lower() == 'true'
        else 'nonveg chicken mutton fish egg meat shawarma kebab burger'
    )

    return f"""
    {name_part}
    {cuisine_part}
    {category_part}
    {description_part}
    {restaurant_part}
    {veg_part}
    """

# Create tags column
df['tags'] = df.apply(build_tags, axis=1)

# ──────────────────────────────────────────────────────────────────────────────
# TF-IDF VECTORIZATION
# ──────────────────────────────────────────────────────────────────────────────

tfidf = TfidfVectorizer(
    stop_words='english',
    ngram_range=(1, 2),
    max_features=5000
)

tfidf_matrix = tfidf.fit_transform(df['tags'])

# ──────────────────────────────────────────────────────────────────────────────
# COSINE SIMILARITY
# ──────────────────────────────────────────────────────────────────────────────

cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

# ──────────────────────────────────────────────────────────────────────────────
# NORMALIZE SIMILARITY SCORE
# ──────────────────────────────────────────────────────────────────────────────

def normalize_similarity(score):

    score = max(0, min(score, 1))

    # Better scaling for realistic percentages
    normalized = 60 + (score * 40)

    return round(normalized, 1)

# ──────────────────────────────────────────────────────────────────────────────
# GENERATE MATCH LABEL
# ──────────────────────────────────────────────────────────────────────────────

def get_match_label(score):

    if score >= 90:
        return "Perfect Match"

    elif score >= 82:
        return "Excellent Match"

    elif score >= 74:
        return "Great Match"

    elif score >= 66:
        return "Good Match"

    else:
        return "Recommended"

# ──────────────────────────────────────────────────────────────────────────────
# SCORE CANDIDATES
# ──────────────────────────────────────────────────────────────────────────────

def _score_candidates(idx, exclude_idx=None, top_n=10):

    exclude = {idx}

    if exclude_idx:
        exclude.update(exclude_idx)

    sim_scores = []

    for i, sim in enumerate(cosine_sim[idx]):

        if i in exclude:
            continue

        # Remove weak matches
        if sim < 0.08:
            continue

        # Small randomness
        jitter = random.uniform(-0.01, 0.01)

        # Rating boost
        rating_boost = df.iloc[i]['rating'] / 25

        blended_score = sim + jitter + rating_boost

        sim_scores.append((i, blended_score))

    # Sort descending
    sim_scores.sort(key=lambda x: x[1], reverse=True)

    return sim_scores[:top_n]

# ──────────────────────────────────────────────────────────────────────────────
# DIVERSITY FILTER
# ──────────────────────────────────────────────────────────────────────────────

def _diverse_pick(candidates, top_n=10):

    seen_cuisine = {}
    seen_category = {}

    result = []

    for idx, score in candidates:

        cuisine = df.iloc[idx]['cuisine']
        category = df.iloc[idx]['category']

        cuisine_count = seen_cuisine.get(cuisine, 0)
        category_count = seen_category.get(category, 0)

        # Prevent too many duplicates
        if cuisine_count < 3 and category_count < 5:

            result.append((idx, score))

            seen_cuisine[cuisine] = cuisine_count + 1
            seen_category[category] = category_count + 1

        if len(result) == top_n:
            break

    return result

# ──────────────────────────────────────────────────────────────────────────────
# RECOMMEND BY FOOD NAME
# ──────────────────────────────────────────────────────────────────────────────

def get_recommendations_by_name(food_name, top_n=10):

    food_name = food_name.strip().lower()

    matches = df[
        df['name'].str.lower().str.contains(food_name, na=False)
    ]

    # Fallback search
    if matches.empty:

        matches = df[
            df['tags'].str.lower().str.contains(food_name, na=False)
        ]

    if matches.empty:
        return []

    idx = matches.index[0]

    # Bigger candidate pool
    candidates = _score_candidates(
        idx,
        top_n=top_n * 5
    )

    # Apply diversity
    diverse = _diverse_pick(
        candidates,
        top_n=top_n
    )

    result_indices = [i for i, _ in diverse]
    scores = [s for _, s in diverse]

    results = df.iloc[result_indices].copy()

    # Normalize similarity
    normalized_scores = [
        normalize_similarity(score)
        for score in scores
    ]

    results['similarity'] = normalized_scores

    # Add label
    results['match_label'] = [
        get_match_label(score)
        for score in normalized_scores
    ]

    return results.to_dict(orient='records')

# ──────────────────────────────────────────────────────────────────────────────
# CUISINE RECOMMENDATIONS
# ──────────────────────────────────────────────────────────────────────────────

def get_recommendations_by_cuisine(cuisine, top_n=10):

    filtered = df[
        df['cuisine'].str.lower() == cuisine.lower()
    ]

    if filtered.empty:

        filtered = df[
            df['cuisine'].str.lower().str.contains(cuisine.lower(), na=False)
        ]

    results = filtered.sort_values(
        'rating',
        ascending=False
    ).head(top_n)

    return results.to_dict(orient='records')

# ──────────────────────────────────────────────────────────────────────────────
# CATEGORY RECOMMENDATIONS
# ──────────────────────────────────────────────────────────────────────────────

def get_recommendations_by_category(category, top_n=10):

    filtered = df[
        df['category'].str.lower() == category.lower()
    ]

    if filtered.empty:

        filtered = df[
            df['category'].str.lower().str.contains(category.lower(), na=False)
        ]

    results = filtered.sort_values(
        'rating',
        ascending=False
    ).head(top_n)

    return results.to_dict(orient='records')

# ──────────────────────────────────────────────────────────────────────────────
# TOP RATED
# ──────────────────────────────────────────────────────────────────────────────

def get_top_rated(top_n=8):

    results = df.sort_values(
        'rating',
        ascending=False
    ).head(top_n)

    return results.to_dict(orient='records')

# ──────────────────────────────────────────────────────────────────────────────
# GET ALL FOODS
# ──────────────────────────────────────────────────────────────────────────────

def get_all_foods():

    return df.to_dict(orient='records')

# ──────────────────────────────────────────────────────────────────────────────
# GET CUISINES
# ──────────────────────────────────────────────────────────────────────────────

def get_cuisines():

    return sorted(
        df['cuisine'].unique().tolist()
    )

# ──────────────────────────────────────────────────────────────────────────────
# GET CATEGORIES
# ──────────────────────────────────────────────────────────────────────────────

def get_categories():

    return sorted(
        df['category'].unique().tolist()
    )

# ──────────────────────────────────────────────────────────────────────────────
# SEARCH FOODS
# ──────────────────────────────────────────────────────────────────────────────

def search_foods(query):

    query = query.strip().lower()

    if not query:
        return []

    mask = (

        df['name'].str.lower().str.contains(query, na=False) |

        df['cuisine'].str.lower().str.contains(query, na=False) |

        df['category'].str.lower().str.contains(query, na=False) |

        df['description'].str.lower().str.contains(query, na=False) |

        df['restaurant'].str.lower().str.contains(query, na=False)

    )

    results = df[mask].sort_values(
        'rating',
        ascending=False
    )

    return results.to_dict(orient='records')