import hmac

import pandas as pd
import requests
import streamlit as st

FIELDS = {
    "field1": "Temperature",
    "field2": "Rain",
    "field3": "Left LDR",
    "field4": "Right LDR",
    "field6": "Louver angle",
    "field7": "Mode",
}
MODES = {0: "Automatic", 1: "Manual", 2: "Rain"}
STALE_AFTER_SECONDS = 90  # the Arduino sends every 20 s

st.set_page_config(page_title="Smart Shading System Dashboard", page_icon="🎄", layout="wide")


def secret(name, default=""):
    """Read a value from .streamlit/secrets.toml, if that file exists."""
    try:
        return str(st.secrets.get(name, default))
    except FileNotFoundError:
        return default


@st.cache_data(ttl=10, show_spinner=False)
def fetch_feeds(channel_id, read_key, results):
    params = {"results": results}
    if read_key:
        params["api_key"] = read_key
    response = requests.get(
        f"https://api.thingspeak.com/channels/{channel_id}/feeds.json",
        params=params,
        timeout=10,
    )
    # Do not use raise_for_status(): its message would include the API key.
    if response.status_code != 200:
        raise RuntimeError(
            f"ThingSpeak returned HTTP {response.status_code}. "
            "Check the Channel ID and Read API Key."
        )
    data = response.json()
    if not isinstance(data, dict) or "feeds" not in data:
        raise RuntimeError("Access refused. Check the Channel ID and Read API Key.")
    return data["feeds"]


def to_table(feeds, timezone):
    df = pd.DataFrame(feeds).reindex(columns=["created_at", *FIELDS])
    df["Time"] = pd.to_datetime(df["created_at"], utc=True).dt.tz_convert(timezone)
    for field, name in FIELDS.items():
        df[name] = pd.to_numeric(df[field], errors="coerce")
    return df[["Time", *FIELDS.values()]].sort_values("Time")


def show(value, pattern):
    return "No data" if pd.isna(value) else pattern.format(value)


# ---------- Christmas theme ----------
RED, GREEN, CREAM = "#B3202A", "#1F6B45", "#FBF5E6"
CANDY = f"repeating-linear-gradient(45deg, {RED} 0 8px, #FFFFFF 8px 16px)"

