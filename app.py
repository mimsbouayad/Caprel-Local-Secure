import base64
import re
from pathlib import Path
from typing import Optional, List, Dict

import pandas as pd
from pandas.io.formats.style import Styler
import streamlit as st

# ---------------------------------------------------------
# BASIC CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="Caprel LocalSecure",
    page_icon="🫒",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
CLIENTS_FILE = BASE_DIR / "clients.csv"
ORDERS_FILE = BASE_DIR / "commandes.csv"
CAPREL_HTML_FILE = BASE_DIR / "téléchargement.htm"
LOGIN_LOGO_FILE = BASE_DIR / "Logo Caprel.png"  # your logo


# ---------------------------------------------------------
# LOGO HELPERS
# ---------------------------------------------------------
def find_logo_file() -> Optional[Path]:
    priority = [
        BASE_DIR / "assets" / "caprel-logo.png",
        BASE_DIR / "assets" / "caprel-logo.svg",
        BASE_DIR / "Logo Caprel.png",
        BASE_DIR / "Logo 2.png",
        BASE_DIR / "caprel-logo.png",
        BASE_DIR / "caprel-logo.svg",
    ]
    for c in priority:
        if c.exists():
            return c

    assets_dir = BASE_DIR / "assets"
    patterns = ("*logo*.png", "*logo*.svg", "*logo*.jpg", "*logo*.jpeg")
    if assets_dir.exists():
        for p in patterns:
            files = sorted(assets_dir.glob(p))
            if files:
                return files[0]

    return None


def encode_logo_data_uri(path: Optional[Path]) -> str:
    if path is None or not path.exists():
        return ""
    data = base64.b64encode(path.read_bytes()).decode()
    suffix = path.suffix.lower()
    if suffix == ".svg":
        mime = "image/svg+xml"
    elif suffix in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    else:
        mime = "image/png"
    return f"data:{mime};base64,{data}"


LOGO_FILE = find_logo_file()
LOGO_DATA_URI = encode_logo_data_uri(LOGO_FILE)


def extract_url_from_html(keyword: str) -> Optional[str]:
    if not CAPREL_HTML_FILE.exists():
        return None
    text = CAPREL_HTML_FILE.read_text(encoding="utf-8", errors="ignore")

    pattern = re.compile(r'["\'](https?://[^"\']*' + re.escape(keyword) + r'[^"\']*)["\']', re.I)
    match = pattern.search(text)
    if match:
        return match.group(1)

    pattern_url = re.compile(r'url\((https?://[^)]+)\)', re.I)
    for url in pattern_url.findall(text):
        if keyword.lower() in url.lower():
            return url

    return None


CAPREL_LOGO_URL = extract_url_from_html("caprel-sombra") or extract_url_from_html("caprel")
CAPREL_HERO_URL = extract_url_from_html("destacado") or CAPREL_LOGO_URL


# ---------------------------------------------------------
# STATIC DATA
# ---------------------------------------------------------
CATALOG_TEMPLATE: List[Dict] = [
    {"produit": "Premium extra olive oil", "categorie": "Olives & Oils", "reference": "CAP-OLV-01", "prix": 18.4, "stock": 860, "delai": "48h"},
    {"produit": "Signature brined capers", "categorie": "Capers", "reference": "CAP-CAP-05", "prix": 9.8, "stock": 540, "delai": "72h"},
    {"produit": "Green tapenade", "categorie": "Specialties", "reference": "CAP-TAP-02", "prix": 12.1, "stock": 320, "delai": "24h"},
    {"produit": "Rosemary infused oil", "categorie": "Specialties", "reference": "CAP-INF-04", "prix": 21.0, "stock": 270, "delai": "72h"},
]

MESSAGES_TEMPLATE: List[Dict] = [
    {"message_id": "MSG001", "client_id": "C001", "sujet": "Credit limit adjustment", "message": "Could you temporarily increase my credit limit?", "statut": "Open", "reponse": ""},
    {"message_id": "MSG002", "client_id": "C002", "sujet": "Delivery issue", "message": "Shipment from November 5th has not arrived.", "statut": "In progress", "reponse": ""},
]

