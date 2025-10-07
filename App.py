# sports_app_api_sports.py
import streamlit as st
import pandas as pd
import requests

# --- Initialize session state ---
for key in ['page','sport','game']:
    if key not in st.session_state:
        st.session_state[key] = None
if st.session_state['page'] is None:
    st.session_state['page'] = 'home'

# --- Team logos (add more as needed) ---
TEAM_LOGOS = {
    "KC":"https://a.espncdn.com/i/teamlogos/nfl/500/kc.png",
    "BUF":"https://a.espncdn.com/i/teamlogos/nfl/500/buf.png",
    "NE":"https://a.espncdn.com/i/teamlogos/nfl/500/ne.png",
    "MIA":"https://a.espncdn.com/i/teamlogos/nfl/500/mia.png",
    "LAL":"https://a.espncdn.com/i/teamlogos/nba/500/lal.png",
    "GSW":"https://a.espncdn.com/i/teamlogos/nba/500/gs.png",
    "BKN":"https://a.espncdn.com/i/teamlogos/nba/500/bkn.png",
    "MIL":"https://a.espncdn.com/i/teamlogos/nba/500/mil.png",
    "NYY":"https://a.espncdn.com/i/teamlogos/mlb/500/nyy.png",
    "BOS":"https://a.espncdn.com/i/teamlogos/mlb/500/bos.png",
    "LAD":"https://a.espncdn.com/i/teamlogos/mlb/500/lad.png",
    "SF":"https://a.espncdn.com/i/teamlogos/mlb/500/sf.png"
}

# --- API-Sports config ---
API_KEY = "30838192404ab22d79cbc4b13460279d"  # Your key

HEADERS = {"x-apisports-key": API_KEY}

# --- Fetch live games ---
def fetch_games(sport):
    # Map sports to league IDs in API-Sports
    league_ids = {
        "NFL": 3,
        "NBA": 12,
        "MLB": 1,
        "CFB": None  # Placeholder; free API may not support CFB fully
    }
    league = league_ids.get(sport)
    if league is None:
        # Placeholder for CFB
        return [{"home":"Alabama","away":"LSU","time":"3:30PM","id":"cfb1"},
                {"home":"Ohio State","away":"Michigan","time":"7:00PM","id":"cfb2"}]
    url = f"https://v1.api-sports.io/fixtures?league={league}&season=2025"  # Update season as needed
    r = requests.get(url, headers=HEADERS)
    data = r.json()
    games = []
    if "response" in data:
        for g in data["response"]:
            games.append({
                "home": g["teams"]["home"]["name"],
                "away": g["teams"]["away"]["name"],
                "time": g["fixture"]["date"].split("T")[1][:5],
                "id": str(g["fixture"]["id"])
            })
    return games

# --- Fetch odds for a game ---
def fetch_odds(game_id):
    url = f"https://v1.api-sports.io/odds?fixture={game_id}"
    r = requests.get(url, headers=HEADERS)
    data = r.json()
    return data

# --- Placeholder best bets ---
def fetch_bets(sport, game_id):
    data = [
        {"type":"Player Prop","player":"Star Player","prop":"Points/Passing Yards","line":25,"odds":1.9,"reason":"Consistent performer","EV":0.5},
        {"type":"Game Prop","player":"Team Total","prop":"Points Over","line":50.5,"odds":1.85,"reason":"High scoring matchup","EV":0.4}
    ]
    return pd.DataFrame(data)

# --- EV table styling ---
def style_ev(df):
    def color(val):
        if val > 0: return 'background-color: lightgreen'
        elif val < 0: return '#ff9999'
        else: return ''
    return df.style.applymap(lambda v: color(v) if isinstance(v,float) else '')

# --- Streamlit App ---
st.set_page_config(page_title="Sports Betting AI Simulator", layout="wide")
st.title("🏆 Sports Betting AI Simulator 🏆")

# --- Home Page ---
if st.session_state['page']=='home':
    st.markdown("### Select a sport:")
    col1,col2 = st.columns(2)
    col3,col4 = st.columns(2)
    with col1:
        if st.button("NFL 🏈"):
            st.session_state['sport']='NFL'; st.session_state['page']='games'; st.experimental_rerun()
    with col2:
        if st.button("NBA 🏀"):
            st.session_state['sport']='NBA'; st.session_state['page']='games'; st.experimental_rerun()
    with col3:
        if st.button("MLB ⚾️"):
            st.session_state['sport']='MLB'; st.session_state['page']='games'; st.experimental_rerun()
    with col4:
        if st.button("CFB 🏟"):
            st.session_state['sport']='CFB'; st.session_state['page']='games'; st.experimental_rerun()

# --- Games Page ---
elif st.session_state['page']=='games':
    sport = st.session_state['sport']
    st.header(f"{sport} Games Today")
    games = fetch_games(sport)
    cols = st.columns(2)
    for idx, g in enumerate(games):
        col = cols[idx%2]
        home = g['home']; away=g['away']; time=g['time']; game_id=g['id']
        home_logo = TEAM_LOGOS.get(home,""); away_logo=TEAM_LOGOS.get(away,"")
        with col:
            st.markdown(f"""
            <div style='border:1px solid #ddd; padding:10px; border-radius:10px; text-align:center; margin-bottom:10px;'>
            <h3>{away} @ {home}</h3><p>{time}</p>
            <div style='display:flex; justify-content:space-around; align-items:center;'>
            <img src='{away_logo}' width='50'>
            <img src='{home_logo}' width='50'>
            </div></div>""", unsafe_allow_html=True)
            if st.button(f"See Bets for {away} @ {home}", key=game_id):
                st.session_state['game']=game_id
                st.session_state['page']='bets'
                st.experimental_rerun()
    if st.button("⬅ Back to Home"):
        st.session_state['page']='home'
        st.experimental_rerun()

# --- Bets Page ---
elif st.session_state['page']=='bets':
    sport = st.session_state['sport']
    game_id = st.session_state['game']
    st.header(f"💰 Best Bets for Game ID: {game_id}")
    
    # Fetch odds
    odds_data = fetch_odds(game_id)
    st.subheader("Live Odds")
    st.write(odds_data)
    
    # Show best bets table
    bets_df = fetch_bets(sport, game_id)
    st.dataframe(style_ev(bets_df), use_container_width=True)
    
    if st.button("⬅ Back to Games"):
        st.session_state['page']='games'
        st.experimental_rerun()
