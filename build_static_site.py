from __future__ import annotations

import base64
import csv
import json
from pathlib import Path
from textwrap import dedent

BASE_DIR = Path(__file__).resolve().parent
CLIENTS_FILE = BASE_DIR / "clients.csv"
ORDERS_FILE = BASE_DIR / "commandes.csv"
DIST_DIR = BASE_DIR / "static_dist"

CATALOG_TEMPLATE = [
    {
        "produit": "Premium extra olive oil",
        "categorie": "Olives & Oils",
        "reference": "CAP-OLV-01",
        "prix": 18.4,
        "stock": 860,
        "delai": "48h",
    },
    {
        "produit": "Signature brined capers",
        "categorie": "Capers",
        "reference": "CAP-CAP-05",
        "prix": 9.8,
        "stock": 540,
        "delai": "72h",
    },
    {
        "produit": "Green tapenade",
        "categorie": "Specialties",
        "reference": "CAP-TAP-02",
        "prix": 12.1,
        "stock": 320,
        "delai": "24h",
    },
    {
        "produit": "Rosemary infused oil",
        "categorie": "Specialties",
        "reference": "CAP-INF-04",
        "prix": 21.0,
        "stock": 270,
        "delai": "72h",
    },
]

MESSAGES_TEMPLATE = [
    {
        "message_id": "MSG001",
        "client_id": "C001",
        "sujet": "Credit limit adjustment",
        "message": "Could you temporarily increase my credit limit?",
        "statut": "Open",
        "reponse": "",
    },
    {
        "message_id": "MSG002",
        "client_id": "C002",
        "sujet": "Delivery issue",
        "message": "Shipment from November 5th has not arrived.",
        "statut": "In progress",
        "reponse": "",
    },
]

LANGUAGE_PACKS = {
    "en": {
        "hero_subtitle": "Digital workspace built for Caprel to manage clients, credit, orders, and secure communication.",
        "features": [
            "Real-time visibility on credit risk and account exposure.",
            "Automated workflows to validate every supplier order.",
            "Premium client portal with catalog, orders, and support built in.",
        ],
        "badges": ["Security", "Traceability", "Automation"],
        "secure_signin": "Secure sign-in",
        "username": "Username",
        "password": "Password",
        "remember": "Remember this device",
        "signin_button": "Sign in",
        "supplier_success": "Welcome back, Caprel team.",
        "client_success": "Client login successful.",
        "error_invalid": "Incorrect username or password.",
        "tabs": [
            (
                "Supplier cockpit",
                "Monitor credit usage, launch reminders, and approve strategic orders in one place.",
            ),
            (
                "Client experience",
                "Offer your customers a transparent space for limits, payments, catalog, and messaging.",
            ),
            (
                "Security & governance",
                "Benefit from secure authentication, audit trails, encrypted data, and role-based access.",
            ),
        ],
    },
    "fr": {
        "hero_subtitle": "Espace numérique Caprel pour piloter clients, crédit, commandes et communication sécurisée.",
        "features": [
            "Visibilité en temps réel sur le risque et l’exposition crédit.",
            "Workflows automatisés pour valider chaque commande fournisseur.",
            "Portail client premium avec catalogue, commandes et support intégrés.",
        ],
        "badges": ["Sécurité", "Traçabilité", "Automatisation"],
        "secure_signin": "Connexion sécurisée",
        "username": "Identifiant",
        "password": "Mot de passe",
        "remember": "Mémoriser cet appareil",
        "signin_button": "Se connecter",
        "supplier_success": "Bienvenue Caprel.",
        "client_success": "Connexion client réussie.",
        "error_invalid": "Identifiants incorrects.",
        "tabs": [
            (
                "Pilotage fournisseur",
                "Suivez le crédit, relancez vos clients et validez les commandes clés depuis un seul espace.",
            ),
            (
                "Expérience client",
                "Offrez à vos clients un portail transparent pour les limites, paiements, catalogue et support.",
            ),
            (
                "Sécurité & gouvernance",
                "Authentification renforcée, journalisation, données chiffrées et rôles maîtrisés.",
            ),
        ],
    },
    "es": {
        "hero_subtitle": "Plataforma digital de Caprel para gestionar clientes, crédito, pedidos y comunicación segura.",
        "features": [
            "Visibilidad en tiempo real del riesgo y la exposición de crédito.",
            "Flujos automáticos para validar cada pedido del proveedor.",
            "Portal premium para clientes con catálogo, pedidos y soporte integrados.",
        ],
        "badges": ["Seguridad", "Trazabilidad", "Automatización"],
        "secure_signin": "Acceso seguro",
        "username": "Usuario",
        "password": "Contraseña",
        "remember": "Recordar este dispositivo",
        "signin_button": "Iniciar sesión",
        "supplier_success": "Bienvenido, equipo Caprel.",
        "client_success": "Acceso de cliente correcto.",
        "error_invalid": "Usuario o contraseña incorrectos.",
        "tabs": [
            (
                "Panel de proveedor",
                "Controle el consumo de crédito, lance recordatorios y apruebe pedidos críticos desde un único lugar.",
            ),
            (
                "Experiencia del cliente",
                "Ofrezca a sus clientes un portal transparente con límites, pagos, catálogo y soporte.",
            ),
            (
                "Seguridad y gobernanza",
                "Autenticación segura, trazas de auditoría, datos cifrados y control basado en roles.",
            ),
        ],
    },
}


