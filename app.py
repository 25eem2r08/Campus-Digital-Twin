import streamlit as st
from views.campus_map import render_campus_kml_map

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Campus Digital Twin",
    page_icon="🏛️",
    layout="wide"
)

# --- NATIVE MULTI-PAGE ROUTING ---
realtime_page = st.Page(
    "views/realtime.py",
    title="Real-Time Operations",
    icon="📡",
    default=True
)

forecasting_page = st.Page(
    "views/forecasting.py",
    title="Forecasting Environment",
    icon="🔮"
)

campus_map_page = st.Page(
    lambda: render_campus_kml_map(),
    title="Campus GIS Map",
    icon="🗺️",
    url_path="campus-map"
)

pg = st.navigation({
    "Digital Twin Modules": [realtime_page, forecasting_page, campus_map_page]
})

pg.run()
