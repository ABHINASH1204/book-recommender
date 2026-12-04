# Book Recommendation website.  Run with:  python -m streamlit run app.py
import html
import os
import pickle

import pandas as pd
import streamlit as st

st.set_page_config(page_title="BookWise – Book Recommender", page_icon="📚", layout="wide")

# ---------- Colour theme: change this one word to "ocean", "emerald", "sunset", "rose" or "purple" ----------
THEME = "ocean"
THEMES = {
    #           main colour  second colour  dark hero start  light text colour  glow (r,g,b)
    "ocean":   ("#06B6D4", "#3B82F6", "#0c2340", "#A5F3FC", "6,182,212"),
    "emerald": ("#10B981", "#14B8A6", "#052e2b", "#A7F3D0", "16,185,129"),
    "sunset":  ("#F97316", "#EC4899", "#3b1220", "#FED7AA", "249,115,22"),
    "rose":    ("#F43F5E", "#FB7185", "#3b0d1a", "#FECDD3", "244,63,94"),
    "purple":  ("#6366F1", "#A855F7", "#1e1b4b", "#D8B4FE", "168,85,247"),
}
A1, A2, HERO, LIGHT, GLOW = THEMES[THEME]

# ---------- Style ----------
st.markdown(("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@700&display=swap');
:root { --bg:#0E1322; --panel:#121933; --card:#182038; --line:#26304D; --text:#E7E9F3; --muted:#9AA3BF;
        --a1:__A1__; --a2:__A2__; }
html, body, [class*="css"], .stMarkdown, .stText { font-family: 'Inter', sans-serif; }

/* page, header and sidebar */
.stApp { background: var(--bg); color: var(--text); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background: var(--panel); border-right: 1px solid var(--line); }
[data-testid="stSidebar"] * { color: var(--text); }
.stApp p, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3 { color: var(--text); }
.block-container { padding-top: 2rem; max-width: 1300px; }
#MainMenu, footer { visibility: hidden; }

/* hero */
.hero { background: linear-gradient(135deg, __HERO__ 0%, __A2__ 60%, __A1__ 100%);
  border-radius: 24px; padding: 42px 48px; margin-bottom: 28px; border: 1px solid rgba(255,255,255,.08);
  box-shadow: 0 25px 50px -20px rgba(__GLOW__, .45); }
.hero h1 { font-family: 'Playfair Display', serif; font-size: 46px; margin: 0 0 8px; color: #fff !important; }
.hero p { font-size: 18px; opacity: .9; margin: 0; color: #fff !important; }
.hero .pill { display: inline-block; background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.25);
  padding: 6px 14px; border-radius: 999px; font-size: 13px; margin-top: 18px; margin-right: 8px; color: #fff !important; }

/* tabs */
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: var(--panel); padding: 6px; border-radius: 14px; border: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { border-radius: 10px; padding: 10px 20px; background: transparent; }
.stTabs [data-baseweb="tab"] p { color: var(--muted) !important; font-weight: 600; }
.stTabs [aria-selected="true"] { background: linear-gradient(135deg, var(--a1), var(--a2)) !important; }
.stTabs [aria-selected="true"] p { color: #fff !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* inputs and buttons */
[data-baseweb="select"] > div { background: var(--card) !important; border: 1px solid var(--line) !important; border-radius: 12px !important; }
[data-baseweb="select"] * { color: var(--text) !important; }
.stButton > button { background: linear-gradient(135deg, var(--a1), var(--a2)); color: #fff; border: none;
  border-radius: 12px; padding: 10px 26px; font-weight: 600; white-space: nowrap; transition: transform .15s, box-shadow .15s; }
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 10px 22px -8px rgba(__GLOW__,.7); color: #fff; }
.stButton > button p { color: #fff !important; }
.stSlider [role="slider"] { background: var(--a2) !important; box-shadow: 0 0 0 4px rgba(__GLOW__,.25) !important; }
.stSlider [data-testid="stThumbValue"], .stSlider [data-testid="stSliderThumbValue"] { color: __LIGHT__ !important; }

/* book cards */
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 22px; margin-top: 18px; }
.card { background: var(--card); border-radius: 18px; overflow: hidden; border: 1px solid var(--line);
  transition: transform .2s, box-shadow .2s, border-color .2s; }
.card:hover { transform: translateY(-6px); border-color: var(--a2); box-shadow: 0 18px 34px -12px rgba(__GLOW__,.45); }
.cover { position: relative; height: 230px; background: linear-gradient(160deg, #1c2747, #182038);
  display: flex; align-items: center; justify-content: center; }
.cover .ph { font-size: 54px; opacity: .55; }
.cover img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.rank { position: absolute; top: 10px; left: 10px; background: linear-gradient(135deg, var(--a1), var(--a2));
  color: #fff !important; font-size: 12px; font-weight: 700; padding: 4px 9px; border-radius: 8px; z-index: 2; }
.body { padding: 14px 14px 16px; }
.title { font-weight: 700; font-size: 14.5px; color: #F3F4FA; line-height: 1.3;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; min-height: 38px; }
.author { color: var(--muted); font-size: 13px; margin-top: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.badge { display: inline-block; margin-top: 10px; background: rgba(__GLOW__,.16); color: __LIGHT__ !important;
  font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 999px; }

/* headings and sidebar stats */
.section-title { font-size: 22px; font-weight: 700; color: #fff; margin: 14px 0 2px; }
.section-sub { color: var(--muted); margin-bottom: 8px; }
.stat { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 14px 16px; margin-bottom: 10px; }
.stat .v { font-size: 24px; font-weight: 700; background: linear-gradient(135deg, __LIGHT__, __A1__);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.stat .l { font-size: 13px; color: var(--muted) !important; }
</style>
""").replace("__A1__", A1).replace("__A2__", A2).replace("__HERO__", HERO)
   .replace("__LIGHT__", LIGHT).replace("__GLOW__", GLOW), unsafe_allow_html=True)


# ---------- Load model ----------
@st.cache_resource
def load():
    model = pickle.load(open("models/recommender.pkl", "rb"))
    if os.path.exists("models/books_info.csv"):
        info = pd.read_csv("models/books_info.csv")
    else:   # fall back to the cleaned books file from the EDA
        info = pd.read_csv("clean/books_clean.csv")[["Book-Title", "Book-Author", "Image-URL", "Weighted-Rating"]]
    info = info.drop_duplicates("Book-Title").set_index("Book-Title")
    return model, info


model, info = load()
pred = pd.DataFrame(model["predictions"], index=model["users"], columns=model["books"])
sim = model["book_similarity"]


# ---------- Helpers ----------
def book_grid(titles, scores, label, fmt="{:.1f}"):
    cards = []
    for n, (title, score) in enumerate(zip(titles, scores), start=1):
        author = info["Book-Author"].get(title, "")
        url = info["Image-URL"].get(title, "")
        img = ""
        if isinstance(url, str) and url.startswith("http"):
            img = f'<img src="{html.escape(url.replace("http://", "https://"))}" alt="" loading="lazy">'
        cards.append(f"""
        <div class="card">
          <div class="cover"><span class="rank">#{n}</span><span class="ph">📖</span>{img}</div>
          <div class="body">
            <div class="title">{html.escape(str(title))}</div>
            <div class="author">{html.escape(str(author) if pd.notna(author) else "")}</div>
            <span class="badge">{label} · {fmt.format(score)}</span>
          </div>
        </div>""")
    # strip indentation so Markdown doesn't turn the HTML into a code block
    grid = "".join(line.strip() for card in cards for line in card.splitlines())
    st.markdown(f'<div class="grid">{grid}</div>', unsafe_allow_html=True)


def heading(title, sub):
    st.markdown(f'<div class="section-title">{title}</div><div class="section-sub">{sub}</div>', unsafe_allow_html=True)


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### 📊 About the model")
    for value, label in [(model["best_model"], "Best model"),
                         (f"{pred.shape[0]:,}", "Users"),
                         (f"{pred.shape[1]:,}", "Books")]:
        st.markdown(f'<div class="stat"><div class="v">{value}</div><div class="l">{label}</div></div>', unsafe_allow_html=True)
    n_books = st.slider("Books to show", 5, 20, 10)
    st.caption("Built on the Book-Crossing dataset · P726")


# ---------- Header ----------
st.markdown(f"""
<div class="hero">
  <h1>📚 BookWise</h1>
  <p>Personalised book recommendations powered by collaborative filtering.</p>
  <span class="pill">🤖 Model: {html.escape(str(model["best_model"]))}</span>
  <span class="pill">👥 {pred.shape[0]:,} readers</span>
  <span class="pill">📖 {pred.shape[1]:,} books</span>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["✨  For you", "🔍  Similar books", "🔥  Trending"])

with tab1:
    heading("Recommendations for a reader", "Pick a user ID to see the books our model thinks they'll love.")
    c1, c2 = st.columns([3, 1.2])
    user = c1.selectbox("Reader ID", list(pred.index), label_visibility="collapsed")
    if c2.button("Recommend ✨", use_container_width=True):
        scores = pred.loc[user]
        if "rated" in model:   # don't recommend books the user already rated
            scores = scores[~model["rated"][list(pred.index).index(user)]]
        scores = scores.clip(1, 10).sort_values(ascending=False).head(n_books)
        book_grid(scores.index, scores.values, "Predicted ★")

with tab2:
    heading("Readers who liked this also liked…", "Choose a book you enjoyed to find similar ones.")
    c1, c2 = st.columns([3, 1.2])
    book = c1.selectbox("Book", sorted(sim.columns), label_visibility="collapsed")
    if c2.button("Find similar 🔍", use_container_width=True):
        scores = sim[book].drop(book).sort_values(ascending=False).head(n_books)
        book_grid(scores.index, scores.values, "Match", fmt="{:.0%}")

with tab3:
    heading("Top rated books", "Shown to new readers who haven't rated anything yet.")
    top = info["Weighted-Rating"].dropna().sort_values(ascending=False).head(n_books)
    book_grid(top.index, top.values, "Rating ★")
