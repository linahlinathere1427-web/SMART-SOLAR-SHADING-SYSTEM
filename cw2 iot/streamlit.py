
import streamlit as st
import pandas as pd
import requests

from streamlit_autorefresh import st_autorefresh

# =====================================
# PAGE SETTINGS
# =====================================

st.set_page_config(
    page_title="SMARTBUILD",
    page_icon="🏢",
    layout="wide"
)

st_autorefresh(
    interval=20000,
    key="refresh"
)

# =====================================
# SENSOR THINGSPEAK SETTINGS
# =====================================

CHANNEL_ID = "3582526"

READ_API_KEY = "KA6H14JHYDDUMBG1"

SENSOR_URL = (
    "https://api.thingspeak.com/channels/"
    + CHANNEL_ID
    + "/feeds.json"
)

# =====================================
# DASHBOARD DESIGN
# =====================================

st.title("🏢 SMARTBUILD")
st.subheader("Smart Building Monitoring System")

st.caption(
    "Live Environmental and Smart Shading Monitoring"
)

st.divider()

# =====================================
# GET SENSOR DATA
# =====================================

def get_data():

    parameters = {
        "results": 20
    }

    if READ_API_KEY != "YOUR_SENSOR_READ_API_KEY":
        parameters["api_key"] = READ_API_KEY

    try:

        response = requests.get(
            SENSOR_URL,
            params=parameters,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        feeds = data.get("feeds", [])

        if not feeds:
            return None

        df = pd.DataFrame(feeds)

        fields = [
            "field1",
            "field2",
            "field3",
            "field4",
            "field6"
        ]

        for field in fields:

            if field not in df.columns:
                df[field] = None

            df[field] = pd.to_numeric(
                df[field],
                errors="coerce"
            )

        df["created_at"] = pd.to_datetime(
            df["created_at"],
            errors="coerce"
        )

        return df

    except Exception as e:

        st.error("Unable to connect to ThingSpeak.")
        st.error(str(e))

        return None


# =====================================
# LOAD DATA
# =====================================

df = get_data()

if df is not None:

    latest = df.iloc[-1]

    # =================================
    # SENSOR VALUES
    # =================================

    temperature = latest["field1"]

    rain = latest["field2"]

    left_ldr = latest["field3"]

    right_ldr = latest["field4"]

    # Field 5 is unused

    # Get latest valid louver angle

    valid_angles = df["field6"].dropna()

    if len(valid_angles) > 0:

        louver_angle = valid_angles.iloc[-1]

    else:

        louver_angle = None

    # =================================
    # CONNECTION STATUS
    # =================================

    st.success("Connected to ThingSpeak")

    st.caption(
        "Last sensor update: "
        + str(latest["created_at"])
    )

    st.divider()

    # =================================
    # TEMPERATURE AND RAIN
    # =================================

    st.subheader("🌡️ Environmental Monitoring")

    col1, col2 = st.columns(2)

    with col1:

        if pd.notna(temperature):

            st.metric(
                "Temperature",
                str(round(temperature, 1)) + " °C"
            )

        else:

            st.metric(
                "Temperature",
                "No data"
            )

    with col2:

        if pd.notna(rain):

            if rain == 1:

                st.error("🌧️ Rain Detected")

            else:

                st.success("☀️ No Rain Detected")

        else:

            st.warning("Rain data unavailable")

    st.divider()

    # =================================
    # LIGHT MONITORING
    # =================================

    st.subheader("☀️ Light Sensor Monitoring")

    col1, col2 = st.columns(2)

    with col1:

        if pd.notna(left_ldr):

            st.metric(
                "Left LDR",
                int(left_ldr)
            )

        else:

            st.metric("Left LDR", "No data")

    with col2:

        if pd.notna(right_ldr):

            st.metric(
                "Right LDR",
                int(right_ldr)
            )

        else:

            st.metric("Right LDR", "No data")

    # =================================
    # LIGHT CHART
    # =================================

    st.subheader("Light Sensor Comparison")

    light_data = pd.DataFrame({

        "Sensor": [
            "Left",
            "Right"
        ],

        "Light Reading": [
            left_ldr,
            right_ldr
        ]

    })

    light_data = light_data.dropna()

    if not light_data.empty:

        st.bar_chart(
            light_data.set_index("Sensor")
        )

    else:

        st.info(
            "No light sensor readings available."
        )

    st.divider()

    # =================================
    # LOUVER ANGLE MONITORING
    # =================================

    st.subheader("🏢 Smart Shading System")

    if louver_angle is not None:

        st.metric(
            "Current Louver Angle",
            str(int(louver_angle)) + "°"
        )

        st.progress(
            min(max(int(louver_angle), 0), 90) / 90
        )

    else:

        st.warning(
            "Louver angle has not been uploaded yet."
        )

    st.divider()

    # =================================
    # SENSOR HISTORY
    # =================================

    st.subheader("📊 Sensor History")

    history = df.rename(columns={

        "created_at": "Time",

        "field1": "Temperature (°C)",

        "field2": "Rain",

        "field3": "Left LDR",

        "field4": "Right LDR",

        "field6": "Louver Angle (°)"

    })

    history = history[[

        "Time",

        "Temperature (°C)",

        "Rain",

        "Left LDR",

        "Right LDR",

        "Louver Angle (°)"

    ]].copy()

    history["Rain"] = history["Rain"].map({

        0: "Dry",

        1: "Rain"

    }).fillna("Not available")

    st.dataframe(

        history.iloc[::-1],

        use_container_width=True,

        hide_index=True

    )

else:

    st.warning(
        "No sensor data available. "
        "Check your ThingSpeak connection."
    )


# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "SMARTBUILD | IoT Smart Shading "
    "and Environmental Monitoring System"
)
