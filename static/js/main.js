// ── Helpers ──────────────────────────────────────────────────────────────────

const loader        = document.getElementById('loader');
const toast         = document.getElementById('toast');
const mainGrid      = document.getElementById('mainGrid');
const recommendGrid = document.getElementById('recommendGrid');
const recommendSec  = document.getElementById('recommendSection');
const topPicksSec   = document.getElementById('topPicksSection');
const recommendTitle= document.getElementById('recommendTitle');

function showLoader()  { loader.classList.add('show'); }
function hideLoader()  { loader.classList.remove('show'); }

function showToast(msg, duration = 2800) {
  toast.textContent = msg;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), duration);
}

// ── Build a food card HTML ─────────────────────────────────────────────────

function buildCard(food, showSimilarity = false) {
  const vegClass   = food.veg ? 'veg' : 'nonveg';
  const bestseller = food.rating >= 4.5
    ? `<div class="card-tag">⭐ Bestseller</div>` : '';
  const simBadge   = (showSimilarity && food.similarity)
    ? `<div class="card-similarity">${food.similarity}% match</div>` : '';

  return `
  <div class="food-card" onclick="getRecommendations('${food.name.replace(/'/g,"\\'")}')">
    <div class="card-img-wrap">
      ${window.getImgTag(food)}
      <div class="card-badge ${vegClass}"><span></span></div>
      ${bestseller}
      ${simBadge}
    </div>
    <div class="card-body">
      <h3 class="card-title">${food.name}</h3>
      <p class="card-cuisine">${food.cuisine} · ${food.category}</p>
      <p class="card-desc">${food.description}</p>
      <div class="card-footer">
        <div class="card-rating">⭐ ${food.rating}</div>
        <div class="card-price">₹${food.price}</div>
      </div>
      <div class="card-restaurant">🏪 ${food.restaurant}</div>
      <button class="card-btn"
        onclick="event.stopPropagation(); getRecommendations('${food.name.replace(/'/g,"\\'")}')">
        Similar Dishes ›
      </button>
    </div>
  </div>`;
}

// ── Get AI recommendations ─────────────────────────────────────────────────

async function getRecommendations(foodName) {
  showLoader();
  try {
    const res  = await fetch('/api/recommend', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ food_name: foodName })
    });
    const data = await res.json();

    if (data.error) { showToast('⚠️ ' + data.error); return; }

    if (!data.recommendations || data.recommendations.length === 0) {
      showToast('😕 No similar dishes found for "' + foodName + '"');
      return;
    }

    recommendTitle.textContent = `Because you liked "${foodName}"`;
    recommendGrid.innerHTML = data.recommendations.map(f => buildCard(f, true)).join('');

    topPicksSec.style.display  = 'none';
    recommendSec.style.display = 'block';
    recommendSec.scrollIntoView({ behavior: 'smooth', block: 'start' });

  } catch (err) {
    showToast('❌ Something went wrong. Please try again.');
    console.error(err);
  } finally {
    hideLoader();
  }
}

// ── Back to top picks ──────────────────────────────────────────────────────

