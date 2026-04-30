import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="HealthData Pro",
    page_icon="🏥",
    layout="wide", # Utilise toute la largeur de l'écran
    initial_sidebar_state="expanded"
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

init_db()

# --- BARRE LATÉRALE (NAVIGATION) ---
with st.sidebar:
    st.markdown("# 🏥 HealthData Pro")
    st.markdown("---")
    menu = st.radio(
        "Navigation",
        ["🏠 Accueil", "📝 Nouvelle Collecte", "📊 Analyse Descriptive", "📋 Données Collectées", "📥 Exportation"],
        index=0
    )
    st.markdown("---")
    st.info("TP INF232 - Système de Gestion de Santé")

# --- FONCTION DE RÉCUPÉRATION DES DONNÉES ---
def get_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM submissions", conn)
    conn.close()
    return df

# --- LOGIQUE DES PAGES ---

# 1. ACCUEIL
if menu == "🏠 Accueil":
    st.title("Bienvenue sur HealthData Pro")
    st.markdown("""
    Cette application permet de centraliser la collecte des données de santé en temps réel.
    Elle est conçue pour aider les agents de santé à :
    * **Enregistrer** rapidement les symptômes des patients.
    * **Analyser** les tendances démographiques.
    * **Exporter** les données pour des rapports officiels.
    """)
    st.image("https://img.freepik.com/free-vector/medical-technology-science-background-vector-blue-with-blank-space_53876-117739.jpg", use_column_width=True)

# 2. NOUVELLE COLLECTE
elif menu == "📝 Nouvelle Collecte":
    st.header("Enregistrement d'un Patient")
    with st.container(): # Pour isoler visuellement le formulaire
        with st.form("form_collecte", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                nom = st.text_input("Nom Complet")
                email = st.text_input("Adresse Email")
            with col2:
                age = st.number_input("Âge", 0, 120, 25)
                
            symptomes = st.text_area("Observations Cliniques / Symptômes")
            
            submit = st.form_submit_button("🚀 Enregistrer la soumission")
            
            if submit:
                if nom and email:
                    conn = sqlite3.connect(DB_PATH)
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("INSERT INTO submissions (nom, email, age, symptomes, created_at) VALUES (?, ?, ?, ?, ?)",
                                 (nom, email, age, symptomes, now))
                    conn.commit()
                    conn.close()
                    st.success(f"Dossier de {nom} enregistré !")
                else:
                    st.warning("Veuillez remplir les champs obligatoires (Nom et Email).")

# 3. ANALYSE DESCRIPTIVE
elif menu == "📊 Analyse Descriptive":
    st.header("Analyse en Temps Réel")
    df = get_data()
    
    if not df.empty:
        # Métriques en colonnes
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Patients", len(df))
        m2.metric("Âge Moyen", f"{round(df['age'].mean(), 1)} ans")
        m3.metric("Nouveaux (Auj.)", len(df[df['created_at'].str.contains(datetime.now().strftime("%Y-%m-%d"))]))
        
        st.markdown("---")
        
        # Graphique simple avec Streamlit
        st.subheader("Répartition par Âge")
        st.bar_chart(df['age'])
    else:
        st.info("Aucune donnée disponible pour l'analyse.")

# 4. DONNÉES COLLECTÉES
elif menu == "📋 Données Collectées":
    st.header("Base de Données")
    df = get_data()
    if not df.empty:
        st.dataframe(df.style.highlight_max(axis=0, subset=['age'], color='#f06292'), use_container_width=True)
    else:
        st.info("La base de données est vide.")

# 5. EXPORTATION
elif menu == "📥 Exportation":
    st.header("Extraction des Données")
    df = get_data()
    if not df.empty:
        st.write("Cliquez sur le bouton ci-dessous pour télécharger le fichier CSV.")
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Télécharger (.csv)",
            data=csv,
            file_name="health_data_export.csv",
            mime="text/csv",
        )
    else:
        st.error("Rien à exporter.")

