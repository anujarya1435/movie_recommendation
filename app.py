import html
import os

import requests
import streamlit as st

# =============================
# CONFIG
# =============================
# Set API_BASE=http://127.0.0.1:8000 to use a local backend
API_BASE = os.getenv("API_BASE", "https://movie-rec-466x.onrender.com")
TMDB_IMG = "https://image.tmdb.org/t/p/w500"
CATEGORIES = {
    "trending": "Trending",
    "popular": "Popular",
    "top_rated": "Top rated",
    "now_playing": "Now playing",
    "upcoming": "Upcoming",
}

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

# =============================
# STYLES
# =============================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Figtree:wght@400;500;600&display=swap');
:root { --bg:#17121f; --panel:#221b2e; --text:#f4eff8; --muted:#aa9fb8; --amber:#ffb627; }

.stApp { background: radial-gradient(1200px 500px at 50% -10%, #3a2350 0%, var(--bg) 70%); color: var(--text); }
header[data-testid="stHeader"] { background: transparent; }
section[data-testid="stSidebar"] { background: var(--panel); }
.block-container { max-width: 1400px; padding: 3.5rem clamp(.8rem, 3vw, 2.5rem) 3rem; }
.stApp p, .stApp label, .stApp input, .stApp button { font-family: 'Figtree', sans-serif; }
.stApp h1, .stApp h2, .stApp h3 { font-family: 'Bricolage Grotesque', sans-serif; color: var(--text); }
.stApp h1 { font-size: clamp(2rem, 6vw, 3.6rem); letter-spacing: -.02em; }
.muted { color: var(--muted); }

/* Fluid poster grid: column count follows screen width */
[class*="st-key-grid_"] [data-testid="stHorizontalBlock"] {
  display: grid; gap: 1.4rem 1rem;
  grid-template-columns: repeat(auto-fill, minmax(min(var(--card), 42vw), 1fr));
}
[class*="st-key-grid_"] [data-testid="stColumn"] {
  width: 100% !important; min-width: 0 !important;
  animation: rise .5s cubic-bezier(.2,.8,.2,1) both;
}
[class*="st-key-grid_"] [data-testid="stColumn"]:nth-child(2) { animation-delay: .05s; }
[class*="st-key-grid_"] [data-testid="stColumn"]:nth-child(3) { animation-delay: .1s; }
[class*="st-key-grid_"] [data-testid="stColumn"]:nth-child(4) { animation-delay: .15s; }
[class*="st-key-grid_"] [data-testid="stColumn"]:nth-child(5) { animation-delay: .2s; }
[class*="st-key-grid_"] [data-testid="stColumn"]:nth-child(n+6) { animation-delay: .25s; }

[class*="st-key-grid_"] img, .no-poster {
  aspect-ratio: 2/3; width: 100%; object-fit: cover; border-radius: 12px;
  transition: transform .3s ease, box-shadow .3s ease;
}
[class*="st-key-grid_"] [data-testid="stColumn"]:hover img {
  transform: translateY(-6px) scale(1.02);
  box-shadow: 0 16px 32px rgba(0,0,0,.55), 0 0 0 2px var(--amber);
}
.no-poster { display:flex; align-items:center; justify-content:center; background: var(--panel); color: var(--muted); }
.movie-title { font-weight: 600; font-size: .92rem; line-height: 1.2rem; height: 2.4rem; overflow: hidden; }

.stButton button {
  width: 100%; border-radius: 999px; background: transparent; color: var(--text);
  border: 1px solid #54456b; transition: background .2s, color .2s, transform .1s;
}
.stButton button:hover { background: var(--amber); border-color: var(--amber); color: #1d1405; }
.stButton button:active { transform: scale(.96); }
.stButton button:focus-visible { outline: 2px solid var(--amber); outline-offset: 2px; }

/* Details page */
.hero {
  display: grid; grid-template-columns: minmax(180px, 300px) 1fr; gap: clamp(1rem, 3vw, 2.5rem);
  padding: clamp(1rem, 4vw, 2.5rem); border-radius: 20px; background-size: cover; background-position: center;
  animation: fade .6s ease both;
}
.hero img { width: 100%; border-radius: 14px; box-shadow: 0 20px 40px rgba(0,0,0,.6); animation: rise .6s ease both; }
.hero .info { align-self: end; }
.chip { display:inline-block; padding: .2rem .8rem; margin: 0 .4rem .4rem 0; border-radius: 999px; border: 1px solid var(--amber); font-size: .85rem; }

@media (max-width: 640px) {
  .hero { grid-template-columns: 1fr; }
  .hero img { max-width: 220px; margin: 0 auto; }
}
@keyframes rise { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
@keyframes fade { from { opacity: 0; } to { opacity: 1; } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
""",
    unsafe_allow_html=True,
)

# =============================
# STATE + ROUTING
# =============================
st.session_state.setdefault("view", "home")
st.session_state.setdefault("selected_tmdb_id", None)

qp_view = st.query_params.get("view")
qp_id = st.query_params.get("id")
if qp_view in ("home", "details"):
    st.session_state.view = qp_view
if qp_id:
    try:
        st.session_state.selected_tmdb_id = int(qp_id)
        st.session_state.view = "details"
    except ValueError:
        pass


def goto_home():
    st.session_state.view = "home"
    st.query_params.clear()
    st.query_params["view"] = "home"
    st.rerun()


def goto_details(tmdb_id: int):
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = int(tmdb_id)
    st.query_params["view"] = "details"
    st.query_params["id"] = str(int(tmdb_id))
    st.rerun()


# =============================
# API HELPERS
# =============================
@st.cache_data(ttl=30, show_spinner="Loading movies...")
def api_get_json(path: str, params: dict | None = None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=25)
        if r.status_code >= 400:
            return None, f"HTTP {r.status_code}: {r.text[:300]}"
        return r.json(), None
    except Exception as e:
        return None, f"Request failed: {e}"


def poster_grid(cards, key_prefix="grid"):
    if not cards:
        st.info("No movies to show.")
        return

    # One container of columns; CSS wraps them to fit the screen
    with st.container(key=f"grid_{key_prefix}"):
        for idx, (col, m) in enumerate(zip(st.columns(len(cards)), cards)):
            tmdb_id = m.get("tmdb_id")
            title = m.get("title") or "Untitled"
            with col:
                if m.get("poster_url"):
                    st.image(m["poster_url"], use_container_width=True)
                else:
                    st.markdown("<div class='no-poster'>No poster</div>", unsafe_allow_html=True)
                st.markdown(
                    f"<div class='movie-title'>{html.escape(title)}</div>",
                    unsafe_allow_html=True,
                )
                if st.button("View details", key=f"{key_prefix}_{idx}_{tmdb_id}") and tmdb_id:
                    goto_details(tmdb_id)


def to_cards_from_tfidf_items(tfidf_items):
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb") or {}
        if tmdb.get("tmdb_id"):
            cards.append(
                {
                    "tmdb_id": tmdb["tmdb_id"],
                    "title": tmdb.get("title") or x.get("title") or "Untitled",
                    "poster_url": tmdb.get("poster_url"),
                }
            )
    return cards


def parse_tmdb_search_to_cards(data, keyword: str, limit: int = 24):
    """Handles raw TMDB ({"results": [...]}) and plain list responses."""
    if isinstance(data, dict) and "results" in data:
        raw = data.get("results") or []
    elif isinstance(data, list):
        raw = data
    else:
        return [], []

    items = []
    for m in raw:
        tmdb_id = m.get("tmdb_id") or m.get("id")
        title = (m.get("title") or "").strip()
        if not title or not tmdb_id:
            continue
        poster = m.get("poster_url")
        if not poster and m.get("poster_path"):
            poster = f"{TMDB_IMG}{m['poster_path']}"
        items.append(
            {
                "tmdb_id": int(tmdb_id),
                "title": title,
                "poster_url": poster,
                "release_date": m.get("release_date") or "",
            }
        )

    keyword_l = keyword.strip().lower()
    final = [x for x in items if keyword_l in x["title"].lower()] or items

    suggestions = []
    for x in final[:10]:
        year = x["release_date"][:4]
        label = f"{x['title']} ({year})" if year else x["title"]
        suggestions.append((label, x["tmdb_id"]))

    return suggestions, final[:limit]


# =============================
# SIDEBAR
# =============================
with st.sidebar:
    st.markdown("## 🎬 Menu")
    if st.button("Home"):
        goto_home()
    home_category = st.selectbox("Home category", list(CATEGORIES), format_func=CATEGORIES.get)
    card_size = st.slider("Poster size", 120, 260, 170, step=10)

st.markdown(f"<style>:root {{ --card: {card_size}px; }}</style>", unsafe_allow_html=True)

# =============================
# HOME
# =============================
if st.session_state.view == "home":
    st.title("What are we watching?")
    typed = st.text_input(
        "Search by movie title", placeholder="Try avenger, batman, love..."
    ).strip()

    if typed:
        if len(typed) < 2:
            st.caption("Type at least 2 characters for suggestions.")
            st.stop()

        data, err = api_get_json("/tmdb/search", params={"query": typed})
        if err or data is None:
            st.error(f"Search failed: {err}")
            st.stop()

        suggestions, cards = parse_tmdb_search_to_cards(data, typed)
        if suggestions:
            label_to_id = dict(suggestions)
            selected = st.selectbox(
                "Suggestions", list(label_to_id), index=None, placeholder="Select a movie"
            )
            if selected:
                goto_details(label_to_id[selected])
            st.markdown("### Results")
            poster_grid(cards, key_prefix="search")
        else:
            st.info("No movies found. Try another keyword.")
    else:
        st.markdown(f"### {CATEGORIES[home_category]}")
        home_cards, err = api_get_json("/home", params={"category": home_category, "limit": 24})
        if err or not home_cards:
            st.error(f"Home feed failed: {err or 'Unknown error'}")
            st.stop()
        poster_grid(home_cards, key_prefix="home")

# =============================
# DETAILS
# =============================
elif st.session_state.view == "details":
    if st.button("Back to home"):
        goto_home()

    tmdb_id = st.session_state.selected_tmdb_id
    if not tmdb_id:
        st.warning("No movie selected.")
        st.stop()

    data, err = api_get_json(f"/movie/id/{tmdb_id}")
    if err or not data:
        st.error(f"Could not load details: {err or 'Unknown error'}")
        st.stop()

    esc = html.escape
    title = (data.get("title") or "").strip()
    shade = "linear-gradient(90deg, rgba(23,18,31,.95), rgba(23,18,31,.65))"
    backdrop = data.get("backdrop_url")
    bg = f"{shade}, url('{esc(backdrop)}')" if backdrop else shade
    poster = data.get("poster_url")
    poster_html = f"<img src='{esc(poster)}' alt=''>" if poster else "<div class='no-poster'>No poster</div>"
    chips = "".join(f"<span class='chip'>{esc(g['name'])}</span>" for g in data.get("genres") or [])

    # Kept on unindented lines so Markdown doesn't treat it as a code block
    st.markdown(
        f'<div class="hero" style="background-image: {bg};">'
        f"<div>{poster_html}</div>"
        f"<div class='info'><h2>{esc(title)}</h2>"
        f"<p class='muted'>Released {esc(data.get('release_date') or 'date unknown')}</p>"
        f"<div>{chips}</div>"
        f"<p>{esc(data.get('overview') or 'No overview available.')}</p></div></div>",
        unsafe_allow_html=True,
    )

    if not title:
        st.warning("No title available to compute recommendations.")
        st.stop()

    bundle, err2 = api_get_json(
        "/movie/search", params={"query": title, "tfidf_top_n": 12, "genre_limit": 12}
    )
    if not err2 and bundle:
        st.markdown("### Similar movies")
        poster_grid(to_cards_from_tfidf_items(bundle.get("tfidf_recommendations")), key_prefix="tfidf")
        st.markdown("### More in this genre")
        poster_grid(bundle.get("genre_recommendations", []), key_prefix="genre")
    else:
        genre_only, err3 = api_get_json("/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18})
        if not err3 and genre_only:
            st.markdown("### More in this genre")
            poster_grid(genre_only, key_prefix="fallback")
        else:
            st.warning("No recommendations available right now.")
