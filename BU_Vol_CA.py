import base64
import io
import os
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# =====================================================
# CONFIGURATION & EN-TÊTE + ONGLETS FIGÉS
# =====================================================
st.set_page_config(page_title="Simulateur S&OP & CA", page_icon="📈", layout="wide")

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

        :root {
            --bg-obsidian: #051F20;
            --bg-surface: #0B2B26;
            --bg-elevated: #123A34;
            --border-subtle: rgba(142, 182, 155, 0.24);
            --border-accent: rgba(190, 242, 100, 0.50);
            --text-light: #FFFFFF;
            --text-soft: #E6F2EC;
            --text-dark: #000000;
            --accent-mint: #6EE7B7;
            --accent-lime: #BEF264;
            --accent-teal: #14B8A6;
        }

        .stApp,
        .stApp p,
        .stApp div,
        .stApp label,
        .stMarkdown,
        .stMarkdown p,
        h1, h2, h3, h4, h5, h6 {
            color: var(--text-light);
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* Ne pas écraser la police des icônes Material de Streamlit */
        .stApp span:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded):not(.material-icons) {
            color: var(--text-light);
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        [data-testid="stIconMaterial"],
        .material-symbols-rounded,
        .material-icons {
            font-family: 'Material Symbols Rounded', 'Material Icons' !important;
            font-feature-settings: 'liga' 1 !important;
        }

        .stApp {
            background: radial-gradient(circle at 82% 14%, rgba(20, 184, 166, 0.15) 0%, rgba(5, 31, 32, 0.0) 42%),
                        radial-gradient(circle at 12% 88%, rgba(190, 242, 100, 0.07) 0%, rgba(5, 31, 32, 0.0) 45%),
                        linear-gradient(180deg, #04191A 0%, #051F20 52%, #072627 100%);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #072425 0%, #041819 100%);
            border-right: 1px solid var(--border-subtle);
        }

        [data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded):not(.material-icons),
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p {
            color: var(--text-light) !important;
        }

        /* Zones claires : texte en noir (#000000) pour une lisibilité maximale */
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"],
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] span,
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] div,
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] p,
        [data-testid="stFileUploaderDropzone"],
        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] span,
        [data-testid="stFileUploaderDropzone"] div,
        [data-testid="stFileUploaderDropzone"] p,
        [data-baseweb="popover"] *,
        [role="listbox"] *,
        [role="option"] *,
        ul[data-testid="stSelectboxVirtualDropdown"] *,
        .stDateInput input,
        .stTimeInput input {
            color: #000000 !important;
        }

        [data-testid="stFileUploaderDropzone"] {
            background-color: #EAF4EE !important;
            border: 1.5px dashed #147A68 !important;
            border-radius: 14px !important;
        }

        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] small {
            color: #000000 !important;
            font-weight: 600 !important;
            opacity: 1 !important;
        }

        /* Suppression de l'icône/texte 'upload' qui chevauchait le bouton dans la dropzone */
        [data-testid="stFileUploaderDropzone"] [data-testid="stIconMaterial"],
        [data-testid="stFileUploaderDropzone"] .material-symbols-rounded,
        [data-testid="stFileUploaderDropzone"] .material-icons {
            display: none !important;
        }

        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button,
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button *,
        [data-testid="stFileUploaderDropzone"] button,
        [data-testid="stFileUploaderDropzone"] button * {
            background-color: #092927 !important;
            color: #FFFFFF !important;
            border: 1px solid #092927 !important;
        }

        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [role="listbox"],
        ul[data-testid="stSelectboxVirtualDropdown"] {
            background-color: #F2F8F4 !important;
            color: var(--text-dark) !important;
            border-color: #9BB8AA !important;
        }

        [role="option"]:hover,
        [role="option"][aria-selected="true"] {
            background-color: #CFEAD9 !important;
            color: var(--text-dark) !important;
        }

        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div,
        .stNumberInput input,
        .stTextInput input,
        .stTextArea textarea {
            background-color: #092927 !important;
            color: var(--text-light) !important;
            border-color: var(--border-subtle) !important;
            border-radius: 10px !important;
        }

        [data-baseweb="select"] span,
        [data-baseweb="select"] div,
        [data-baseweb="tag"] span {
            color: var(--text-light) !important;
        }

        [data-baseweb="tag"] {
            background-color: rgba(20, 184, 166, 0.24) !important;
            border: 1px solid rgba(110, 231, 183, 0.4) !important;
        }

        [data-testid="stMainBlockContainer"],
        [data-testid="stAppViewBlockContainer"],
        .main .block-container {
            padding-top: 1.25rem !important;
        }
        [data-testid="stHeader"] {
            background: transparent !important;
            height: 2.1rem !important;
        }

        .sop-hero {
            background: linear-gradient(125deg, rgba(11, 43, 38, 0.94) 0%, rgba(5, 31, 32, 0.90) 65%, rgba(20, 184, 166, 0.16) 100%);
            border: 1px solid var(--border-subtle);
            border-radius: 20px;
            padding: 1.4rem 2rem;
            margin-bottom: 1.25rem;
            position: relative;
            overflow: hidden;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.38);
            display: flex;
            align-items: center;
            gap: 1.5rem;
        }

        .sop-hero-logo {
            flex-shrink: 0;
            width: 72px;
            height: 72px;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(190, 242, 100, 0.22), rgba(110, 231, 183, 0.18));
            border: 1.5px solid var(--border-accent);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2.1rem;
            box-shadow: 0 10px 26px rgba(0, 0, 0, 0.30);
        }

        .sop-hero-content {
            flex: 1;
            min-width: 0;
        }

        .sop-eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: var(--accent-mint) !important;
            background: rgba(110, 231, 183, 0.12);
            border: 1px solid rgba(110, 231, 183, 0.30);
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
            margin-bottom: 0.7rem;
        }

        .sop-hero-title {
            font-family: 'Cormorant Garamond', Georgia, serif !important;
            font-size: 2.35rem;
            font-weight: 700;
            line-height: 1.08;
            color: #FFFFFF !important;
            margin: 0 0 0.45rem 0;
            letter-spacing: -0.01em;
        }

        .sop-hero-title em {
            font-style: italic;
            color: var(--accent-mint) !important;
            font-weight: 600;
        }

        .sop-hero-sub {
            color: var(--text-soft) !important;
            font-size: 0.95rem;
            line-height: 1.5;
            margin: 0;
            max-width: 78ch;
        }

        [data-testid="stMetric"] {
            background: linear-gradient(160deg, rgba(13, 49, 44, 0.90) 0%, rgba(7, 30, 31, 0.94) 100%);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 0.95rem 1.1rem;
            box-shadow: 0 10px 26px rgba(0, 0, 0, 0.26);
        }

        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] * {
            color: var(--text-soft) !important;
            font-size: 0.78rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }

        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] * {
            color: #FFFFFF !important;
            font-weight: 700 !important;
            font-size: 1.45rem !important;
        }

        [data-testid="stMetricDelta"],
        [data-testid="stMetricDelta"] > div,
        [data-testid="stMetricDelta"] span,
        [data-testid="stMetricDelta"] svg {
            background-color: rgba(110, 231, 183, 0.16) !important;
            color: #6EE7B7 !important;
            fill: #6EE7B7 !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.5rem;
            background-color: rgba(7, 30, 31, 0.80);
            padding: 0.35rem;
            border-radius: 14px;
            border: 1px solid var(--border-subtle);
            margin-bottom: 1rem;
        }

        .stTabs [data-baseweb="tab"],
        .stTabs [data-baseweb="tab"] * {
            border-radius: 10px;
            color: var(--text-soft) !important;
            font-weight: 600;
        }

        .stTabs [data-baseweb="tab"] {
            padding: 0.55rem 1.1rem;
        }

        .stTabs [aria-selected="true"],
        .stTabs [aria-selected="true"] * {
            background: linear-gradient(135deg, rgba(190, 242, 100, 0.18), rgba(110, 231, 183, 0.16)) !important;
            color: #FFFFFF !important;
            border-color: var(--border-accent) !important;
        }

        /* Tableaux S&OP : fond sombre, police claire, en-tête plus sombre en gras, grilles en vert fluo (#39FF14) */
        .sop-table-wrap {
            max-height: 460px;
            overflow: auto;
            border: 1.5px solid #39FF14;
            border-radius: 12px;
            background-color: #082425;
            margin-bottom: 1rem;
        }

        table.sop-grid-table {
            width: 100%;
            border-collapse: collapse;
            background-color: #082425;
            color: #FFFFFF;
            font-size: 0.85rem;
        }

        table.sop-grid-table thead th {
            position: sticky;
            top: 0;
            z-index: 2;
            background-color: #020C0D !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            text-align: left;
            padding: 0.65rem 0.75rem;
            border: 1px solid #39FF14 !important;
            border-bottom: 2px solid #39FF14 !important;
            white-space: nowrap;
        }

        table.sop-grid-table tbody td {
            background-color: #082425 !important;
            color: #FFFFFF !important;
            padding: 0.52rem 0.75rem;
            border: 1px solid #39FF14 !important;
            white-space: nowrap;
        }

        table.sop-grid-table tbody td.num {
            text-align: right;
            font-variant-numeric: tabular-nums;
        }

        table.sop-grid-table tbody tr:nth-child(even) td {
            background-color: #0C2E30 !important;
            color: #FFFFFF !important;
        }

        table.sop-grid-table tbody tr:hover td {
            background-color: #133F42 !important;
        }

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            border: 1.5px solid #39FF14 !important;
            border-radius: 12px !important;
            background-color: #082425 !important;
        }

        .stAlert,
        .stAlert * {
            color: var(--text-light) !important;
            background-color: rgba(11, 43, 38, 0.85) !important;
            border-color: var(--border-subtle) !important;
        }

        /* Boutons / badges clairs : police foncée (#051F20) */
        button[kind="primary"],
        button[kind="primary"] *,
        .stDownloadButton > button,
        .stDownloadButton > button * {
            color: #051F20 !important;
            font-weight: 700 !important;
        }

        .stDownloadButton > button {
            background: linear-gradient(135deg, #BEF264 0%, #86EFAC 100%) !important;
            border: none !important;
            border-radius: 999px !important;
            padding: 0.6rem 1.4rem !important;
            box-shadow: 0 10px 24px rgba(190, 242, 100, 0.22);
        }

        .stDownloadButton > button:hover {
            filter: brightness(1.05);
            transform: translateY(-1px);
        }

        /* Texte clair lisible uniquement sur les libellés des graphes sans altérer leurs couleurs */
        .js-plotly-plot .gtitle,
        .js-plotly-plot .xtitle,
        .js-plotly-plot .ytitle,
        .js-plotly-plot .legendtext,
        .js-plotly-plot .xtick text,
        .js-plotly-plot .ytick text {
            fill: #FFFFFF !important;
            color: #FFFFFF !important;
        }

        /* Styles spécifiques aux tableaux HTML générés par generer_html_fusionne et generer_html_agences_par_mois */
        .sop-container {
            max-height: 900px;
            overflow-y: auto;
            border: 1.5px solid #39FF14;
            border-radius: 12px;
            font-family: 'Plus Jakarta Sans', 'Segoe UI', Tahoma, sans-serif;
            font-size: 13px;
            background-color: #082425;
        }
        .sop-container table.sop-table {
            width: 100%;
            border-collapse: collapse;
            text-align: right;
            background-color: #082425;
            color: #FFFFFF;
        }
        .sop-container table.sop-table thead th {
            position: sticky;
            top: 0;
            background-color: #020C0D;
            color: #FFFFFF;
            padding: 8px;
            border: 1px solid #39FF14;
            z-index: 2;
            text-align: center;
            font-weight: 700;
        }
        .sop-container table.sop-table td {
            padding: 5px 10px;
            border: 1px solid #39FF14;
            color: #FFFFFF;
        }
        .sop-container .row-total td {
            background-color: #0C2E30;
            font-weight: bold;
            font-size: 14px;
            color: #BEF264;
        }
        .sop-container .row-eco-total td {
            background-color: #0C2E30;
            font-weight: bold;
            font-size: 13px;
            font-style: italic;
            color: #6EE7B7;
        }
        .sop-container .cell-seg-side {
            background-color: #0B2B26;
            color: #BEF264;
            font-weight: bold;
            text-align: center;
            vertical-align: middle;
            font-size: 15px;
            width: 110px;
            border: 1px solid #39FF14;
        }
        .sop-container .row-seg-top td {
            background-color: #123A34;
            color: #6EE7B7;
            font-weight: bold;
            border: 1px solid #39FF14;
        }
        .sop-container .cell-marque-side {
            background-color: #0E2F2C;
            font-weight: bold;
            text-align: center;
            vertical-align: middle;
            width: 130px;
            color: #E6F2EC;
            border: 1px solid #39FF14;
        }
        .sop-container .row-marque-top td {
            background-color: #0E2F2C;
            font-weight: bold;
            color: #E6F2EC;
            border: 1px solid #39FF14;
        }
        .sop-container .cell-sku {
            background-color: #082425;
            text-align: left;
            color: #FFFFFF;
            border: 1px solid #39FF14;
        }
        .sop-container .cell-val {
            background-color: #082425;
            color: #FFFFFF;
            border: 1px solid #39FF14;
        }

        /* Détails agences */
        .ag-container {
            font-family: 'Plus Jakarta Sans', 'Segoe UI', Tahoma, sans-serif;
            font-size: 13px;
            color: #FFFFFF;
        }
        .ag-container details {
            margin-bottom: 5px;
            border: 1px solid #39FF14;
            border-radius: 8px;
            background-color: #082425;
        }
        .ag-container summary {
            padding: 8px 12px;
            background-color: #0C2E30;
            cursor: pointer;
            font-weight: bold;
            color: #BEF264;
            border-bottom: 1px solid #39FF14;
        }
        .ag-container summary:hover {
            background-color: #133F42;
        }
        .ag-container summary::-webkit-details-marker { display: none; }
        .ag-container summary::before {
            content: '▶';
            display: inline-block;
            margin-right: 10px;
            font-size: 10px;
            color: #6EE7B7;
            transition: transform 0.2s;
        }
        .ag-container details[open] > summary::before { transform: rotate(90deg); }
        .ag-container .ag-table {
            width: 100%;
            border-collapse: collapse;
            text-align: right;
            margin-top: 5px;
            color: #FFFFFF;
        }
        .ag-container .ag-table th {
            background-color: #020C0D;
            padding: 6px 10px;
            border: 1px solid #39FF14;
            text-align: center;
            font-weight: 600;
            color: #FFFFFF;
        }
        .ag-container .ag-table td {
            padding: 5px 10px;
            border: 1px solid #39FF14;
            color: #FFFFFF;
        }
        .ag-container .ag-table tr:hover {
            background-color: #133F42;
        }
        .ag-container .ag-row-total td {
            font-weight: bold;
            background-color: #0C2E30;
            color: #BEF264;
        }
    </style>
    <div class="sop-hero">
        <div class="sop-hero-logo">📈</div>
        <div class="sop-hero-content">
            <div class="sop-eyebrow">● Outil de Simulation by Perf_Co ●</div>
            <div class="sop-hero-title">Simulateur <em>croissance</em> (Volume et CA)</div>
            <div class="sop-hero-sub">Evolution volume et CA pour 5 ans (2027 – 2031)</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

ANNEES = ["2027", "2028", "2029", "2030", "2031"]
ANNEES_ALL = ["2026"] + ANNEES
ORDRE_SEGMENTS = ["Alcomix", "BG", "BIERES", "EAUX", "Energy"]

SEGMENT_REAL_MAP = {
    "1-BIERES": "BIERES",
    "BIERES": "BIERES",
    "BIERE": "BIERES",
    "BI": "BIERES",
    "2-BG": "BG",
    "BG": "BG",
    "3-ENERGY": "Energy",
    "ENERGY": "Energy",
    "4-EAUX": "EAUX",
    "EAUX": "EAUX",
    "EAU": "EAUX",
    "5-ALCOMIX": "Alcomix",
    "ALCOMIX": "Alcomix",
}

COULEURS_SEGMENTS = {
    "Alcomix": "#C00000",
    "BG": "#1F4E78",
    "BIERES": "#D97706",
    "EAUX": "#0284C7",
    "Energy": "#15803D",
}

MOIS = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
MOIS_FR_MAP = {
    "janvier": "01", "janv": "01", "jan": "01", "1": "01", "01": "01",
    "février": "02", "fevrier": "02", "févr": "02", "fevr": "02", "fév": "02", "fev": "02", "2": "02", "02": "02",
    "mars": "03", "mar": "03", "3": "03", "03": "03",
    "avril": "04", "avr": "04", "4": "04", "04": "04",
    "mai": "05", "5": "05", "05": "05",
    "juin": "06", "jun": "06", "6": "06", "06": "06",
    "juillet": "07", "juil": "07", "jul": "07", "7": "07", "07": "07",
    "août": "08", "aout": "08", "aoû": "08", "aou": "08", "8": "08", "08": "08",
    "septembre": "09", "sept": "09", "sep": "09", "9": "09", "09": "09",
    "octobre": "10", "oct": "10", "10": "10",
    "novembre": "11", "nov": "11", "11": "11",
    "décembre": "12", "decembre": "12", "déc": "12", "dec": "12", "12": "12",
}

# =====================================================
# BASE DETAILLEE
# =====================================================
detail = [
    ["Alcomix", "Booster", "Booster Appel-Mix 50CL VER", 21855, 26734, 3250, 0.005],
    ["Alcomix", "Booster", "Booster Tornado 50CL VER VER", 15616, 19235, 3250, 0.005],
    ["Alcomix", "BOTA Fresh", "BOTA Fresh 50 cl VER", 1005, 0, 3225, 0.005],
    ["Alcomix", "Racines", "Racines 33 cl VER", 2220, 0, 2170, 0.0033],
    ["BG", "Caprice", "Caprice Ananas 100 cl VER", 4386, 4610, 2180, 0.01],
    ["BG", "Caprice", "Caprice Ananas 150 cl PET", 22050, 23158, 3650, 0.015],
    ["BG", "Caprice", "Caprice Ananas 30 cl VER", 4496, 4677, 875, 0.003],
    ["BG", "Caprice", "Caprice Bonbon Anglais 100 cl VER", 57580, 57945, 2180, 0.01],
    ["BG", "Caprice", "Caprice Bonbon Anglais 150 cl PET", 308042, 311525, 3650, 0.015],
    ["BG", "Caprice", "Caprice Bonbon Anglais 20L FUT", 79, 79, 54170, 0.2],
    ["BG", "Caprice", "Caprice Bonbon Anglais 30 cl VER", 41261, 41451, 875, 0.003],
    ["BG", "Caprice", "Caprice Bonbon Anglais 33 cl CAN", 4990, 5875, 1850, 0.0033],
    ["BG", "Caprice", "Caprice Bonbon Anglais 35 cl PET", 19424, 20120, 1080, 0.0035],
    ["BG", "Caprice", "Caprice Bonbon Anglais 50 cl PET", 137932, 143366, 1465, 0.005],
    ["BG", "Caprice", "Caprice Grenadine 100 cl VER", 11739, 12276, 2180, 0.01],
    ["BG", "Caprice", "Caprice Grenadine 150 cl PET", 34088, 35514, 3650, 0.015],
    ["BG", "Caprice", "Caprice Grenadine 30 cl VER", 4720, 4993, 875, 0.003],
    ["BG", "Caprice", "Caprice Grenadine 33 cl CAN", 2897, 3449, 1850, 0.0033],
    ["BG", "Caprice", "Caprice Grenadine 35 cl PET", 1886, 3344, 1080, 0.0035],
    ["BG", "Caprice", "Caprice Grenadine 50 cl PET", 11792, 13307, 1465, 0.005],
    ["BG", "Caprice", "Caprice Orange 100 cl VER", 33262, 34729, 2180, 0.01],
    ["BG", "Caprice", "Caprice Orange 150 cl PET", 161382, 178106, 3650, 0.015],
    ["BG", "Caprice", "Caprice Orange 20L FUT", 75, 76, 54170, 0.2],
    ["BG", "Caprice", "Caprice Orange 30 cl VER", 26172, 26994, 875, 0.003],
    ["BG", "Caprice", "Caprice Orange 33 cl CAN", 3875, 4631, 1850, 0.0033],
    ["BG", "Caprice", "Caprice Orange 35 cl PET", 5943, 9585, 1080, 0.0035],
    ["BG", "Caprice", "Caprice Orange 50 cl PET", 59297, 65206, 1465, 0.005],
    ["BG", "Caprice", "Caprice Pomme 100 cl VER", 958, 0, 2180, 0.01],
    ["BG", "Caprice", "Caprice Pomme 150 cl PET", 4128, 0, 3650, 0.015],
    ["BG", "Caprice", "Caprice Pomme 30 cl VER", 1595, 0, 875, 0.003],
    ["BG", "Caprice", "Caprice Pomme 50 cl PET", 0, 0, 0, 0.005],
    ["BG", "Tonic", "Tonic 100 cl VER", 7958, 8478, 2180, 0.01],
    ["BG", "Tonic", "Tonic 30 cl VER", 17921, 19004, 875, 0.003],
    ["BG", "World Cola", "World Cola 100cl VER", 4368, 4555, 2180, 0.01],
    ["BG", "World Cola", "World Cola 100cl WOCO VER", 24276, 25066, 2180, 0.01],
    ["BG", "World Cola", "World Cola 150cl PET", 100927, 101555, 3650, 0.015],
    ["BG", "World Cola", "World Cola 30cl VER", 1967, 2059, 875, 0.003],
    ["BG", "World Cola", "World Cola 30cl WOCO VER", 26387, 27082, 875, 0.003],
    ["BG", "World Cola", "World Cola 33 cl CAN", 2832, 3169, 1850, 0.0033],
    ["BG", "World Cola", "World Cola 35cl PET", 6866, 8792, 1080, 0.0035],
    ["BG", "World Cola", "World Cola 50cl PET", 54263, 53936, 1465, 0.005],
    ["BG", "World Cola", "World Cola 20L FUT", 281, 278, 54170, 0.2],
    ["BIERES", "Beaufort", "Beaufort 33 CL CAN", 13986, 14655, 3800, 0.0033],
    ["BIERES", "Beaufort", "Beaufort 33CL VER", 34851, 36111, 2900, 0.0033],
    ["BIERES", "FRESH", "FRESH 33 cl CAN", 3254, 3771, 2650, 0.0033],
    ["BIERES", "FRESH", "FRESH 33 cl EXPORT CAN", 25, 0, 2107, 0.0033],
    ["BIERES", "FRESH", "THB Fresh 33 cl VER", 1881, 2053, 1900, 0.0033],
    ["BIERES", "FRESH", "THB Fresh 65 cl VER", 35712, 38205, 3000, 0.0065],
    ["BIERES", "Gold", "Gold 8 50 cl CAN", 1159, 1245, 4500, 0.005],
    ["BIERES", "Gold", "Gold 8 50 cl VER", 8661, 9342, 3200, 0.005],
    ["BIERES", "Gold", "Gold Blanche 33cl VER", 24605, 26461, 2580, 0.0033],
    ["BIERES", "Gold", "Gold Blanche 50 cl CAN", 43538, 46334, 4500, 0.005],
    ["BIERES", "Gold", "Gold Blanche 50 cl VER", 92121, 101303, 3200, 0.005],
    ["BIERES", "Gold", "Gold Amigo 33cl VER", 1463, 0, 2575, 0.0033],
    ["BIERES", "Gold", "Gold Blonde 50 cl CAN", 8531, 9402, 4500, 0.005],
    ["BIERES", "Gold", "Gold Blonde 50 cl VER", 15872, 17066, 3200, 0.005],
    ["BIERES", "Gold", "Gold Blonde 65 cl VER", 58077, 60555, 360
