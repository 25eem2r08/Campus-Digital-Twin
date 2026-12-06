import streamlit as st
from views.campus_map import render_campus_kml_map
from views.substation_slds import render_substation_slds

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
    render_campus_kml_map,
    title="Campus GIS Map",
    icon="🗺️",
    url_path="campus-map"
)

substation_sld_page = st.Page(
    render_substation_slds,
    title="Substation SLDs",
    icon="⚡",
    url_path="substation-slds"
)

pg = st.navigation({
    "Digital Twin Modules": [
        realtime_page,
        forecasting_page,
        campus_map_page,
        substation_sld_page,
    ]
})

pg.run()
