from pathlib import Path
import xml.etree.ElementTree as ET
import folium
import streamlit as st
from streamlit_folium import st_folium

KML_NS = {"kml": "http://www.opengis.net/kml/2.2"}
DEFAULT_KML_PATH = Path(__file__).resolve().parent.parent / "Digital Twin of NITW Campus.kml"


def _parse_lat_lon(coord_text: str) -> list[tuple[float, float]]:
    coords: list[tuple[float, float]] = []
    for token in coord_text.strip().split():
        parts = token.split(",")
        if len(parts) >= 2:
            lon, lat = float(parts[0]), float(parts[1])
            coords.append((lat, lon))
    return coords


def render_campus_kml_map(kml_path: str | Path = DEFAULT_KML_PATH, height: int = 650) -> None:
    path = Path(kml_path)
    if not path.exists():
        st.error(f"KML file not found at: {path}")
        return

    st.header("NITW Campus Digital Twin GIS Map")

    m = folium.Map(location=[17.9845, 79.5320], zoom_start=16, tiles=None)

    # OpenStreetMap added first; Satellite (Clean) added second so it is active by default
    folium.TileLayer("OpenStreetMap", name="Street Map", overlay=False, control=True).add_to(m)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="Satellite (Clean)",
        overlay=False,
        control=True,
    ).add_to(m)

    fg_zones = folium.FeatureGroup(name="Campus Boundaries & Zones")
    fg_lines = folium.FeatureGroup(name="11kV Feeders & Underground Cables")
    fg_subs = folium.FeatureGroup(name="Substations")
    fg_poles = folium.FeatureGroup(name="Pole Structures")

    root = ET.parse(path).getroot()
    for pm in root.findall(".//kml:Placemark", KML_NS):
        name_el = pm.find("kml:name", KML_NS)
        name = name_el.text.strip() if name_el is not None and name_el.text else "Unnamed"

        poly_el = pm.find(".//kml:Polygon//kml:coordinates", KML_NS)
        if poly_el is not None and poly_el.text:
            folium.Polygon(
                locations=_parse_lat_lon(poly_el.text),
                color="#00e5ff",
                weight=2,
                fill=True,
                fill_opacity=0.12,
                tooltip=name,
            ).add_to(fg_zones)

        line_el = pm.find(".//kml:LineString//kml:coordinates", KML_NS)
        if line_el is not None and line_el.text:
            is_ug = "underground" in name.lower()
            folium.PolyLine(
                locations=_parse_lat_lon(line_el.text),
                color="#ff9800" if is_ug else "#ff1744",
                weight=4,
                dash_array="6, 6" if is_ug else None,
                tooltip=name,
            ).add_to(fg_lines)

        pt_el = pm.find(".//kml:Point//kml:coordinates", KML_NS)
        if pt_el is not None and pt_el.text:
            pts = _parse_lat_lon(pt_el.text)
            if pts:
                lat, lon = pts[0]
                if "substation" in name.lower():
                    is_33_11 = "33/11" in name.lower()
                    folium.Marker(
                        location=[lat, lon],
                        tooltip=folium.Tooltip(name, permanent=True),
                        popup=f"<b>{name}</b><br>Lat: {lat:.6f}, Lon: {lon:.6f}",
                        icon=folium.Icon(
                            color="red" if is_33_11 else "blue",
                            icon="bolt",
                            prefix="fa",
                        ),
                    ).add_to(fg_subs)
                else:
                    folium.CircleMarker(
                        location=[lat, lon],
                        radius=5,
                        color="#76ff03",
                        fill=True,
                        fill_opacity=0.9,
                        tooltip=name,
                    ).add_to(fg_poles)

    for group in (fg_zones, fg_lines, fg_subs, fg_poles):
        group.add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)

    st_folium(m, use_container_width=True, height=height)
