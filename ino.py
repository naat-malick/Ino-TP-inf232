import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

# -------------------------
# Configuration & Chemins
# -------------------------
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "submissions.db"

# Configuration de la page
st.set_page_config(page_title="Collecteur de Données INF232", layout="centered")

# -------------------------
# Gestion de la Base de Données
# -------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            email TEXT NOT NULL,
            age INTEGER,
            symptomes TEXT,
            created_at TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_submission(nom, email, age, symptomes):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute('''
        INSERT INTO submissions (nom, email, age, symptomes, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (nom, email, age, symptomes, now))
    conn.commit()
    conn.close()

# Initialisation au démarrage
init_db()

# -------------------------
# Interface Utilisateur (UI)
# -------------------------
st.title("📋 Formulaire de Collecte de Données")
st.markdown("TP INF232 - Système de gestion des signalements")

# Création des onglets pour séparer Formulaire et Admin
tab1, tab2 = st.tabs(["📝 Formulaire", "📊 Administration"])

with tab1:
    st.header("Nouveau Signalement")
    with st.form("health_form", clear_on_submit=True):
        nom = st.text_input("Nom complet")
        email = st.text_input("Email")
        age = st.number_input("Âge", min_value=0, max_value=120, value=25)
        symptomes = st.text_area("Symptômes / Observations")
        
        submit_button = st.form_submit_button("Envoyer les données")

    if submit_button:
        if nom and email:
            save_submission(nom, email, age, symptomes)
            st.success(f"Merci {nom}, vos données ont été enregistrées avec succès !")
        else:
            st.error("Veuillez remplir au moins le nom et l'email.")

with tab2:
    st.header("Espace Administrateur")
    
    # Sécurité simple par mot de passe
    password = st.text_input("Entrez le mot de passe admin", type="password")
    if password == "admin123":  # À modifier pour ton TP
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM submissions ORDER BY created_at DESC", conn)
        conn.close()

        if not df.empty:
            st.write(f"Nombre total de soumissions : **{len(df)}**")
            
            # Statistiques simples
            st.subheader("Statistiques rapides")
            col1, col2 = st.columns(2)
            col1.metric("Âge Moyen", round(df['age'].mean(), 1))
            col2.metric("Dernière entrée", df['created_at'].iloc[0].split()[0])

            # Affichage des données
            st.dataframe(df, use_container_width=True)

            # Export CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Télécharger les données (CSV)",
                data=csv,
                file_name=f"export_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
            )
        else:
            st.info("Aucune donnée enregistrée pour le moment.")
    elif password != "":
        st.error("Mot de passe incorrect")