st.markdown(
    f"""
    <style>
    /* candy cane strips: top of the page, sidebar edge and sliders */
    [data-testid="stHeader"] {{ background: {CREAM}; border-top: 10px solid transparent;
        border-image: {CANDY} 10; }}
    [data-testid="stSidebar"] {{ border-right: 12px solid transparent;
        border-image: {CANDY} 12; }}
    [data-testid="stSlider"] [role="group"] > div[data-orientation] > div:first-child,
    [data-testid="stSlider"] [data-baseweb="slider"] > div:first-child > div:first-child {{
        background: {CANDY} !important; height: 10px !important; border-radius: 6px;
        box-shadow: 0 0 0 1px {RED}; }}

    [data-testid="stSlider"] [role="group"] > div[data-orientation] > div[data-rac],
    [data-testid="stSlider"] [role="slider"] {{ background: {GREEN} !important;
        width: 20px; height: 20px; border: 3px solid #FFFFFF; border-radius: 50%;
        box-shadow: 0 0 0 2px {GREEN}; z-index: 2; }}

    h1, h2, h3 {{ color: {GREEN} !important; }}
    [data-testid="stMetric"] {{ background: #FFFDF7; border: 2px solid {GREEN};
        border-top: 8px solid {RED}; border-radius: 14px; padding: 14px 18px; }}
    [data-testid="stForm"] {{ background: #FFFDF7; border: 3px solid {GREEN};
        border-radius: 18px; }}
    .stButton button, .stFormSubmitButton button, .stDownloadButton button {{
        background: {RED}; color: #FFFFFF; border: 2px solid {RED}; }}
    .stButton button:hover, .stFormSubmitButton button:hover, .stDownloadButton button:hover {{
        background: {GREEN}; color: #FFFFFF; border-color: {GREEN}; }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Login ----------
def login_page():
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        st.title("🎄 Smart Shading System Dashboard")
        with st.form("login"):
            st.subheader("🎅 Log in")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", use_container_width=True)
        if submitted:
            user_ok = hmac.compare_digest(
                username.encode(), secret("APP_USERNAME", "admin").encode())
            password_ok = hmac.compare_digest(
                password.encode(), secret("APP_PASSWORD", "christmas123").encode())
            if user_ok and password_ok:
                st.session_state.logged_in = True
                st.session_state.welcome = True
                st.rerun()
            st.error("Wrong username or password.")


if not st.session_state.get("logged_in"):
    login_page()
    st.stop()
if st.session_state.pop("welcome", False):
    st.snow()

# ---------- Sidebar ----------
with st.sidebar:
    st.header("🎁 ThingSpeak")
    channel_id = st.text_input("Channel ID", value=secret("CHANNEL_ID")).strip()
    typed_key = st.text_input(
        "Read API Key",
        type="password",
        help="Leave empty if the channel is public or the key is in secrets.toml.",
    ).strip()
    read_key = typed_key or secret("READ_API_KEY")
    results = st.slider("Readings to show", 20, 500, 100, step=20)
    refresh = st.select_slider("Refresh every (seconds)", [15, 20, 30, 60], value=20)
    if st.button("Log out", use_container_width=True):
        st.session_state.clear()
        st.rerun()

TIMEZONE = secret("TIMEZONE", "Asia/Dubai")

st.title("🎄 Smart Shading System Dashboard")
st.caption("❄️ Live data from ThingSpeak ❄️")

if not channel_id:
    st.info("Enter your ThingSpeak Channel ID in the sidebar to start.")
    st.stop()
if not channel_id.isdigit():
    st.error("The Channel ID must be a number.")
    st.stop()


@st.fragment(run_every=refresh)
def dashboard():
    try:
        feeds = fetch_feeds(channel_id, read_key, results)
    except requests.RequestException:
        st.error("Could not reach ThingSpeak. Check your internet connection.")
        return
    except (RuntimeError, ValueError) as error:
        st.error(str(error))
        return

    if not feeds:
        st.warning("The channel has no data yet. Power on the ESP32 and Arduino.")
        return

    df = to_table(feeds, TIMEZONE)
    latest = df.iloc[-1]

    age = (pd.Timestamp.now(tz=TIMEZONE) - latest["Time"]).total_seconds()
    when = latest["Time"].strftime("%d %b %Y, %H:%M:%S")
    if age > STALE_AFTER_SECONDS:
        st.error(f"Device offline or not uploading. Last reading: {when}")
    else:
        st.success(f"Live. Last reading: {when}")

    rain = latest["Rain"]
    mode = latest["Mode"]

    top = st.columns(3)
    top[0].metric("🌡️ Temperature", show(latest["Temperature"], "{:.1f} °C"))
    top[1].metric("🌧️ Rain", "No data" if pd.isna(rain) else ("Wet" if rain == 1 else "Dry"))
    top[2].metric("⚙️ Mode", "No data" if pd.isna(mode) else MODES.get(int(mode), "Unknown"))

    bottom = st.columns(3)
    bottom[0].metric("📐 Louver angle", show(latest["Louver angle"], "{:.0f}°"))
    bottom[1].metric("☀️ Left LDR", show(latest["Left LDR"], "{:.0f}"))
    bottom[2].metric("☀️ Right LDR", show(latest["Right LDR"], "{:.0f}"))

    left, right = st.columns(2)
    with left:
        st.subheader("Temperature (°C)")
        st.line_chart(df, x="Time", y="Temperature", color=RED)
        st.subheader("Light level")
        st.line_chart(df, x="Time", y=["Left LDR", "Right LDR"], color=[RED, GREEN])
    with right:
        st.subheader("Louver angle (degrees)")
        st.line_chart(df, x="Time", y="Louver angle", color=GREEN)
        st.subheader("Rain (1 = wet)")
        st.line_chart(df, x="Time", y="Rain", color=RED)

    with st.expander("All readings"):
        table = df.sort_values("Time", ascending=False).copy()
        table["Mode"] = table["Mode"].map(MODES)
        table["Time"] = table["Time"].dt.strftime("%Y-%m-%d %H:%M:%S")
        st.dataframe(table, hide_index=True)
        st.download_button(
            "Download CSV",
            table.to_csv(index=False),
            "smartbuild_data.csv",
            "text/csv",
        )


dashboard()