LANGUAGE_PACKS = {
    "en": {
        "hero_subtitle": "Digital workspace built for Caprel to manage clients, credit, orders, and secure communication.",
        "secure_signin": "Secure sign-in",
        "username": "Username",
        "password": "Password",
        "remember": "Remember this device",
        "signin_button": "Sign in",
        "supplier_success": "Welcome back, Caprel team.",
        "client_success": "Client login successful.",
        "error_invalid": "Incorrect username or password.",
    },
    "fr": {
        "hero_subtitle": "Espace numérique Caprel pour piloter clients, crédit, commandes et communication sécurisée.",
        "secure_signin": "Connexion sécurisée",
        "username": "Identifiant",
        "password": "Mot de passe",
        "remember": "Mémoriser cet appareil",
        "signin_button": "Se connecter",
        "supplier_success": "Bienvenue Caprel.",
        "client_success": "Connexion client réussie.",
        "error_invalid": "Identifiants incorrects.",
    },
    "es": {
        "hero_subtitle": "Plataforma digital de Caprel para gestionar clientes, crédito, pedidos y comunicación segura.",
        "secure_signin": "Acceso seguro",
        "username": "Usuario",
        "password": "Contraseña",
        "remember": "Recordar este dispositivo",
        "signin_button": "Iniciar sesión",
        "supplier_success": "Bienvenido, equipo Caprel.",
        "client_success": "Acceso correcto.",
        "error_invalid": "Usuario o contraseña incorrectos.",
    },
}

LANGUAGE_OPTIONS = {"English": "en", "Français": "fr", "Español": "es"}