function showTopPicks() {
  recommendSec.style.display = 'none';
  topPicksSec.style.display  = 'block';
  topPicksSec.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── Search ─────────────────────────────────────────────────────────────────

async function performSearch(query) {
  if (!query.trim()) return;
  showLoader();
  try {
    const res  = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
    const data = await res.json();

    if (!data.results || data.results.length === 0) {
      showToast(`😕 No results found for "${query}"`);
      hideLoader(); return;
    }

    recommendTitle.textContent = `Search results for "${query}"`;
    recommendGrid.innerHTML    = data.results.map(f => buildCard(f)).join('');
    topPicksSec.style.display  = 'none';
    recommendSec.style.display = 'block';
    recommendSec.scrollIntoView({ behavior: 'smooth', block: 'start' });

  } catch (err) {
    showToast('❌ Search failed. Please try again.');
  } finally {
    hideLoader();
  }
}

// ── Filter by Cuisine ──────────────────────────────────────────────────────

async function filterByCuisine(cuisine) {
  showLoader();
  try {
    const res  = await fetch(`/api/cuisine/${encodeURIComponent(cuisine)}`);
    const data = await res.json();

    if (!data.results || data.results.length === 0) {
      showToast(`😕 No dishes found for "${cuisine}"`);
      hideLoader(); return;
    }

    recommendTitle.textContent = `🍽️ ${cuisine} Cuisine`;
    recommendGrid.innerHTML    = data.results.map(f => buildCard(f)).join('');
    topPicksSec.style.display  = 'none';
    recommendSec.style.display = 'block';
    recommendSec.scrollIntoView({ behavior: 'smooth', block: 'start' });

  } catch (err) {
    showToast('❌ Filter failed.');
  } finally {
    hideLoader();
  }
}

// ── Event Listeners ────────────────────────────────────────────────────────

// Hero search
document.getElementById('heroSearchBtn').addEventListener('click', () => {
  performSearch(document.getElementById('heroSearch').value);
});
document.getElementById('heroSearch').addEventListener('keydown', e => {
  if (e.key === 'Enter') performSearch(e.target.value);
});

// Nav search
document.getElementById('navSearchBtn').addEventListener('click', () => {
  performSearch(document.getElementById('navSearch').value);
});
document.getElementById('navSearch').addEventListener('keydown', e => {
  if (e.key === 'Enter') performSearch(e.target.value);
});

// Quick chips
document.querySelectorAll('.chip').forEach(chip => {
  chip.addEventListener('click', () => performSearch(chip.dataset.query));
});

// Category cards
document.querySelectorAll('.cat-card').forEach(card => {
  card.addEventListener('click', () => {
    document.querySelectorAll('.cat-card').forEach(c => c.classList.remove('active'));
    card.classList.add('active');

    if (card.dataset.filter === 'all') {
      showTopPicks();
    } else if (card.dataset.filter === 'cuisine') {
      filterByCuisine(card.dataset.value);
    }
  });
});
// FAVORITE BASED RECOMMENDATIONS

async function loadFavoriteRecommendations() {

  const favorites =
    JSON.parse(localStorage.getItem('favorites')) || [];

  if (!favorites.length)
    return;

  const section =
    document.getElementById(
      'favoriteRecommendSection'
    );

  const grid =
    document.getElementById(
      'favoriteRecommendGrid'
    );

  section.style.display = 'block';

  let allRecommendations = [];

  for (const fav of favorites.slice(0,2)) {

    try {

      const res = await fetch('/api/recommend', {

        method: 'POST',

        headers: {
          'Content-Type': 'application/json'
        },

        body: JSON.stringify({
          food_name: fav
        })
      });

      const data = await res.json();

      if (data.recommendations) {

        allRecommendations.push(
          ...data.recommendations.slice(0,4)
        );
      }

    } catch(err) {

      console.error(err);
    }
  }

  // REMOVE DUPLICATES

  const unique = [];

  const names = new Set();

  allRecommendations.forEach(food => {

    if (!names.has(food.name)) {

      names.add(food.name);

      unique.push(food);
    }
  });

  grid.innerHTML =
    unique.slice(0,8)
    .map(food => buildCard(food,true))
    .join('');
}

// LOAD WHEN PAGE STARTS

document.addEventListener('DOMContentLoaded', () => {

  loadFavoriteRecommendations();

});

function toggleAiAssistant() {
  const box = document.getElementById('aiChatBox');
  box.style.display = box.style.display === 'block' ? 'none' : 'block';
}

async function sendAiMessage() {
  const input = document.getElementById('aiInput');
  const message = input.value.trim();
  if (!message) return;

  const messages = document.getElementById('aiMessages');
  messages.innerHTML += `<div class="ai-message user">${message}</div>`;
  input.value = '';

  try {
    const res = await fetch('/api/ai-assistant', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });

    const data = await res.json();
    messages.innerHTML += `<div class="ai-message bot">${data.reply}</div>`;
    messages.scrollTop = messages.scrollHeight;
  } catch (err) {
    messages.innerHTML += `<div class="ai-message bot">❌ AI assistant is unavailable right now.</div>`;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  const aiInput = document.getElementById('aiInput');
  if (aiInput) {
    aiInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') sendAiMessage();
    });
  }
});
