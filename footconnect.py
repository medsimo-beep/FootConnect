"""
FootConnect - connects footballers with scouts, teams and managers.

Setup:   pip install streamlit
Run:     streamlit run footconnect.py
Data is saved in data.json, uploaded videos in the uploads/ folder.
"""
import copy
import json
import uuid
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="FootConnect", page_icon="⚽", layout="wide")

DATA_FILE = Path("data.json")
UPLOADS = Path("uploads")
UPLOADS.mkdir(exist_ok=True)
POSITIONS = ["Goalkeeper", "Defender", "Midfielder", "Winger", "Striker"]
ROLES = ["Player", "Scout", "Team", "Manager"]
CONNECT_LABEL = {"Player": "Connect", "Scout": "Shortlist", "Team": "Contact", "Manager": "Connect"}

SEED = {
    "players": [
        {"id": "p1", "name": "Youssef El Amrani", "pos": "Striker", "age": 19, "club": "Free agent", "city": "Casablanca", "goals": 21, "assists": 6, "matches": 28},
        {"id": "p2", "name": "Lucas Ferreira", "pos": "Winger", "age": 21, "club": "Santos Youth", "city": "Santos", "goals": 11, "assists": 17, "matches": 30},
        {"id": "p3", "name": "Amara Diallo", "pos": "Midfielder", "age": 20, "club": "AS Dakar", "city": "Dakar", "goals": 5, "assists": 12, "matches": 32},
        {"id": "p4", "name": "Tom Keller", "pos": "Goalkeeper", "age": 23, "club": "FC Linden", "city": "Leipzig", "goals": 0, "assists": 0, "matches": 26},
        {"id": "p5", "name": "Sami Haddad", "pos": "Defender", "age": 22, "club": "Free agent", "city": "Rabat", "goals": 3, "assists": 2, "matches": 29},
        {"id": "p6", "name": "Diego Morales", "pos": "Striker", "age": 18, "club": "Atlético Norte", "city": "Monterrey", "goals": 17, "assists": 4, "matches": 24},
    ],
    "clips": [
        {"id": "c1", "author": "Youssef El Amrani", "pos": "Striker", "title": "Hat trick against the league leaders", "views": 1840, "likes": 212},
        {"id": "c2", "author": "Lucas Ferreira", "pos": "Winger", "title": "Five dribbles, one assist", "views": 3120, "likes": 480},
        {"id": "c3", "author": "Tom Keller", "pos": "Goalkeeper", "title": "Penalty save in the 89th minute", "views": 2260, "likes": 305},
        {"id": "c4", "author": "Amara Diallo", "pos": "Midfielder", "title": "Full match: passing and pressing map", "views": 980, "likes": 96},
        {"id": "c5", "author": "Diego Morales", "pos": "Striker", "title": "Header from a corner, my 17th goal", "views": 1410, "likes": 177},
    ],
    "teams": [
        {"id": "t1", "name": "FC Atlas Rabat", "kind": "Team", "city": "Rabat", "level": "Division 2", "looking": ["Striker", "Defender"]},
        {"id": "t2", "name": "Nordvik IF", "kind": "Team", "city": "Oslo", "level": "Division 3", "looking": ["Goalkeeper", "Midfielder"]},
        {"id": "t3", "name": "Marta Silva", "kind": "Scout", "city": "Lisbon", "level": "Covers Portugal and Brazil", "looking": ["Winger", "Striker"]},
        {"id": "t4", "name": "Kofi Mensah", "kind": "Scout", "city": "Accra", "level": "West Africa, ages 16 to 21", "looking": ["Defender", "Midfielder"]},
    ],
    "managers": [
        {"id": "m1", "name": "Karim Bensaid", "style": "High press, 4-3-3", "exp": 12, "avail": True, "city": "Casablanca"},
        {"id": "m2", "name": "Elena Rossi", "style": "Possession, 3-5-2", "exp": 8, "avail": True, "city": "Milan"},
        {"id": "m3", "name": "Jonas Berg", "style": "Counter-attack, 4-4-2", "exp": 15, "avail": False, "city": "Gothenburg"},
    ],
    "connected": [],
    "liked": [],
}


# ---------- data ----------
def load():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return copy.deepcopy(SEED)


def save():
    DATA_FILE.write_text(json.dumps(st.session_state.data, indent=2, ensure_ascii=False), encoding="utf-8")


def toggle(list_name, key):
    items = st.session_state.data[list_name]
    items.remove(key) if key in items else items.append(key)
    save()
    st.rerun()


if "data" not in st.session_state:
    st.session_state.data = load()
data = st.session_state.data


