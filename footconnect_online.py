"""
FootConnect (version en ligne) : comptes, base de données, stockage vidéo et chat avec Supabase.

Lancement : streamlit run footconnect_online.py
"""
import re
import uuid

import streamlit as st
from supabase import create_client

st.set_page_config(page_title="FootConnect", page_icon="⚽", layout="wide")

POSITIONS = ["Goalkeeper", "Defender", "Midfielder", "Winger", "Striker"]
ROLES = ["Player", "Scout", "Team", "Manager"]
CONNECT_LABEL = {"Player": "Connect", "Scout": "Shortlist", "Team": "Contact", "Manager": "Connect"}
POST_TITLE = {
    "Player": "Publier un clip",
    "Scout": "Publier une recherche de talent",
    "Team": "Publier une annonce de recrutement",
    "Manager": "Publier votre disponibilité",
}

# Un client Supabase PAR visiteur
if "sb" not in st.session_state:
    st.session_state.sb = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])
sb = st.session_state.sb

# Restaurer la session si présente dans l'URL (permet de rester connecté après actualisation F5)
if "uid" not in st.session_state and "session_token" in st.query_params:
    try:
        user_res = sb.auth.get_user(st.query_params["session_token"])
        if user_res and user_res.user:
            st.session_state.uid = user_res.user.id
    except Exception:
        st.query_params.clear()