# ---------------------------------------------------------
# DATA LOADING
# ---------------------------------------------------------
@st.cache_data(ttl=180)
def load_clients(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


@st.cache_data(ttl=180)
def load_orders(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


clients = load_clients(CLIENTS_FILE)
orders = load_orders(ORDERS_FILE)


def refresh_datasets():
    global clients, orders
    load_clients.clear()
    load_orders.clear()
    clients = load_clients(CLIENTS_FILE)
    orders = load_orders(ORDERS_FILE)


# ---------------------------------------------------------
# BRAND STYLE FOR DASHBOARD (NOT LOGIN)
# ---------------------------------------------------------
def inject_brand_style():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600&family=Inter:wght@400;600&display=swap');

        :root {
            --brand-dark: #0f3d3e;
            --brand-mid: #1f5f5b;
            --brand-light: #ffffff;
            --surface: #f6f8f7;
            --card: #ffffff;
        }

        .stApp header { background: transparent; }

        [data-testid="stAppViewContainer"] > .main {
            padding-top: 1rem;
        }

        .block-container {
            padding: 1.5rem 2.4rem 3rem;
            max-width: 1200px;
        }

        h1, h2, h3, h4 {
            font-family: "Space Grotesk", "Inter", sans-serif;
            color: var(--brand-dark);
        }

        .card {
            background: var(--card);
            border-radius: 26px;
            padding: 1.4rem 1.6rem;
            border: 1px solid rgba(15,61,62,0.08);
            box-shadow: 0 15px 45px rgba(5,41,38,0.08);
        }

        [data-testid="stSidebar"] {
            background: #0f3d3e !important;
            color: #eef6f4 !important;
            border-right: 1px solid rgba(255,255,255,0.08);
            box-shadow: 6px 0 40px rgba(0,0,0,0.15);
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: white !important;
        }

        [data-testid="stSidebar"] [role="radiogroup"] > label {
            border-radius: 18px;
            padding: 0.75rem 1rem 0.75rem 2.8rem;
            margin-bottom: 0.45rem;
            border: 1px solid rgba(255,255,255,0.15);
            color: white;
            font-weight: 500;
            position: relative;
            transition: 0.2s ease;
        }

        [data-testid="stSidebar"] [role="radiogroup"] > label:hover {
            background: rgba(255,255,255,0.10);
            transform: translateX(4px);
        }

        [data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(1)::before { content: "🏠"; }
        [data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(2)::before { content: "📦"; }
        [data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(3)::before { content: "➕"; }
        [data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(4)::before { content: "👥"; }
        [data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(5)::before { content: "🗂️"; }
        [data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(6)::before { content: "💬"; }
        [data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(7)::before { content: "⏻"; }

        div[data-testid="metric-container"] {
            border-radius: 22px;
            padding: 1.1rem 1.2rem;
            border: 1px solid rgba(15,61,62,0.08);
            background: white;
            box-shadow: 0 12px 30px rgba(15,61,62,0.12);
        }

        div[data-testid="stDataFrame"] {
            border-radius: 24px;
            border: 1px solid rgba(15,61,62,0.08);
            box-shadow: 0 18px 40px rgba(14,41,39,0.08);
        }

        .timeline-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.8rem 1rem;
            border-radius: 16px;
            border: 1px solid rgba(15,61,62,0.08);
            margin-bottom: 0.5rem;
            background: white;
            box-shadow: 0 10px 25px rgba(5,41,38,0.08);
        }

        .status-pill {
            display: inline-flex;
            align-items: center;
            padding: 0.2rem 0.9rem;
            border-radius: 999px;
            font-weight: 600;
            text-transform: capitalize;
            font-size: 0.85rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# FORMATTERS / STYLERS
# ---------------------------------------------------------
def logo_markup(width: int = 140) -> str:
    if CAPREL_LOGO_URL:
        return f'<img src="{CAPREL_LOGO_URL}" width="{width}" alt="Caprel logo" />'
    if LOGO_DATA_URI:
        return f'<img src="{LOGO_DATA_URI}" width="{width}" alt="Caprel logo" />'
    return "<strong>Caprel</strong>"


def format_currency(value: float) -> str:
    return f"{value:,.0f} €".replace(",", " ")


STATUS_COLORS = {
    "approved": ("#d7f5ea", "#0f3d3e"),
    "pending": ("#fff1cc", "#7a4a00"),
    "rejected": ("#ffe3df", "#7b1b0f"),
    "default": ("#e3edf1", "#0f3d3e"),
}


def _status_key(value: str) -> str:
    text = str(value or "").lower()
    if any(word in text for word in ("approve", "valid")):
        return "approved"
    if any(word in text for word in ("pending", "progress", "open", "en cours", "ouvert")):
        return "pending"
    if any(word in text for word in ("reject", "blocked", "refus")):
        return "rejected"
    return "default"


def _status_style(value: str) -> str:
    bg, fg = STATUS_COLORS.get(_status_key(value), STATUS_COLORS["default"])
    return (
        f"background-color: {bg}; color: {fg}; border-radius: 999px;"
        "padding: 2px 12px; font-weight: 600; text-transform: capitalize;"
    )


def format_status_pill(value: str) -> str:
    key = _status_key(value)
    return f"<span class='status-pill status-{key}'>{value}</span>"


def stylize_table(df: pd.DataFrame, status_column: str = "statut") -> Styler:
    styler = df.style.hide(axis="index")
    if status_column in df.columns:
        styler = styler.applymap(_status_style, subset=[status_column])
    return styler


def compute_risk_alerts() -> List[Dict]:
    alerts: List[Dict] = []
    risky_clients = clients[clients["solde_actuel"] > clients["plafond_credit"]]
    for _, row in risky_clients.iterrows():
        alerts.append(
            {
                "title": f"{row['nom_client']} exceeds the limit",
                "description": f"Overage of {format_currency(row['solde_actuel'] - row['plafond_credit'])}.",
            }
        )
    overdue_orders = orders[
        orders["statut"].str.contains("retard|late|overdue", case=False, na=False)
    ]
    for _, row in overdue_orders.iterrows():
        alerts.append(
            {
                "title": f"Order {row['commande_id']} is overdue",
                "description": f"{row['client_id']} awaiting {format_currency(row['montant'])}",
            }
        )
    return alerts[:4]


def render_timeline(df: pd.DataFrame, max_items: int = 6):
    subset = df.sort_values("date", ascending=False).head(max_items)
    for _, row in subset.iterrows():
        st.markdown(
            f"""
            <div class="timeline-row">
                <div><strong>{row['date']}</strong> · {row['commande_id']} · {row['client_id']}</div>
                <div>{format_status_pill(row['statut'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------
# SESSION STATE + IN-MEMORY TABLES
# ---------------------------------------------------------
def ensure_session_state():
    defaults = {
        "logged_in": False,
        "role": None,
        "username": None,
        "language": "en",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


ensure_session_state()

if "catalog_df" not in st.session_state:
    st.session_state.catalog_df = pd.DataFrame(CATALOG_TEMPLATE)

if "messages_df" not in st.session_state:
    st.session_state.messages_df = pd.DataFrame(MESSAGES_TEMPLATE)


def get_catalog_df() -> pd.DataFrame:
    return st.session_state.catalog_df.copy()


def set_catalog_df(df: pd.DataFrame):
    st.session_state.catalog_df = df.reset_index(drop=True)


def get_messages_df() -> pd.DataFrame:
    return st.session_state.messages_df.copy()


def set_messages_df(df: pd.DataFrame):
    st.session_state.messages_df = df.reset_index(drop=True)


def add_client_message(client_id: str, sujet: str, message: str):
    df = get_messages_df()
    new_id = f"MSG{len(df) + 1:03d}"
    new_row = {
        "message_id": new_id,
        "client_id": client_id,
        "sujet": sujet,
        "message": message,
        "statut": "Ouvert",
        "reponse": "",
    }
    set_messages_df(pd.concat([df, pd.DataFrame([new_row])], ignore_index=True))


# ---------------------------------------------------------
# SHARED COMPONENTS
# ---------------------------------------------------------
def render_page_header(title: str, description: str):
    st.markdown(
        f"""
        <div class="card" style="margin-bottom: 1.5rem;">
            <h2 style="margin-bottom:0.3rem;">{title}</h2>
            <p style="margin:0; opacity: 0.9;">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# PREMIUM LOGIN PAGE (NO WHITE BOX)
# ---------------------------------------------------------
def login_page():
    # Language selector (top small)
    option_labels = list(LANGUAGE_OPTIONS.keys())
    current_label = next(
        (label for label, code in LANGUAGE_OPTIONS.items() if code == st.session_state.language),
        option_labels[0],
    )
    selected_label = st.selectbox(
        "Language / Langue / Idioma",
        option_labels,
        index=option_labels.index(current_label),
    )
    selected_code = LANGUAGE_OPTIONS[selected_label]
    st.session_state.language = selected_code
    copy = LANGUAGE_PACKS[selected_code]

    st.markdown(
        """
        <style>
        body, .stApp {
            background: radial-gradient(circle at top, #145a56 0%, #071c1c 55%, #020808 100%) !important;
            color: #f8ffff !important;
            font-family: "Inter", sans-serif;
        }

        [data-testid="stAppViewContainer"] > .main {
            padding-top: 0 !important;
        }

        .login-shell {
            min-height: 92vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .login-card {
            width: min(520px, 92vw);
            padding: 40px 48px 36px;
            border-radius: 28px;
            background: rgba(6, 20, 20, 0.86);
            box-shadow: 0 26px 80px rgba(0, 0, 0, 0.58);
            border: 1px solid rgba(171, 234, 214, 0.30);
            backdrop-filter: blur(20px);
            animation: fadeIn 0.9s ease forwards;
        }

        .login-logo {
            text-align: center;
            margin-bottom: 20px;
        }

        .login-title {
            font-size: 2.1rem;
            font-weight: 700;
            text-align: center;
            margin-bottom: 6px;
        }

        .login-subtitle {
            text-align: center;
            font-size: 0.98rem;
            opacity: 0.9;
            margin-bottom: 28px;
        }

        .login-heading-small {
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 8px;
        }

        .stTextInput input {
            background: rgba(255, 255, 255, 0.96) !important;
            border-radius: 14px !important;
            padding: 12px 14px !important;
            border: 1px solid #d3e7de !important;
            color: #0f3d3e !important;
            font-size: 0.96rem !important;
        }

        .stTextInput input:focus {
            border: 1px solid #1f5f5b !important;
            box-shadow: 0 0 0 2px rgba(31, 95, 91, 0.28);
        }

        .stCheckbox label {
            font-size: 0.86rem;
        }

        .stButton button {
            width: 100%;
            border-radius: 999px;
            padding: 10px 20px;
            background: linear-gradient(100deg, #e6fff5, #bdf5dc);
            color: #082524;
            font-weight: 700;
            border: none;
            box-shadow: 0 22px 55px rgba(0, 0, 0, 0.45);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }

        .stButton button:hover {
            transform: translateY(-2px);
            box-shadow: 0 32px 70px rgba(0, 0, 0, 0.65);
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(22px); }
            to { opacity: 1; transform: translateY(0); }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='login-shell'><div class='login-card'>", unsafe_allow_html=True)

    # Logo (centered)
    if LOGIN_LOGO_FILE.exists():
        st.markdown("<div class='login-logo'>", unsafe_allow_html=True)
        st.image(str(LOGIN_LOGO_FILE), width=180)
        st.markdown("</div>", unsafe_allow_html=True)

    # Titles
    st.markdown(
        f"<div class='login-title'>Caprel LocalSecure</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='login-subtitle'>{copy['hero_subtitle']}</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div class='login-heading-small'>{copy['secure_signin']}</div>",
        unsafe_allow_html=True,
    )

    # Form
    with st.form("login_form"):
        username = st.text_input(copy["username"])
        password = st.text_input(copy["password"], type="password")
        remember = st.checkbox(copy["remember"])
        submitted = st.form_submit_button(copy["signin_button"])

    if submitted:
        if username == "admin" and password == "admin":
            st.session_state.logged_in = True
            st.session_state.role = "supplier"
            st.session_state.username = username
            if remember:
                st.session_state["remember_me"] = True
            st.success(copy["supplier_success"])
            st.rerun()
        elif username.startswith("client") and password == "123":
            st.session_state.logged_in = True
            st.session_state.role = "client"
            st.session_state.username = username
            st.success(copy["client_success"])
            st.rerun()
        else:
            st.error(copy["error_invalid"])

    st.markdown("</div></div>", unsafe_allow_html=True)


# ---------------------------------------------------------
# SUPPLIER PAGES
# ---------------------------------------------------------
def supplier_dashboard():
    render_page_header(
        "Supplier cockpit",
        "360° visibility across client accounts, sensitive orders, and priority actions.",
    )

    total_clients = len(clients)
    encours = clients["solde_actuel"].sum()
    moyenne = clients["solde_actuel"].mean()
    pending = len(orders[orders["statut"].str.contains("Pending|En cours", case=False, na=False)])
    over_limit = int((clients["solde_actuel"] > clients["plafond_credit"]).sum())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Clients actifs", total_clients)
    col2.metric("Encours global", format_currency(encours))
    col3.metric("Encours moyen", format_currency(moyenne))
    col4.metric("Commandes ouvertes", pending)

    st.markdown("### Risk alerts")
    alerts = compute_risk_alerts()
    if alerts:
        for alert in alerts:
            st.markdown(
                f"<div class='card'><strong>{alert['title']}</strong><br>{alert['description']}</div>",
                unsafe_allow_html=True,
            )
    else:
        st.success("No critical alerts detected.")

    col_a, col_b = st.columns((1.4, 1))
    with col_a:
        st.markdown("### Recent orders")
        recent = orders.sort_values("date", ascending=False).head(8).copy()
        if not recent.empty:
            recent["montant"] = recent["montant"].apply(format_currency)
        st.dataframe(stylize_table(recent), use_container_width=True)
    with col_b:
        st.markdown("### Activity timeline & follow-ups")
        render_timeline(orders)
        with st.form("relance_form"):
            client = st.selectbox("Client to follow up", clients["client_id"])
            msg = st.text_area("Message")
            send = st.form_submit_button("Schedule reminder")
        if send and msg.strip():
            add_client_message(client, "Supplier follow-up", msg)
            st.success("Reminder scheduled and stored.")

    st.markdown("### Credit surveillance")
    risky = clients.copy()
    risky["ratio"] = risky["solde_actuel"] / risky["plafond_credit"]
    risky = risky.sort_values("ratio", ascending=False).head(6)
    for _, row in risky.iterrows():
        st.write(f"**{row['nom_client']}** – {format_currency(row['solde_actuel'])}")
        st.progress(min(row["ratio"], 1.0))
    st.info(f"{over_limit} clients already exceed their credit limit.")

    st.markdown("### Exposure by city")
    exposure = clients.groupby("ville")["solde_actuel"].sum().sort_values(ascending=False)
    if not exposure.empty:
        st.bar_chart(exposure)

    st.markdown("### Quick client search")
    search_term = st.text_input("Search by client name, city, or status")
    filtered = clients.copy()
    if search_term:
        mask = (
            filtered["nom_client"].str.contains(search_term, case=False, na=False)
            | filtered["ville"].str.contains(search_term, case=False, na=False)
            | filtered["statut"].str.contains(search_term, case=False, na=False)
        )
        filtered = filtered[mask]
    st.dataframe(stylize_table(filtered), use_container_width=True)


def supplier_new_order():
    global orders
    render_page_header(
        "New order",
        "Create a client order and synchronize every Caprel team instantly.",
    )

    with st.form("new_order_form", clear_on_submit=True):
        client_id = st.selectbox("Client", clients["client_id"])
        amount = st.number_input("Order amount (€)", min_value=0.0, step=100.0)
        notes = st.text_area("Internal notes")
        submitted = st.form_submit_button("Save order")

    if submitted:
        new_id = f"CMD{len(orders) + 1:03d}"
        new_order = {
            "commande_id": new_id,
            "client_id": client_id,
            "date": pd.Timestamp.now().strftime("%Y-%m-%d"),
            "montant": amount,
            "statut": "Pending",
            "notes": notes,
        }
        orders = pd.concat([orders, pd.DataFrame([new_order])], ignore_index=True)
        orders.to_csv(ORDERS_FILE, index=False)
        refresh_datasets()
        st.success("Order saved and routed for validation.")


def supplier_orders():
    render_page_header(
        "Order book",
        "Approve, reject, and export every order in real time.",
    )

    pending_orders = orders[
        orders["statut"].str.contains("Pending|En cours|In progress", case=False, na=False)
    ]
    st.subheader("Approval workflow")
    if pending_orders.empty:
        st.success("No orders waiting for validation.")
    else:
        with st.form("order_approval_form"):
            options = [
                f"{row.commande_id} — {row.client_id} ({format_currency(row.montant)})"
                for row in pending_orders.itertuples()
            ]
            selection = st.selectbox("Order to review", options)
            decision = st.radio("Decision", ["Approve", "Reject"], horizontal=True)
            note = st.text_area("Internal note")
            approve = st.form_submit_button("Save decision")
        if approve and selection:
            cmd_id = selection.split(" — ")[0]
            new_status = "Approved" if decision == "Approve" else "Rejected"
            orders.loc[orders["commande_id"] == cmd_id, "statut"] = new_status
            orders.loc[orders["commande_id"] == cmd_id, "notes"] = note
            orders.to_csv(ORDERS_FILE, index=False)
            refresh_datasets()
            st.success(f"Order {cmd_id} set to {new_status}.")

    st.subheader("Full order book")
    status_options = sorted(orders["statut"].unique())
    col1, col2 = st.columns(2)
    with col1:
        selected_status = st.multiselect("Statuts", status_options)
    with col2:
        selected_clients = st.multiselect("Clients", sorted(orders["client_id"].unique()))

    dataset = orders.copy()
    if selected_status:
        dataset = dataset[dataset["statut"].isin(selected_status)]
    if selected_clients:
        dataset = dataset[dataset["client_id"].isin(selected_clients)]

    st.dataframe(stylize_table(dataset), use_container_width=True)
    st.download_button(
        "Export orders",
        dataset.to_csv(index=False).encode("utf-8"),
        file_name="commandes_caprel.csv",
        mime="text/csv",
    )


def supplier_clients():
    render_page_header(
        "Client management",
        "View accounts, adjust limits, and export the portfolio.",
    )

    st.dataframe(stylize_table(clients), use_container_width=True)
    st.download_button(
        "Export clients",
        clients.to_csv(index=False).encode("utf-8"),
        file_name="clients_caprel.csv",
        mime="text/csv",
    )

    st.markdown("### Adjust credit limit")
    with st.form("credit_adjust_form"):
        selected = st.selectbox(
            "Client",
            [f"{row.client_id} — {row.nom_client}" for row in clients.itertuples()],
        )
        new_limit = st.number_input("New limit (€)", min_value=0.0, step=500.0)
        justification = st.text_area("Justification")
        submit_adjust = st.form_submit_button("Apply change")
    if submit_adjust:
        client_id = selected.split(" — ")[0]
        clients.loc[clients["client_id"] == client_id, "plafond_credit"] = new_limit
        clients.loc[clients["client_id"] == client_id, "notes"] = justification
        clients.to_csv(CLIENTS_FILE, index=False)
        refresh_datasets()
        st.success(f"Credit limit updated for {client_id}.")

    st.markdown("### Update status")
    with st.form("status_form"):
        selected_stat = st.selectbox("Client", clients["client_id"], key="status_client")
        new_status = st.selectbox("Status", ["OK", "MONITORING", "BLOCKED"])
        status_submit = st.form_submit_button("Update status")
    if status_submit:
        clients.loc[clients["client_id"] == selected_stat, "statut"] = new_status
        clients.to_csv(CLIENTS_FILE, index=False)
        refresh_datasets()
        st.success(f"{selected_stat} marked as {new_status}.")


def supplier_catalog():
    render_page_header(
        "Product catalog",
        "Keep Caprel's offering up to date and highlight new items.",
    )

    catalog_df = get_catalog_df()
    edited = st.data_editor(
        catalog_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
    )
    if st.button("Save catalog"):
        set_catalog_df(edited)
        st.success("Catalog updated.")

    st.markdown("### Add a new item")
    with st.form("add_product_form"):
        produit = st.text_input("Product name")
        categorie = st.selectbox(
            "Category",
            ["Olives & Oils", "Capers", "Specialties", "Other"],
        )
        reference = st.text_input("SKU / reference")
        prix = st.number_input("Price (€)", min_value=0.0, step=0.5)
        stock = st.number_input("Available stock", min_value=0, step=10)
        delai = st.selectbox("Lead time", ["24h", "48h", "72h"])
        add_product = st.form_submit_button("Add product")
    if add_product and produit and reference:
        new_row = {
            "produit": produit,
            "categorie": categorie,
            "reference": reference,
            "prix": prix,
            "stock": stock,
            "delai": delai,
        }
        set_catalog_df(pd.concat([edited, pd.DataFrame([new_row])], ignore_index=True))
        st.success(f"{produit} added to the catalog.")


def supplier_messages():
    render_page_header(
        "Communication center",
        "Monitor client messages, respond quickly, and keep the thread archived.",
    )

    messages_df = get_messages_df()
    st.dataframe(stylize_table(messages_df), use_container_width=True)

    pending_statuses = ["Ouvert", "En cours", "Open", "In progress"]
    pending = messages_df[messages_df["statut"].isin(pending_statuses)]
    if pending.empty:
        st.success("No messages waiting for a response.")
        return

    with st.form("respond_form"):
        selected = st.selectbox(
            "Select a message",
            [f"{row.message_id} — {row.client_id} — {row.sujet}" for row in pending.itertuples()],
        )
        response = st.text_area("Response")
        new_status = st.selectbox("Status", ["In progress", "Resolved"])
        submit_response = st.form_submit_button("Send response")
    if submit_response and response.strip():
        msg_id = selected.split(" — ")[0]
        messages_df.loc[messages_df["message_id"] == msg_id, "reponse"] = response
        messages_df.loc[messages_df["message_id"] == msg_id, "statut"] = new_status
        set_messages_df(messages_df)
        st.success("Reply logged and sent.")


# ---------------------------------------------------------
# CLIENT PAGES
# ---------------------------------------------------------
def client_profile():
    username = st.session_state.username or "client1"
    client_id = "C00" + username[-1]
    data = clients[clients["client_id"] == client_id]
    if data.empty:
        st.error("Client introuvable.")
        return
    record = data.iloc[0]

    render_page_header(
        "My Caprel space",
        "Review your limits, company profile, and message Caprel directly.",
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Credit limit", format_currency(record["plafond_credit"]))
    col2.metric("Current balance", format_currency(record["solde_actuel"]))
    col3.metric("Status", record["statut"])

    progress = min(record["solde_actuel"] / record["plafond_credit"], 1.0)
    st.progress(progress)

    st.markdown(
        f"""
        <div class="card">
            <strong>{record['nom_client']}</strong><br>
            City: {record['ville']}<br>
            Client ID: {record['client_id']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.download_button(
        "Download my profile",
        data.to_csv(index=False).encode("utf-8"),
        file_name=f"caprel_{record['client_id']}.csv",
        mime="text/csv",
    )

    st.markdown("### Message Caprel")
    with st.form("client_message"):
        sujet = st.text_input("Subject")
        message = st.text_area("Your message")
        send = st.form_submit_button("Send message")
    if send and sujet and message.strip():
        add_client_message(client_id, sujet, message)
        st.success("Message sent. Your account manager will reply shortly.")

    st.markdown("### Recommended products")
    recos = get_catalog_df().sort_values("stock", ascending=False).head(3)
    st.dataframe(stylize_table(recos), use_container_width=True)


def client_orders():
    render_page_header(
        "My orders",
        "Track every order, export your history, and stay informed.",
    )
    username = st.session_state.username or "client1"
    client_id = "C00" + username[-1]
    user_orders = orders[orders["client_id"] == client_id]
    if user_orders.empty:
        st.info("No orders recorded yet.")
        return

    status_filter = st.selectbox(
        "Filter by status",
        options=["All"] + sorted(user_orders["statut"].unique()),
    )
    display_df = user_orders.copy()
    if status_filter != "All":
        display_df = display_df[display_df["statut"] == status_filter]

    display_df["montant"] = display_df["montant"].apply(format_currency)
    st.dataframe(stylize_table(display_df), use_container_width=True)
    st.download_button(
        "Download my orders",
        display_df.to_csv(index=False).encode("utf-8"),
        file_name=f"commandes_{client_id}.csv",
        mime="text/csv",
    )

    st.markdown("### Latest activity")
    render_timeline(user_orders)


def client_new_order():
    global orders
    render_page_header(
        "Request a new order",
        "Select your products and send your needs directly to the Caprel team.",
    )

    catalog_df = get_catalog_df()
    username = st.session_state.username or "client1"
    client_id = "C00" + username[-1]

    with st.form("client_new_order_form", clear_on_submit=True):
        product = st.selectbox("Product", catalog_df["produit"])
        selected_row = catalog_df[catalog_df["produit"] == product].iloc[0]
        quantity = st.number_input("Quantity", min_value=1, step=1)
        notes = st.text_area("Additional instructions")
        submit_order = st.form_submit_button("Submit order")
    if submit_order:
        amount = float(selected_row["prix"]) * quantity
        new_id = f"CMD{len(orders) + 1:03d}"
        new_order = {
            "commande_id": new_id,
            "client_id": client_id,
            "date": pd.Timestamp.now().strftime("%Y-%m-%d"),
            "montant": amount,
            "statut": "Pending",
            "notes": f"Produit: {product} ({quantity}) - {notes}",
        }
        orders = pd.concat([orders, pd.DataFrame([new_order])], ignore_index=True)
        orders.to_csv(ORDERS_FILE, index=False)
        refresh_datasets()
        st.success("Order submitted. An account manager will reach out shortly.")


def client_support():
    render_page_header(
        "Support & assistance",
        "Contact Caprel, report incidents, or plan a follow-up call.",
    )

    username = st.session_state.username or "client1"
    client_id = "C00" + username[-1]

    st.markdown("### Contact Caprel")
    with st.form("support_contact_form"):
        sujet = st.text_input("Subject")
        message = st.text_area("Message")
        send_msg = st.form_submit_button("Send")
    if send_msg and sujet and message.strip():
        add_client_message(client_id, sujet, message)
        st.success("Message sent. We will get back to you shortly.")

    st.markdown("### Report an incident")
    with st.form("incident_form"):
        incident_type = st.selectbox(
            "Incident type",
            ["Delivery", "Billing", "Product quality", "Other"],
        )
        description = st.text_area("Description")
        submit_incident = st.form_submit_button("Report")
    if submit_incident and description.strip():
        add_client_message(client_id, f"{incident_type} incident", description)
        st.success("Incident recorded and forwarded to the Caprel team.")

    st.markdown("### Downloadable documents")
    st.download_button(
        "Download my account data",
        clients[clients["client_id"] == client_id].to_csv(index=False).encode("utf-8"),
        file_name=f"caprel_compte_{client_id}.csv",
        mime="text/csv",
    )


# ---------------------------------------------------------
# MAIN ROUTER
# ---------------------------------------------------------
if not st.session_state.logged_in:
    login_page()
else:
    inject_brand_style()
    st.sidebar.title("Navigation Caprel")

    if st.session_state.role == "supplier":
        menu = st.sidebar.radio(
            "Menu",
            ["Dashboard", "Orders", "New Order", "Clients", "Catalog", "Messages", "Logout"],
        )
        if menu == "Dashboard":
            supplier_dashboard()
        elif menu == "Orders":
            supplier_orders()
        elif menu == "New Order":
            supplier_new_order()
        elif menu == "Clients":
            supplier_clients()
        elif menu == "Catalog":
            supplier_catalog()
        elif menu == "Messages":
            supplier_messages()
        elif menu == "Logout":
            st.session_state.logged_in = False
            st.session_state.role = None
            st.session_state.username = None
            st.rerun()

    elif st.session_state.role == "client":
        menu = st.sidebar.radio(
            "Menu",
            ["Overview", "Orders", "New Order", "Support", "Logout"],
        )
        if menu == "Overview":
            client_profile()
        elif menu == "Orders":
            client_orders()
        elif menu == "New Order":
            client_new_order()
        elif menu == "Support":
            client_support()
        elif menu == "Logout":
            st.session_state.logged_in = False
            st.session_state.role = None
            st.session_state.username = None
            st.rerun()
print("🔥 LOADING THE CORRECT APP.PY 🔥")
