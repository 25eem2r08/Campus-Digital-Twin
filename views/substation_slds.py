from pathlib import Path
from PIL import Image
import streamlit as st
from streamlit_image_coordinates import streamlit_image_coordinates

REPO_ROOT = Path(__file__).resolve().parent.parent


def _resolve_schematic_path() -> Path:
    png_path = REPO_ROOT / "NITW Distribution Network.png"
    jpg_path = REPO_ROOT / "NITW Distribution Network.jpg"
    if png_path.exists():
        return png_path
    return jpg_path


DEFAULT_SCHEMATIC_PATH = _resolve_schematic_path()
ORIGINAL_PDS_PATH = REPO_ROOT / "PDS.jpg"

# Normalized (x_min, y_min, x_max, y_max) boxes for each substation block on NITW Distribution Network (0.0 to 1.0)
SUBSTATION_BOXES: dict[str, tuple[float, float, float, float]] = {
    "Substation 6": (0.045, 0.255, 0.195, 0.320),
    "Substation 5": (0.280, 0.255, 0.430, 0.320),
    "Substation 3": (0.515, 0.255, 0.665, 0.320),
    "Substation 2": (0.765, 0.255, 0.915, 0.320),
    "Substation 1": (0.195, 0.610, 0.345, 0.675),
    "Substation 4": (0.665, 0.610, 0.815, 0.675),
}

SUBSTATION_SLDS: dict[str, dict[str, str | Path]] = {
    "Substation 1": {
        "file": REPO_ROOT / "SS1.jpg",
        "coordinates": "17.981085° N, 79.531361° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 2": {
        "file": REPO_ROOT / "SS2.jpg",
        "coordinates": "17.984763° N, 79.532047° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 3": {
        "file": REPO_ROOT / "SS3.jpg",
        "coordinates": "17.987114° N, 79.533459° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 4": {
        "file": REPO_ROOT / "SS4.jpg",
        "coordinates": "17.984553° N, 79.535008° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 5": {
        "file": REPO_ROOT / "SS5.jpg",
        "coordinates": "17.987329° N, 79.533425° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 6": {
        "file": REPO_ROOT / "SS6.jpg",
        "coordinates": "17.987919° N, 79.531577° E",
        "voltage": "11 / 0.433 kV",
    },
}


@st.cache_data
def _load_resized_image(image_path_str: str, max_width: int = 950) -> Image.Image:
    with Image.open(image_path_str) as img:
        rgb = img.convert("RGB")
        w, h = rgb.size
        if w > max_width:
            new_h = int(h * (max_width / w))
            rgb = rgb.resize((max_width, new_h), Image.Resampling.LANCZOS)
        return rgb.copy()


def _match_substation(nx: float, ny: float) -> str | None:
    for sub_name, (x0, y0, x1, y1) in SUBSTATION_BOXES.items():
        if x0 <= nx <= x1 and y0 <= ny <= y1:
            return sub_name
    return None


def render_substation_slds(schematic_path: str | Path = DEFAULT_SCHEMATIC_PATH) -> None:
    st.header("Power Distribution System & Substation SLDs")

    diagram_file = Path(schematic_path)
    if not diagram_file.exists():
        st.error(f"Schematic image not found at: {diagram_file}")
        return

    if "selected_sld_substation" not in st.session_state:
        st.session_state.selected_sld_substation = "Substation 1"

    bg_image = _load_resized_image(str(diagram_file), max_width=950)

    cap_col, dl_col = st.columns([3, 1])
    with cap_col:
        st.caption("Click any substation block on the NITW Power Distribution schematic to display its SLD.")
    with dl_col:
        if ORIGINAL_PDS_PATH.exists():
            st.download_button(
                label=f"Download {ORIGINAL_PDS_PATH.name}",
                data=ORIGINAL_PDS_PATH.read_bytes(),
                file_name=ORIGINAL_PDS_PATH.name,
                mime="image/jpeg",
                width="stretch",
            )

    click_data = streamlit_image_coordinates(
        bg_image,
        key="nitw_pds_schematic_click",
    )

    if click_data and click_data.get("width") and click_data.get("height"):
        nx = click_data["x"] / click_data["width"]
        ny = click_data["y"] / click_data["height"]
        matched = _match_substation(nx, ny)
        if matched:
            st.session_state.selected_sld_substation = matched
        else:
            st.info(
                f"Clicked outside a substation box (x={nx:.2f}, y={ny:.2f}). "
                "Click inside Substation-1 through Substation-6 or select one below."
            )

    sub_names = list(SUBSTATION_SLDS.keys())
    current_sub = st.session_state.selected_sld_substation

    selected_sub = st.selectbox(
        "Active Substation SLD",
        options=sub_names,
        index=sub_names.index(current_sub) if current_sub in sub_names else 0,
    )
    st.session_state.selected_sld_substation = selected_sub

    info = SUBSTATION_SLDS[selected_sub]
    sld_path = Path(info["file"])

    col1, col2, col3 = st.columns([1.5, 1.5, 1])
    col1.metric("Substation", selected_sub)
    col2.metric("Coordinates", str(info["coordinates"]))

    with col3:
        if sld_path.exists():
            st.download_button(
                label=f"Download {sld_path.name}",
                data=sld_path.read_bytes(),
                file_name=sld_path.name,
                mime="image/jpeg",
                width="stretch",
            )

    if not sld_path.exists():
        st.warning(f"SLD image not found at `{sld_path}`.")
        return

    st.image(
        str(sld_path),
        caption=f"{selected_sub} — Single-Line Diagram ({info['voltage']})",
        width="stretch",
    )