# ---------- style ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Public+Sans:wght@400;500;600&display=swap');
:root{--pitch:#0D3B2A;--turf:#145239;--chalk:#F4F7F2;--dim:#B9C9BF;--card:#FFD23F}
.stApp{background:var(--pitch);color:var(--chalk);font-family:'Public Sans',sans-serif}
header[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:#0A2E21}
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
label,.stMarkdown p{color:var(--chalk)}
</style>
""",
    unsafe_allow_html=True,
)


# ---------- auth ----------
def get_profile(uid):
    try:
        return sb.table("profiles").select("*").eq("id", uid).single().execute().data
    except Exception:
        return None


def do_login(email, password):
    ok = False
    try:
        res = sb.auth.sign_in_with_password({"email": email, "password": password})
        st.session_state.uid = res.user.id
        if res.session and res.session.access_token:
            st.query_params["session_token"] = res.session.access_token
        ok = True
    except Exception as e:
        st.sidebar.error(f"Connexion échouée : {e}")
    if ok:
        st.rerun()


def do_signup(email, password, name, role):
    ok = False
    try:
        res = sb.auth.sign_up({"email": email, "password": password, "options": {"data": {"name": name, "role": role}}})
        if res.session:
            st.session_state.uid = res.user.id
            if res.session.access_token:
                st.query_params["session_token"] = res.session.access_token
            ok = True
        else:
            st.sidebar.success("Compte créé ! Vérifie ton email pour confirmer, puis connecte-toi.")
    except Exception as e:
        st.sidebar.error(f"Inscription échouée : {e}")
    if ok:
        st.rerun()


def do_logout():
    try:
        sb.auth.sign_out()
    except Exception:
        pass
    st.session_state.pop("uid", None)
    st.query_params.clear()
    st.rerun()


uid = st.session_state.get("uid")
profile = get_profile(uid) if uid else None
role = profile["role"] if profile else None

with st.sidebar:
    st.markdown('<div class="logo">⚽ Foot<span>Connect</span></div>', unsafe_allow_html=True)
    if profile:
        st.markdown(f"**{profile['name']}**  \n<span class='meta'>{profile['role']}</span>", unsafe_allow_html=True)
        with st.expander("Mon profil"):
            with st.form("profile_form"):
                name = st.text_input("Nom", profile["name"])
                city = st.text_input("Ville", profile.get("city") or "")
                position = club = ""
                age = None
                if role == "Player":
                    cur = profile.get("position")
                    position = st.selectbox("Poste", POSITIONS, index=POSITIONS.index(cur) if cur in POSITIONS else 0)
                    club = st.text_input("Club", profile.get("club") or "")
                    age = st.number_input("Âge", 10, 50, profile.get("age") or 18)
                if st.form_submit_button("Enregistrer") and name:
                    sb.table("profiles").update({"name": name, "city": city, "position": position, "club": club, "age": age}).eq("id", uid).execute()
                    st.rerun()
        if st.button("Se déconnecter", use_container_width=True):
            do_logout()
    else:
        mode = st.radio("Compte", ["Connexion", "Inscription"], horizontal=True, label_visibility="collapsed")
        with st.form("auth_form"):
            email = st.text_input("Email")
            password = st.text_input("Mot de passe", type="password")
            if mode == "Inscription":
                name = st.text_input("Votre nom")
                new_role = st.selectbox("Je suis", ROLES)
            if st.form_submit_button(mode, use_container_width=True) and email and password:
                if mode == "Connexion":
                    do_login(email, password)
                elif name:
                    do_signup(email, password, name, new_role)


# ---------- data ----------
clips = sb.table("clips").select("*").order("created_at", desc=True).execute().data
listings = sb.table("listings").select("*").order("created_at", desc=True).execute().data
players = sb.table("profiles").select("*").eq("role", "Player").execute().data
likes = sb.table("likes").select("user_id,clip_id").execute().data
like_count = {}
for l in likes:
    like_count[l["clip_id"]] = like_count.get(l["clip_id"], 0) + 1
my_likes = {l["clip_id"] for l in likes if l["user_id"] == uid}
my_connections = set()
if uid:
    my_connections = {c["target_id"] for c in sb.table("connections").select("target_id").eq("user_id", uid).execute().data}


# ---------- header ----------
st.markdown(
    '<div class="hero"><h1>Fais-toi repérer par ceux qui signent les joueurs.</h1>'
    "<p>Publie tes meilleurs clips, trouve des recruteurs et des clubs, et échange en direct dans le vestiaire.</p></div>",
    unsafe_allow_html=True,
)
if not uid:
    st.info("Tu peux tout parcourir librement. Connecte-toi ou inscris-toi dans la barre latérale pour publier, liker et discuter.")


# ---------- post form ----------
def post_form():
    with st.expander(POST_TITLE[role]):
        with st.form(f"post_{role}", clear_on_submit=True):
            if role == "Player":
                title = st.text_input("Titre du clip", max_chars=70)
                pos = st.selectbox("Ton poste", POSITIONS)
                link = st.text_input("Lien vidéo (YouTube, Drive...)")
                file = st.file_uploader("Ou importe une vidéo (max 50 Mo)", type=["mp4", "mov", "webm"])
                if st.form_submit_button("Publier le clip") and title:
                    video_url = ""
                    if file:
                        path = f"{uid}/{uuid.uuid4().hex[:8]}_{re.sub(r'[^A-Za-z0-9._-]', '_', file.name)}"
                        sb.storage.from_("clips").upload(path, file.getvalue(), {"content-type": file.type or "video/mp4"})
                        video_url = sb.storage.from_("clips").get_public_url(path)
                    sb.table("clips").insert({"user_id": uid, "author_name": profile["name"], "title": title, "pos": pos, "link": link, "video_url": video_url}).execute()
                    st.rerun()
            elif role in ("Team", "Scout"):
                name = st.text_input("Nom du club" if role == "Team" else "Votre nom", profile["name"])
                pos = st.selectbox("Poste recherché", POSITIONS)
                city = st.text_input("Ville", profile.get("city") or "")
                level = st.text_input("Niveau ou région", placeholder="Division 3, U17-U21...")
                if st.form_submit_button("Publier") and name:
                    sb.table("listings").insert({"user_id": uid, "kind": role, "name": name, "city": city, "level": level or "Ouvert à tous niveaux", "looking": pos}).execute()
                    st.rerun()
            else:
                style = st.text_input("Style de jeu", placeholder="Pressing haut, 4-3-3")
                city = st.text_input("Ville", profile.get("city") or "")
                exp = st.number_input("Années d'expérience", 0, 60, 3)
                if st.form_submit_button("Publier") and style:
                    sb.table("listings").insert({"user_id": uid, "kind": "Manager", "name": profile["name"], "city": city, "style": style, "exp": int(exp)}).execute()
                    st.rerun()


if profile:
    post_form()

# ---------- filters ----------
f1, f2 = st.columns([3, 1])
query = f1.text_input("Rechercher", placeholder="Rechercher par nom, club ou ville", label_visibility="collapsed").lower().strip()
position_filter = f2.selectbox("Poste", ["All positions"] + POSITIONS, label_visibility="collapsed")


def matches(item):
    return not query or query in " ".join(str(v) for v in item.values()).lower()


def grid(items, render, cols=3):
    if not items:
        st.info("Rien ici pour le moment. Sois le premier à publier !")
        return
    for i in range(0, len(items), cols):
        for col, item in zip(st.columns(cols), items[i:i + cols]):
            with col:
                render(item)


# ---------- actions ----------
def need_login():
    st.toast("Connecte-toi d'abord !")


def connect_button(target_id, key):
    if target_id == uid:
        st.markdown('<span class="meta">C\'est vous</span>', unsafe_allow_html=True)
        return
    on = target_id in my_connections
    if st.button("Connecté" if on else CONNECT_LABEL.get(role, "Connecter"), key=f"con_{key}", use_container_width=True, type="primary" if on else "secondary"):
        if not uid:
            return need_login()
        if on:
            sb.table("connections").delete().eq("user_id", uid).eq("target_id", target_id).execute()
        else:
            sb.table("connections").insert({"user_id": uid, "target_id": target_id}).execute()
        st.rerun()


def delete_button(table, row_id):
    if st.button("Supprimer", key=f"del_{row_id}", use_container_width=True):
        sb.table(table).delete().eq("id", row_id).execute()
        st.rerun()


# ---------- cards ----------
def clip_card(c):
    with st.container(border=True):
        if c.get("video_url"):
            st.video(c["video_url"])
        elif c.get("link"):
            st.link_button("▶ Voir le clip", c["link"], use_container_width=True)
        st.markdown(f"### {c['title']}")
        st.markdown(f'<span class="chip hot">{c["pos"]}</span><span class="meta">{c["author_name"]}</span>', unsafe_allow_html=True)
        liked = c["id"] in my_likes
        a, b = st.columns(2)
        if a.button(f"{'♥' if liked else '♡'} {like_count.get(c['id'], 0)}", key=f"like_{c['id']}", use_container_width=True):
            if not uid:
                return need_login()
            if liked:
                sb.table("likes").delete().eq("user_id", uid).eq("clip_id", c["id"]).execute()
            else:
                sb.table("likes").insert({"user_id": uid, "clip_id": c["id"]}).execute()
            st.rerun()
        with b:
            connect_button(c["user_id"], f"clip_{c['id']}")
        if c["user_id"] == uid:
            delete_button("clips", c["id"])


def player_card(p):
    with st.container(border=True):
        st.markdown(f"### {p['name']}")
        age = f" · {p['age']} ans" if p.get("age") else ""
        st.markdown(f'<div class="meta">{p.get("city") or "Ville non renseignée"}{age}</div>', unsafe_allow_html=True)
        st.markdown(f'<span class="chip hot">{p.get("position") or "Poste non défini"}</span><span class="chip">{p.get("club") or "Joueur libre"}</span>', unsafe_allow_html=True)
        connect_button(p["id"], f"pl_{p['id']}")


def listing_card(t):
    with st.container(border=True):
        st.markdown(f"### {t['name']}")
        if t["kind"] == "Manager":
            st.markdown(f'<div class="meta">Manager · {t["city"]} · {t["exp"]} ans d\'expérience</div>', unsafe_allow_html=True)
            st.markdown(f'<span class="chip hot">{t["style"]}</span>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="meta">{t["kind"]} · {t["city"]} · {t["level"]}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="meta">Recherche</div><span class="chip hot">{t["looking"]}</span>', unsafe_allow_html=True)
        connect_button(t["user_id"], f"li_{t['id']}")
        if t["user_id"] == uid:
            delete_button("listings", t["id"])


# ---------- tabs ----------
t_clips, t_players, t_teams, t_managers, t_chat = st.tabs(["Clips", "Joueurs", "Clubs & Recruteurs", "Managers", "💬 Chat"])
all_pos = position_filter == "All positions"

with t_clips:
    grid([c for c in clips if matches(c) and (all_pos or c["pos"] == position_filter)], clip_card)
with t_players:
    grid([p for p in players if matches(p) and (all_pos or p.get("position") == position_filter)], player_card)
with t_teams:
    grid([t for t in listings if t["kind"] in ("Team", "Scout") and matches(t) and (all_pos or t["looking"] == position_filter)], listing_card)
with t_managers:
    grid([t for t in listings if t["kind"] == "Manager" and matches(t)], listing_card)
with t_chat:
    st.subheader("Vestiaire FootConnect (Chat en direct)")
    try:
        msgs = sb.table("chat_messages").select("*").order("created_at", desc=False).limit(50).execute().data
        for m in msgs:
            with st.chat_message("user"):
                st.markdown(f"**{m['author_name']}** : {m['content']}")
    except Exception:
        st.warning("Exécute `chat.sql` dans Supabase SQL Editor pour activer le chat en ligne.")
    if profile:
        with st.form("chat_form", clear_on_submit=True):
            msg_text = st.text_input("Votre message", placeholder="Écris un message dans le vestiaire...")
            if st.form_submit_button("Envoyer") and msg_text.strip():
                sb.table("chat_messages").insert({"user_id": uid, "author_name": profile["name"], "content": msg_text.strip()}).execute()
                st.rerun()
    else:
        st.info("Connecte-toi pour écrire dans le chat.")

st.markdown('<p class="meta" style="text-align:center;margin-top:40px">FootConnect. Conçu pour les joueurs que personne n\'a encore vus.</p>', unsafe_allow_html=True)
