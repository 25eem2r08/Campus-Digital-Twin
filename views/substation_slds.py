from pathlib import Path
from PIL import Image
import pypdfium2 as pdfium
import streamlit as st
from streamlit_image_coordinates import streamlit_image_coordinates

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PDS_PATH = REPO_ROOT / "PDS.pdf"

# Normalized (x_min, y_min, x_max, y_max) boxes on PDS.pdf page 1 (0.0 to 1.0)
SUBSTATION_BOXES: dict[str, tuple[float, float, float, float]] = {
    "Substation 6": (0.005, 0.145, 0.235, 0.495),
    "Substation 5": (0.245, 0.235, 0.455, 0.475),
    "Substation 3": (0.460, 0.245, 0.720, 0.505),
    "Substation 2": (0.735, 0.155, 0.995, 0.500),
    "Substation 1": (0.010, 0.585, 0.375, 0.990),
    "Substation 4": (0.525, 0.655, 0.990, 0.990),
}

SUBSTATION_SLDS: dict[str, dict[str, str | Path]] = {
    "Substation 1": {
        "file": REPO_ROOT / "SS1.pdf",
        "coordinates": "17.981085° N, 79.531361° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 2": {
        "file": REPO_ROOT / "SS2.pdf",
        "coordinates": "17.984763° N, 79.532047° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 3": {
        "file": REPO_ROOT / "SS3.pdf",
        "coordinates": "17.987114° N, 79.533459° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 4": {
        "file": REPO_ROOT / "SS4.pdf",
        "coordinates": "17.984553° N, 79.535008° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 5": {
        "file": REPO_ROOT / "SS5.pdf",
        "coordinates": "17.987329° N, 79.533425° E",
        "voltage": "11 / 0.433 kV",
    },
    "Substation 6": {
        "file": REPO_ROOT / "SS6.pdf",
        "coordinates": "17.987919° N, 79.531577° E",
        "voltage": "11 / 0.433 kV",
    },
}


@st.cache_data
def _render_pdf_page(pdf_path_str: str, page_index: int = 0, scale: float = 1.5) -> Image.Image:
    pdf = pdfium.PdfDocument(pdf_path_str)
    try:
        page = pdf[page_index]
        try:
            bitmap = page.render(scale=scale)
            try:
                return bitmap.to_pil().copy()
            finally:
                bitmap.close()
        finally:
            page.close()
    finally:
        pdf.close()


def _match_substation(nx: float, ny: float) -> str | None:
    for sub_name, (x0, y0, x1, y1) in SUBSTATION_BOXES.items():
        if x0 <= nx <= x1 and y0 <= ny <= y1:
            return sub_name
    return None


def render_substation_slds(pds_path: str | Path = DEFAULT_PDS_PATH) -> None:
    st.header("Power Distribution System & Substation SLDs")

    pdf_file = Path(pds_path)
    if not pdf_file.exists():
        st.error(f"PDS file not found at: {pdf_file}")
        return

    if "selected_sld_substation" not in st.session_state:
        st.session_state.selected_sld_substation = "Substation 1"

    bg_image = _render_pdf_page(str(pdf_file), page_index=0, scale=1.5)

    st.caption("Click any substation block on the NITW Power Distribution System diagram to open its SLD.")
    click_data = streamlit_image_coordinates(
        bg_image,
        key="pds_diagram_click",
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
                "Click inside Sub Station-01 through Sub Station-06 or choose one below."
            )

    sub_names = list(SUBSTATION_SLDS.keys())
    current_sub = st.session_state.selected_sld_substation

    ctrl_col, zoom_col = st.columns([2, 1])
    with ctrl_col:
        selected_sub = st.selectbox(
            "Active Substation SLD",
            options=sub_names,
            index=sub_names.index(current_sub) if current_sub in sub_names else 0,
        )
    with zoom_col:
        render_scale = st.slider("SLD Render Quality", min_value=1.0, max_value=3.0, value=2.0, step=0.5)

    st.session_state.selected_sld_substation = selected_sub

    info = SUBSTATION_SLDS[selected_sub]
    sld_path = Path(info["file"])

    col1, col2 = st.columns(2)
    col1.metric("Substation", selected_sub)
    col2.metric("Coordinates", str(info["coordinates"]))

    if sld_path.exists():
        sld_image = _render_pdf_page(str(sld_path), page_index=0, scale=render_scale)
        st.image(
            sld_image,
            caption=f"{selected_sub} Single-Line Diagram ({info['voltage']})",
            width="stretch",
        )
    else:
        st.warning(f"SLD PDF not found at `{sld_path}`.")