# ---------- style ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Public+Sans:wght@400;500;600&display=swap');
:root{--pitch:#0D3B2A;--turf:#145239;--chalk:#F4F7F2;--dim:#B9C9BF;--card:#FFD23F}
.stApp{background:var(--pitch);color:var(--chalk);font-family:'Public Sans',sans-serif}
header[data-testid="stHeader"]{background:transparent}
h1,h2,h3{font-family:'Barlow Condensed',sans-serif!important;font-weight:800!important;color:var(--chalk)!important}
.hero h1{font-size:clamp(44px,7vw,84px);line-height:.95;margin:10px 0 8px}
.hero p{color:var(--dim);font-size:18px;max-width:560px}
.logo{font-family:'Barlow Condensed';font-weight:800;font-size:30px}
.logo span{color:var(--card)}
[data-testid="stVerticalBlockBorderWrapper"]{background:var(--turf);border:1px solid rgba(244,247,242,.1)!important;border-radius:16px}
.stButton>button,.stFormSubmitButton>button,.stLinkButton>a{background:transparent;color:var(--card);border:1.5px solid var(--card);border-radius:8px;font-weight:600}
.stButton>button:hover,.stFormSubmitButton>button:hover,.stLinkButton>a:hover{background:var(--card);color:#0A2218;border-color:var(--card)}
.stTabs [data-baseweb="tab"]{font-family:'Barlow Condensed';font-size:22px;font-weight:700;color:var(--dim)}
.stTabs [aria-selected="true"]{color:var(--chalk)}
.stTabs [data-baseweb="tab-highlight"]{background:var(--card)}
.chip{display:inline-block;background:rgba(244,247,242,.1);border-radius:6px;padding:2px 9px;margin:0 6px 6px 0;font-size:13px}
.chip.hot{background:var(--card);color:#0A2218;font-weight:600}
.meta{color:var(--dim);font-size:14px}
.stat b{font-family:'Barlow Condensed';font-size:40px;display:block;line-height:1}
.stat span{color:var(--dim);font-size:14px}
label,.stMarkdown p{color:var(--chalk)}
</style>
""",
    unsafe_allow_html=True,
)


# ---------- header ----------
top_l, top_r = st.columns([3, 1])
top_l.markdown('<div class="logo">⚽ Foot<span>Connect</span></div>', unsafe_allow_html=True)
role = top_r.selectbox("I am a", ROLES, label_visibility="collapsed", format_func=lambda r: f"I am a {r.lower()}")

st.markdown(
    '<div class="hero"><h1>Get seen by the people who sign players.</h1>'
    "<p>Post your best clips, find scouts and teams, and let clubs find the manager they need.</p></div>",
    unsafe_allow_html=True,
)
s1, s2, s3, _ = st.columns([1, 1, 1, 3])
for col, num, label in [(s1, len(data["players"]), "players"), (s2, len(data["clips"]), "clips posted"), (s3, len(data["teams"]), "teams recruiting")]:
    col.markdown(f'<div class="stat"><b>{num}</b><span>{label}</span></div>', unsafe_allow_html=True)


# ---------- post form (changes with role) ----------
def post_form():
    with st.expander(f"{ {'Player': 'Post a clip', 'Scout': 'Post what you are scouting', 'Team': 'Post a vacancy', 'Manager': 'Post your availability'}[role] }"):
        with st.form(f"form_{role}", clear_on_submit=True):
            if role == "Player":
                title = st.text_input("Title", max_chars=70)
                pos = st.selectbox("Your position", POSITIONS)
                link = st.text_input("Video link (YouTube, Drive...)")
                file = st.file_uploader("Or upload a video", type=["mp4", "mov", "webm"])
                if st.form_submit_button("Publish clip") and title:
                    path = ""
                    if file:
                        path = str(UPLOADS / f"{uuid.uuid4().hex[:8]}_{file.name}")
                        Path(path).write_bytes(file.getbuffer())
                    data["clips"].insert(0, {"id": uuid.uuid4().hex[:8], "author": "You", "pos": pos, "title": title, "views": 0, "likes": 0, "link": link, "file": path})
                    save(); st.rerun()
            elif role in ("Team", "Scout"):
                name = st.text_input("Team name" if role == "Team" else "Your name")
                pos = st.selectbox("Position needed", POSITIONS)
                city = st.text_input("City")
                level = st.text_input("Level or region", placeholder="Division 3, ages 17 to 21...")
                if st.form_submit_button("Publish") and name and city:
                    data["teams"].insert(0, {"id": uuid.uuid4().hex[:8], "name": name, "kind": role, "city": city, "level": level or "Open to all levels", "looking": [pos]})
                    save(); st.rerun()
            else:
                name = st.text_input("Your name")
                style = st.text_input("Playing style", placeholder="High press, 4-3-3")
                city = st.text_input("City")
                exp = st.number_input("Years of experience", 0, 60, 3)
                if st.form_submit_button("Publish") and name and style and city:
                    data["managers"].insert(0, {"id": uuid.uuid4().hex[:8], "name": name, "style": style, "exp": int(exp), "avail": True, "city": city})
                    save(); st.rerun()


post_form()

# ---------- filters ----------
f1, f2 = st.columns([3, 1])
query = f1.text_input("Search", placeholder="Search by name, club or city", label_visibility="collapsed").lower().strip()
position = f2.selectbox("Position", ["All positions"] + POSITIONS, label_visibility="collapsed")


def matches(item):
    return not query or query in " ".join(str(v) for v in item.values()).lower()


def grid(items, render, cols=3):
    if not items:
        st.info("Nothing matches yet. Clear the filters or post something to get started.")
        return
    for i in range(0, len(items), cols):
        for col, item in zip(st.columns(cols), items[i:i + cols]):
            with col:
                render(item)


def connect_button(key, label_key=None):
    on = key in data["connected"]
    if st.button("Connected" if on else CONNECT_LABEL[role], key=f"con_{label_key or key}", use_container_width=True, type="primary" if on else "secondary"):
        toggle("connected", key)


# ---------- cards ----------
def clip_card(c):
    with st.container(border=True):
        if c.get("file") and Path(c["file"]).exists():
            st.video(c["file"])
        elif c.get("link"):
            st.link_button("▶ Watch clip", c["link"], use_container_width=True)
        else:
            st.markdown('<div class="meta">Demo clip. Add a video link or file when you post.</div>', unsafe_allow_html=True)
        st.markdown(f"### {c['title']}")
        st.markdown(f'<span class="chip hot">{c["pos"]}</span><span class="meta">{c["author"]} · {c["views"]:,} views</span>', unsafe_allow_html=True)
        liked = c["id"] in data["liked"]
        a, b = st.columns(2)
        if a.button(f"{'♥' if liked else '♡'} {c['likes'] + int(liked)}", key=f"like_{c['id']}", use_container_width=True):
            toggle("liked", c["id"])
        with b:
            connect_button(c["author"], f"clip_{c['id']}")


def player_card(p):
    with st.container(border=True):
        st.markdown(f"### {p['name']}")
        st.markdown(f'<div class="meta">{p["city"]} · {p["age"]} years old</div>', unsafe_allow_html=True)
        st.markdown(f'<span class="chip hot">{p["pos"]}</span><span class="chip">{p["club"]}</span>', unsafe_allow_html=True)
        st.markdown(f'<span class="chip">{p["matches"]} matches</span><span class="chip">{p["goals"]} goals</span><span class="chip">{p["assists"]} assists</span>', unsafe_allow_html=True)
        connect_button(p["id"])


def team_card(t):
    with st.container(border=True):
        st.markdown(f"### {t['name']}")
        st.markdown(f'<div class="meta">{t["kind"]} · {t["city"]} · {t["level"]}</div>', unsafe_allow_html=True)
        st.markdown('<div class="meta">Looking for</div>' + "".join(f'<span class="chip hot">{p}</span>' for p in t["looking"]), unsafe_allow_html=True)
        connect_button(t["id"])


def manager_card(m):
    with st.container(border=True):
        st.markdown(f"### {m['name']}")
        st.markdown(f'<div class="meta">{m["city"]} · {m["exp"]} years coaching</div>', unsafe_allow_html=True)
        st.markdown(f'<span class="chip">{m["style"]}</span><span class="chip {"hot" if m["avail"] else ""}">{"Available now" if m["avail"] else "Currently employed"}</span>', unsafe_allow_html=True)
        connect_button(m["id"])


# ---------- tabs ----------
t_clips, t_players, t_teams, t_managers = st.tabs(["Gameplay", "Players", "Teams and scouts", "Managers"])
by_pos = lambda x: position == "All positions" or x["pos"] == position

with t_clips:
    grid([c for c in data["clips"] if matches(c) and by_pos(c)], clip_card)
with t_players:
    grid([p for p in data["players"] if matches(p) and by_pos(p)], player_card)
with t_teams:
    grid([t for t in data["teams"] if matches(t) and (position == "All positions" or position in t["looking"])], team_card)
with t_managers:
    grid([m for m in data["managers"] if matches(m)], manager_card)

st.markdown('<p class="meta" style="text-align:center;margin-top:40px">FootConnect. Built for the players nobody has seen yet.</p>', unsafe_allow_html=True)