def read_csv_records(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [dict(row) for row in csv.DictReader(fh)]


def normalize_floats(rows: list[dict[str, str]], fields: tuple[str, ...]):
    for row in rows:
        for field in fields:
            if field in row:
                try:
                    row[field] = float(row[field])
                except (TypeError, ValueError):
                    row[field] = 0.0


def encode_logo_data_uri() -> str:
    priority = [
        BASE_DIR / "assets" / "caprel-logo.png",
        BASE_DIR / "assets" / "caprel-logo.svg",
        BASE_DIR / "caprel-logo.png",
        BASE_DIR / "caprel-logo.svg",
    ]
    for candidate in priority:
        if candidate.exists():
            data = base64.b64encode(candidate.read_bytes()).decode("utf-8")
            suffix = candidate.suffix.lower()
            if suffix == ".svg":
                mime = "image/svg+xml"
            elif suffix in {".jpg", ".jpeg"}:
                mime = "image/jpeg"
            else:
                mime = "image/png"
            return f"data:{mime};base64,{data}"
    return ""


def build_payload() -> dict:
    clients = read_csv_records(CLIENTS_FILE)
    orders = read_csv_records(ORDERS_FILE)
    normalize_floats(clients, ("plafond_credit", "solde_actuel"))
    normalize_floats(orders, ("montant",))
    return {
        "clients": clients,
        "orders": orders,
        "catalog": CATALOG_TEMPLATE,
        "messages": MESSAGES_TEMPLATE,
        "languagePacks": LANGUAGE_PACKS,
        "logoDataUri": encode_logo_data_uri(),
    }


def render_html(payload: dict) -> str:
    template = dedent(
        """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="utf-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1" />
            <title>Caprel LocalSecure – Static</title>
            <style>
                :root {
                    font-family: 'Space Grotesk', 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                    background: #f5f8f7;
                    color: #0f3d3e;
                }
                body {
                    margin: 0;
                    background: radial-gradient(circle at top, rgba(31,95,91,0.07), #fdfdfd 60%);
                }
                .hidden { display: none !important; }
                .caprel-container {
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 32px 20px 80px;
                }
                .hero {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
                    gap: 32px;
                    align-items: center;
                }
                .hero-card {
                    background: #ffffff;
                    border-radius: 32px;
                    padding: 32px;
                    box-shadow: 0 25px 80px rgba(5,41,38,0.12);
                    border: 1px solid rgba(31,95,91,0.08);
                }
                .badges span {
                    display: inline-flex;
                    margin-right: 8px;
                    margin-bottom: 8px;
                    padding: 6px 14px;
                    border-radius: 999px;
                    background: rgba(15,61,62,0.08);
                }
                .login-card input, .login-card select, .login-card button, .login-card textarea {
                    width: 100%;
                    margin-top: 10px;
                    padding: 12px 14px;
                    border-radius: 14px;
                    border: 1px solid rgba(15,61,62,0.2);
                }
                .login-card button {
                    border: none;
                    background: linear-gradient(120deg, #1f5f5b, #0f3d3e);
                    color: #fff;
                    font-weight: 600;
                    cursor: pointer;
                    transition: transform 0.15s ease;
                }
                .login-card button:hover { transform: translateY(-1px); }
                .app-shell {
                    margin-top: 32px;
                }
                .app-header {
                    background: #0f3d3e;
                    color: #eef6f4;
                    border-radius: 30px;
                    padding: 28px;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    flex-wrap: wrap;
                    gap: 16px;
                }
                .app-header img {
                    height: 56px;
                }
                .app-nav {
                    display: flex;
                    flex-wrap: wrap;
                    gap: 10px;
                    margin: 20px 0;
                }
                .app-nav button {
                    flex: 1 1 140px;
                    padding: 12px 16px;
                    border-radius: 20px;
                    border: 1px solid rgba(15,61,62,0.18);
                    background: #fff;
                    cursor: pointer;
                    font-weight: 600;
                }
                .app-nav button.active {
                    background: #0f3d3e;
                    color: #fff;
                }
                .app-section {
                    display: none;
                    background: #ffffff;
                    border-radius: 26px;
                    padding: 24px;
                    box-shadow: 0 20px 60px rgba(5,41,38,0.08);
                    border: 1px solid rgba(15,61,62,0.08);
                }
                .app-section.active { display: block; }
                .metric-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                    gap: 16px;
                    margin-bottom: 24px;
                }
                .metric-card {
                    border-radius: 22px;
                    padding: 20px;
                    border: 1px solid rgba(15,61,62,0.1);
                    background: #f9fdfb;
                }
                table {
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 16px;
                }
                th, td {
                    text-align: left;
                    padding: 10px;
                    border-bottom: 1px solid rgba(15,61,62,0.1);
                }
                .status-pill {
                    display: inline-flex;
                    padding: 3px 12px;
                    border-radius: 999px;
                    font-size: 0.85rem;
                    font-weight: 600;
                }
                .pill-warning { background: #fff5d1; color: #7a4a00; }
                .pill-success { background: #d7f5ea; color: #0f3d3e; }
                .pill-info { background: #e8f0ff; color: #0f3d3e; }
                .form-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                    gap: 12px;
                    margin-top: 12px;
                }
                .catalog-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                    gap: 16px;
                    margin-top: 16px;
                }
                .catalog-card {
                    border-radius: 20px;
                    padding: 18px;
                    border: 1px solid rgba(15,61,62,0.12);
                    background: #fbfdfc;
                }
                .message-box {
                    width: 100%;
                    min-height: 120px;
                    border: 1px solid rgba(15,61,62,0.18);
                    border-radius: 16px;
                    padding: 12px;
                }
            </style>
        </head>
        <body>
            <div class="caprel-container">
                <section id="landing" class="hero">
                    <div class="hero-card">
                        <div id="logoHolder"></div>
                        <h1 style="margin-top:12px;">Caprel LocalSecure</h1>
                        <p id="heroSubtitle" style="font-size:1.2rem; line-height:1.6;"></p>
                        <div class="badges" id="heroBadges"></div>
                        <ul id="featureList"></ul>
                        <div id="tabsCopy"></div>
                    </div>
                    <div class="hero-card login-card">
                        <label for="languageSelect">Language</label>
                        <select id="languageSelect"></select>
                        <label for="usernameInput" id="usernameLabel"></label>
                        <input id="usernameInput" type="text" autocomplete="username" />
                        <label for="passwordInput" id="passwordLabel"></label>
                        <input id="passwordInput" type="password" autocomplete="current-password" />
                        <label style="display:flex;align-items:center;gap:8px;font-size:0.9rem;">
                            <input type="checkbox" id="rememberInput" style="width:auto;" />
                            <span id="rememberLabel"></span>
                        </label>
                        <button id="signinButton"></button>
                        <small id="loginStatus"></small>
                    </div>
                </section>

                <section id="appShell" class="app-shell hidden">
                    <div class="app-header">
                        <div style="display:flex;align-items:center;gap:18px;">
                            <img id="appLogo" alt="Caprel" />
                            <div>
                                <div style="font-size:1.3rem;font-weight:600;">Caprel LocalSecure</div>
                                <div id="appSubtitle" style="opacity:0.85;"></div>
                            </div>
                        </div>
                        <div style="text-align:right;">
                            <div id="userSummary" style="font-weight:600;"></div>
                            <button id="logoutButton" style="margin-top:8px;padding:10px 18px;border-radius:999px;border:none;background:#f2f6f4;color:#0f3d3e;font-weight:600;cursor:pointer;">Logout</button>
                        </div>
                    </div>
                    <div class="app-nav" id="appNav"></div>
                    <div id="section-overview" class="app-section"></div>
                    <div id="section-orders" class="app-section"></div>
                    <div id="section-clients" class="app-section"></div>
                    <div id="section-catalog" class="app-section"></div>
                    <div id="section-messages" class="app-section"></div>
                </section>
            </div>

            <script>
                const APP_DATA = __APP_DATA__;
                const state = {
                    language: 'en',
                    role: null,
                    username: null,
                    clientId: null,
                    orders: APP_DATA.orders.slice(),
                    messages: APP_DATA.messages.slice(),
                    catalog: APP_DATA.catalog.slice(),
                };

                const NAVS = {
                    supplier: [
                        { id: 'overview', label: 'Overview' },
                        { id: 'orders', label: 'Orders' },
                        { id: 'clients', label: 'Clients' },
                        { id: 'catalog', label: 'Catalog' },
                        { id: 'messages', label: 'Messages' },
                    ],
                    client: [
                        { id: 'overview', label: 'My account' },
                        { id: 'orders', label: 'My orders' },
                        { id: 'messages', label: 'Support' },
                    ],
                };

                const qs = (sel) => document.querySelector(sel);

                function currency(value) {
                    if (isNaN(value)) return '0 €';
                    return Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(value);
                }

                function statusPill(status) {
                    if (!status) return '';
                    const normalized = status.toLowerCase();
                    let klass = 'pill-info';
                    if (normalized.includes('bloque') || normalized.includes('retard')) klass = 'pill-warning';
                    if (normalized.includes('ok') || normalized.includes('pay')) klass = 'pill-success';
                    return `<span class="status-pill ${klass}">${status}</span>`;
                }

                function populateLanguageOptions() {
                    const select = qs('#languageSelect');
                    select.innerHTML = Object.keys(APP_DATA.languagePacks)
                        .map((code) => `<option value="${code}">${code.toUpperCase()}</option>`)
                        .join('');
                    select.value = state.language;
                }

                function applyLanguage() {
                    const pack = APP_DATA.languagePacks[state.language];
                    qs('#heroSubtitle').textContent = pack.hero_subtitle;
                    qs('#usernameLabel').textContent = pack.username;
                    qs('#passwordLabel').textContent = pack.password;
                    qs('#rememberLabel').textContent = pack.remember;
                    qs('#signinButton').textContent = pack.signin_button;
                    const badges = pack.badges.map((b) => `<span>${b}</span>`).join('');
                    qs('#heroBadges').innerHTML = badges;
                    qs('#featureList').innerHTML = pack.features.map((f) => `<li>${f}</li>`).join('');
                    qs('#tabsCopy').innerHTML = pack.tabs
                        .map(([title, desc]) => `<div style="margin-top:12px;"><strong>${title}</strong>: ${desc}</div>`)
                        .join('');
                    if (state.role) qs('#appSubtitle').textContent = pack.hero_subtitle;
                }

                function computeSupplierMetrics() {
                    const totals = APP_DATA.clients.reduce((acc, client) => {
                        const exposure = parseFloat(client.solde_actuel) || 0;
                        const limit = parseFloat(client.plafond_credit) || 0;
                        acc.totalExposure += exposure;
                        acc.totalLimit += limit;
                        if ((client.statut || '').toLowerCase() !== 'ok') acc.alerts += 1;
                        return acc;
                    }, { totalExposure: 0, totalLimit: 0, alerts: 0 });
                    const openOrders = state.orders.filter((o) => !String(o.statut).toLowerCase().includes('pay')).length;
                    return [
                        { label: 'Total clients', value: APP_DATA.clients.length },
                        { label: 'Exposure', value: currency(totals.totalExposure) },
                        { label: 'Credit ceiling', value: currency(totals.totalLimit) },
                        { label: 'Accounts on watch', value: totals.alerts },
                        { label: 'Open orders', value: openOrders },
                    ];
                }

                function renderOverview() {
                    const el = qs('#section-overview');
                    if (state.role === 'supplier') {
                        const metrics = computeSupplierMetrics()
                            .map((metric) => `<div class="metric-card"><div style="opacity:0.7;">${metric.label}</div><div style="font-size:1.6rem;font-weight:600;">${metric.value}</div></div>`)
                            .join('');
                        const topOrders = state.orders.slice(0, 5)
                            .map((o) => `<tr><td>${o.commande_id}</td><td>${o.client_id}</td><td>${o.date || ''}</td><td>${o.montant || 0}</td><td>${statusPill(o.statut)}</td></tr>`)
                            .join('');
                        el.innerHTML = `
                            <h2>Portfolio pulse</h2>
                            <div class="metric-grid">${metrics}</div>
                            <h3>Top recent orders</h3>
                            <table>
                                <thead><tr><th>ID</th><th>Client</th><th>Date</th><th>Amount</th><th>Status</th></tr></thead>
                                <tbody>${topOrders || '<tr><td colspan="5">No orders</td></tr>'}</tbody>
                            </table>`;
                    } else if (state.role === 'client' && state.clientId) {
                        const client = APP_DATA.clients.find((c) => c.client_id === state.clientId);
                        const myOrders = state.orders.filter((o) => o.client_id === state.clientId);
                        const totalDue = myOrders.reduce((acc, order) => acc + (parseFloat(order.montant) || 0), 0);
                        el.innerHTML = `
                            <h2>My credit position</h2>
                            <div class="metric-grid">
                                <div class="metric-card"><div>Client</div><div style="font-size:1.5rem;">${client?.nom_client || state.username}</div></div>
                                <div class="metric-card"><div>Plafond crédit</div><div>${currency(client?.plafond_credit || 0)}</div></div>
                                <div class="metric-card"><div>Solde actuel</div><div>${currency(client?.solde_actuel || 0)}</div></div>
                                <div class="metric-card"><div>Total commandes</div><div>${currency(totalDue)}</div></div>
                            </div>
                            <h3>Résumé commandes</h3>
                            <table>
                                <thead><tr><th>ID</th><th>Date</th><th>Montant</th><th>Statut</th></tr></thead>
                                <tbody>${myOrders.map((o) => `<tr><td>${o.commande_id}</td><td>${o.date || ''}</td><td>${o.montant}</td><td>${statusPill(o.statut)}</td></tr>`).join('') || '<tr><td colspan="4">Aucune commande</td></tr>'}</tbody>
                            </table>`;
                    }
                }

                function renderOrders() {
                    const el = qs('#section-orders');
                    if (state.role === 'supplier') {
                        const rows = state.orders
                            .map((o) => `<tr><td>${o.commande_id}</td><td>${o.client_id}</td><td>${o.date || ''}</td><td>${o.montant}</td><td>${statusPill(o.statut)}</td></tr>`)
                            .join('');
                        const clientOptions = APP_DATA.clients
                            .map((c) => `<option value="${c.client_id}">${c.client_id} — ${c.nom_client}</option>`)
                            .join('');
                        el.innerHTML = `
                            <h2>Orders</h2>
                            <table>
                                <thead><tr><th>ID</th><th>Client</th><th>Date</th><th>Amount</th><th>Status</th></tr></thead>
                                <tbody>${rows || '<tr><td colspan="5">No orders yet</td></tr>'}</tbody>
                            </table>
                            <div style="margin-top:24px;">
                                <h3>Create quick order</h3>
                                <form id="orderForm">
                                    <div class="form-grid">
                                        <select id="orderClient" required>${clientOptions}</select>
                                        <input id="orderAmount" type="number" placeholder="Amount (€)" required min="0" step="0.01" />
                                        <select id="orderStatus">
                                            <option value="Pending">Pending</option>
                                            <option value="Approved">Approved</option>
                                            <option value="Payee">Payée</option>
                                        </select>
                                    </div>
                                    <button style="margin-top:14px;padding:12px 18px;border:none;border-radius:999px;background:#0f3d3e;color:#fff;font-weight:600;cursor:pointer;">Save order</button>
                                </form>
                            </div>`;
                        qs('#orderForm').addEventListener('submit', (event) => {
                            event.preventDefault();
                            const nextId = `CMD${String(state.orders.length + 1).padStart(3, '0')}`;
                            const today = new Date().toISOString().slice(0, 10);
                            state.orders.unshift({
                                commande_id: nextId,
                                client_id: qs('#orderClient').value,
                                date: today,
                                montant: parseFloat(qs('#orderAmount').value) || 0,
                                statut: qs('#orderStatus').value,
                            });
                            renderOrders();
                            renderOverview();
                        });
                    } else if (state.role === 'client') {
                        const rows = state.orders
                            .filter((o) => o.client_id === state.clientId)
                            .map((o) => `<tr><td>${o.commande_id}</td><td>${o.date || ''}</td><td>${o.montant}</td><td>${statusPill(o.statut)}</td></tr>`)
                            .join('');
                        el.innerHTML = `
                            <h2>My orders</h2>
                            <table>
                                <thead><tr><th>ID</th><th>Date</th><th>Amount</th><th>Status</th></tr></thead>
                                <tbody>${rows || '<tr><td colspan="4">No orders registered</td></tr>'}</tbody>
                            </table>`;
                    }
                }

                function renderClients() {
                    const el = qs('#section-clients');
                    if (state.role !== 'supplier') {
                        el.innerHTML = '';
                        return;
                    }
                    const rows = APP_DATA.clients
                        .map((c) => `<tr><td>${c.client_id}</td><td>${c.nom_client}</td><td>${c.ville}</td><td>${currency(c.solde_actuel || 0)}</td><td>${statusPill(c.statut)}</td></tr>`)
                        .join('');
                    el.innerHTML = `
                        <h2>Clients & credit</h2>
                        <table>
                            <thead><tr><th>ID</th><th>Client</th><th>Ville</th><th>Solde</th><th>Statut</th></tr></thead>
                            <tbody>${rows || '<tr><td colspan="5">Aucun client</td></tr>'}</tbody>
                        </table>`;
                }

                function renderCatalog() {
                    const el = qs('#section-catalog');
                    if (state.role !== 'supplier') {
                        el.innerHTML = '';
                        return;
                    }
                    const cards = state.catalog
                        .map((item) => `<div class="catalog-card"><div style="font-weight:600;">${item.produit}</div><div style="opacity:0.7;">${item.categorie}</div><div style="margin-top:6px;">Ref: ${item.reference}</div><div style="margin-top:6px;">Stock ${item.stock}</div><div style="margin-top:6px;font-weight:600;">${item.prix} €</div><small>Lead time ${item.delai}</small></div>`)
                        .join('');
                    el.innerHTML = `<h2>Catalog</h2><div class="catalog-grid">${cards || '<p>No catalog items</p>'}</div>`;
                }

                function renderMessages() {
                    const el = qs('#section-messages');
                    const visible = state.role === 'supplier'
                        ? state.messages
                        : state.messages.filter((m) => m.client_id === state.clientId);
                    const rows = visible
                        .map((m) => `<tr><td>${m.message_id}</td><td>${m.client_id}</td><td>${m.sujet}</td><td>${m.message}</td><td>${statusPill(m.statut)}</td></tr>`)
                        .join('');
                    const clientControl = state.role === 'supplier'
                        ? `<select id="messageClient" required>${APP_DATA.clients.map((c) => `<option value="${c.client_id}">${c.client_id} — ${c.nom_client}</option>`).join('')}</select>`
                        : `<input type="text" value="${state.clientId || ''}" disabled />`;
                    el.innerHTML = `
                        <h2>Messages</h2>
                        <table>
                            <thead><tr><th>ID</th><th>Client</th><th>Subject</th><th>Message</th><th>Status</th></tr></thead>
                            <tbody>${rows || '<tr><td colspan="5">No messages</td></tr>'}</tbody>
                        </table>
                        <div style="margin-top:24px;">
                            <h3>Send message</h3>
                            <form id="messageForm">
                                <div class="form-grid">
                                    ${clientControl}
                                    <input id="messageSubject" type="text" placeholder="Subject" required />
                                </div>
                                <textarea id="messageBody" class="message-box" placeholder="Message" required></textarea>
                                <button style="margin-top:12px;padding:12px 18px;border:none;border-radius:999px;background:#0f3d3e;color:#fff;font-weight:600;cursor:pointer;">Send</button>
                            </form>
                        </div>`;
                    qs('#messageForm').addEventListener('submit', (event) => {
                        event.preventDefault();
                        const id = `MSG${String(state.messages.length + 1).padStart(3, '0')}`;
                        state.messages.unshift({
                            message_id: id,
                            client_id: state.role === 'supplier' ? qs('#messageClient').value : state.clientId,
                            sujet: qs('#messageSubject').value,
                            message: qs('#messageBody').value,
                            statut: 'Open',
                            reponse: '',
                        });
                        renderMessages();
                    });
                }

                function setActiveSection(sectionId) {
                    document.querySelectorAll('.app-section').forEach((section) => {
                        section.classList.toggle('active', section.id === `section-${sectionId}`);
                    });
                    document.querySelectorAll('.app-nav button').forEach((btn) => {
                        btn.classList.toggle('active', btn.dataset.section === sectionId);
                    });
                    if (sectionId === 'overview') renderOverview();
                    if (sectionId === 'orders') renderOrders();
                    if (sectionId === 'clients') renderClients();
                    if (sectionId === 'catalog') renderCatalog();
                    if (sectionId === 'messages') renderMessages();
                }

                function bootNavigation() {
                    const nav = qs('#appNav');
                    nav.innerHTML = NAVS[state.role]
                        .map((item) => `<button data-section="${item.id}">${item.label}</button>`)
                        .join('');
                    nav.querySelectorAll('button').forEach((btn) => {
                        btn.addEventListener('click', () => setActiveSection(btn.dataset.section));
                    });
                    const first = NAVS[state.role][0]?.id;
                    if (first) setActiveSection(first);
                }

                function handleLogin() {
                    const username = qs('#usernameInput').value.trim();
                    const password = qs('#passwordInput').value.trim();
                    const pack = APP_DATA.languagePacks[state.language];
                    if (username === 'admin' && password === 'admin') {
                        state.role = 'supplier';
                        state.username = username;
                        qs('#loginStatus').textContent = pack.supplier_success;
                        showApp();
                    } else if (username.startsWith('client') && password === '123') {
                        const clientId = `C00${username.slice(-1)}`;
                        state.role = 'client';
                        state.username = username;
                        state.clientId = clientId;
                        qs('#loginStatus').textContent = pack.client_success;
                        showApp();
                    } else {
                        qs('#loginStatus').textContent = pack.error_invalid;
                        qs('#loginStatus').style.color = '#b30000';
                    }
                }

                function showApp() {
                    qs('#landing').classList.add('hidden');
                    qs('#appShell').classList.remove('hidden');
                    const pack = APP_DATA.languagePacks[state.language];
                    qs('#appSubtitle').textContent = pack.hero_subtitle;
                    qs('#userSummary').textContent = `${state.username} · ${state.role}`;
                    const logo = APP_DATA.logoDataUri;
                    if (logo) {
                        qs('#appLogo').src = logo;
                        qs('#logoHolder').innerHTML = `<img src="${logo}" alt="Caprel" style="max-width:160px;"/>`;
                    } else {
                        qs('#appLogo').style.display = 'none';
                        qs('#logoHolder').textContent = 'Caprel';
                    }
                    bootNavigation();
                }

                function handleLogout() {
                    state.role = null;
                    state.username = null;
                    state.clientId = null;
                    qs('#appShell').classList.add('hidden');
                    qs('#landing').classList.remove('hidden');
                    qs('#loginStatus').textContent = '';
                }

                document.addEventListener('DOMContentLoaded', () => {
                    populateLanguageOptions();
                    applyLanguage();
                    const logo = APP_DATA.logoDataUri;
                    if (logo) {
                        qs('#logoHolder').innerHTML = `<img src="${logo}" alt="Caprel" style="max-width:160px;"/>`;
                        qs('#appLogo').src = logo;
                    }
                    qs('#languageSelect').addEventListener('change', (event) => {
                        state.language = event.target.value;
                        applyLanguage();
                        if (state.role) qs('#appSubtitle').textContent = APP_DATA.languagePacks[state.language].hero_subtitle;
                    });
                    qs('#signinButton').addEventListener('click', handleLogin);
                    qs('#logoutButton').addEventListener('click', handleLogout);
                });
            </script>
        </body>
        </html>
        """
    )
    data_json = json.dumps(payload, ensure_ascii=False)
    return template.replace("__APP_DATA__", data_json)


def main():
    DIST_DIR.mkdir(exist_ok=True)
    payload = build_payload()
    html = render_html(payload)
    target = DIST_DIR / "index.html"
    target.write_text(html, encoding="utf-8")
    print(f"Static site generated at {target}")


if __name__ == "__main__":
    main()
