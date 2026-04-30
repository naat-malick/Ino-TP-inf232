import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="HealthData Pro",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed" # La barre est réduite au départ pour l'effet "révélation"
)

# --- BASE DE DONNÉES ---
DB_PATH = Path(__file__).resolve().parent / "submissions.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''CREATE TABLE IF NOT EXISTS submissions 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT, email TEXT, 
                  age INTEGER, symptomes TEXT, created_at TEXT)''')
    conn.commit()
    conn.close()

def get_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM submissions", conn)
    conn.close()
    return df

init_db()

# --- CSS PERSONNALISÉ POUR LE LOOK "CARD" ---
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 3em;
        background-color: #007bff;
        color: white;
    }
    .dashboard-card {
        padding: 20px;
        border-radius: 10px;
        background-color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
        border-left: 5px solid #007bff;
    }
    </style>
    """, unsafe_allow_html=True)

# --- GESTION DE LA NAVIGATION ---
# On utilise le 'session_state' pour changer de page via les boutons de l'accueil
if 'page' not in st.session_state:
    st.session_state.page = "🏠 Accueil"

def chg_page(page_name):
    st.session_state.page = page_name

# --- BARRE LATÉRALE ---
with st.sidebar:
    st.markdown("# 🏥 Menu Principal")
    st.markdown("---")
    # On synchronise le bouton radio avec le session_state
    selection = st.radio("Aller vers :", 
                       ["🏠 Accueil", "📝 Nouvelle Collecte", "📊 Analyse Descriptive", "📋 Données Collectées", "📥 Exportation"],
                       index=["🏠 Accueil", "📝 Nouvelle Collecte", "📊 Analyse Descriptive", "📋 Données Collectées", "📥 Exportation"].index(st.session_state.page))
    st.session_state.page = selection

# --- LOGIQUE DES PAGES ---

# 1. ACCUEIL (AVEC TABLEAU DE BORD)
if st.session_state.page == "🏠 Accueil":
    st.title("🏥 HealthData Pro")
    st.subheader("Système Intelligent de Collecte et d'Analyse")
    
    st.markdown("""
    Bienvenue dans votre interface de gestion de santé. Cette application permet de collecter 
    des données cliniques et de générer des analyses descriptives instantanées.
    """)
    
    st.markdown("---")
    
    # --- TABLEAU DE BORD (RACCOURCIS) ---
    st.write("### 🖥️ Tableau de Bord Rapide")
    
    col1, col2 = st.columns(2)
    
    df = get_data()
    
    with col1:
        st.markdown('<div class="dashboard-card"><h4>📝 Nouvelle Saisie</h4><p>Enregistrer un nouveau patient dans la base de données.</p></div>', unsafe_allow_html=True)
        if st.button("Commencer une collecte"):
            st.session_state.page = "📝 Nouvelle Collecte"
            st.rerun()

        st.markdown('<div class="dashboard-card"><h4>📋 Base de Données</h4><p>Consulter les dossiers patients enregistrés.</p></div>', unsafe_allow_html=True)
        if st.button("Voir les données"):
            st.session_state.page = "📋 Données Collectées"
            st.rerun()

    with col2:
        st.markdown('<div class="dashboard-card"><h4>📊 Statistiques</h4><p>Aperçu rapide des indicateurs de santé.</p></div>', unsafe_allow_html=True)
        if st.button("Ouvrir l'analyse"):
            st.session_state.page = "📊 Analyse Descriptive"
            st.rerun()

        st.markdown('<div class="dashboard-card"><h4>📥 Extraction</h4><p>Exporter les données au format CSV pour Excel.</p></div>', unsafe_allow_html=True)
        if st.button("Aller à l'export"):
            st.session_state.page = "📥 Exportation"
            st.rerun()

    # --- PETIT APERÇU (DÉMO) ---
    if not df.empty:
        st.markdown("---")
        st.write("### 📈 Aperçu de l'activité")
        c1, c2 = st.columns(2)
        with c1:
            st.metric("Total Patients", len(df))
        with c2:
            st.line_chart(df['age'].tail(5)) # Petit graphique d'esquisse

# 2. NOUVELLE COLLECTE
elif st.session_state.page == "📝 Nouvelle Collecte":
    st.header("📝 Enregistrement Patient")
    with st.form("main_form"):
        nom = st.text_input("Nom")
        email = st.text_input("Email")
        age = st.number_input("Âge", 0, 120)
        symp = st.text_area("Symptômes")
        if st.form_submit_button("Enregistrer"):
            conn = sqlite3.connect(DB_PATH)
            conn.execute("INSERT INTO submissions (nom, email, age, symptomes, created_at) VALUES (?,?,?,?,?)",
                         (nom, email, age, symp, datetime.now().strftime("%Y-%m-%d %H:%M")))
            conn.commit()
            conn.close()
            st.success("Enregistré !")

# 3. ANALYSE DESCRIPTIVE
elif st.session_state.page == "📊 Analyse Descriptive":
    st.header("📊 Analyse des données")
    df = get_data()
    if not df.empty:
        st.bar_chart(df['age'])
        st.write(df.describe())
    else:
        st.info("Aucune donnée.")

# 4. DONNÉES COLLECTÉES
elif st.session_state.page == "📋 Données Collectées":
    st.header("📋 Liste des patients")
    st.dataframe(get_data(), use_container_width=True)

# 5. EXPORTATION
elif st.session_state.page == "📥 Exportation":
    st.header("📥 Export")
    df = get_data()
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Télécharger CSV", csv, "data.csv", "text/csv")

