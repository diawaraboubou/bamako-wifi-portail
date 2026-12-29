import os
import psycopg2

MOT_DE_PASSE_LOCAL = "Gladiator2"

def get_db_connection():
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        return psycopg2.connect(database_url)
    
    return psycopg2.connect(
        host="localhost",
        database="wifi_db",
        user="postgres",
        password=MOT_DE_PASSE_LOCAL
    )

def init_all_tables():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id SERIAL PRIMARY KEY,
            telephone VARCHAR(20) UNIQUE NOT NULL,
            pin VARCHAR(4) NOT NULL,
            date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS tickets (
            id SERIAL PRIMARY KEY,
            code VARCHAR(10) UNIQUE NOT NULL,
            duree_minutes INT NOT NULL,
            est_utilise BOOLEAN DEFAULT FALSE,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            heure_expiration TIMESTAMP,
            ip_appareil VARCHAR(50),
            prix_fcfa INT DEFAULT 0,
            operateur VARCHAR(20),
            telephone_client VARCHAR(20)
        );
    """)
    conn.commit()
    cur.close()
    conn.close()







# import psycopg2

# MOT_DE_PASSE_POSTGRES = "Gladiator2"

# def get_db_connection():
#     return psycopg2.connect(
#         host="localhost",
#         database="wifi_db",
#         user="postgres",
#         password=MOT_DE_PASSE_POSTGRES
#     )

# def evoluer_bdd_mobile():
#     conn = get_db_connection()
#     cur = conn.cursor()
    
#     # 1. Table des clients (Téléphone + Code PIN à 4 chiffres)
#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS clients (
#             id SERIAL PRIMARY KEY,
#             telephone VARCHAR(20) UNIQUE NOT NULL,
#             pin VARCHAR(4) NOT NULL,
#             date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#         );
#     """)
    
#     # 2. On ajoute le prix et le propriétaire du ticket dans la table tickets
#     cur.execute("""
#         ALTER TABLE tickets 
#         ADD COLUMN IF NOT EXISTS prix_fcfa INT DEFAULT 0,
#         ADD COLUMN IF NOT EXISTS operateur VARCHAR(20),
#         ADD COLUMN IF NOT EXISTS telephone_client VARCHAR(20);
#     """)
    
#     conn.commit()
#     cur.close()
#     conn.close()
#     print("✅ Base de données mise à jour pour l'application mobile & Mobile Money !")

# if __name__ == "__main__":
#     evoluer_bdd_mobile()




# import psycopg2
# from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# MOT_DE_PASSE_POSTGRES = "Gladiator2"

# def get_db_connection():
#     return psycopg2.connect(
#         host="localhost",
#         database="wifi_db",
#         user="postgres",
#         password=MOT_DE_PASSE_POSTGRES
#     )

# def mettre_a_jour_tables():
#     conn = get_db_connection()
#     cur = conn.cursor()
    
#     # On ajoute les colonnes pour l'heure d'expiration et l'IP de l'appareil
#     cur.execute("""
#         ALTER TABLE tickets 
#         ADD COLUMN IF NOT EXISTS heure_expiration TIMESTAMP,
#         ADD COLUMN IF NOT EXISTS ip_appareil VARCHAR(50);
#     """)
    
#     conn.commit()
#     cur.close()
#     conn.close()
#     print("✅ Table 'tickets' mise à jour avec le chronomètre et l'IP !")

# if __name__ == "__main__":
#     mettre_a_jour_tables()








# import psycopg2
# from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# MOT_DE_PASSE_POSTGRES = "Gladiator2"

# def creer_base_de_donnees():
#     # 1. On se connecte d'abord à la base par défaut "postgres" pour créer la nôtre
#     conn = psycopg2.connect(
#         host="localhost",
#         database="postgres",
#         user="postgres",
#         password=MOT_DE_PASSE_POSTGRES
#     )
#     conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
#     cur = conn.cursor()
    
#     # On vérifie si wifi_db existe déjà, sinon on la crée
#     cur.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'wifi_db'")
#     existe = cur.fetchone()
#     if not existe:
#         cur.execute("CREATE DATABASE wifi_db;")
#         print("✅ Base de données 'wifi_db' créée !")
#     else:
#         print("ℹ️ La base de données 'wifi_db' existe déjà.")
        
#     cur.close()
#     conn.close()

# def get_db_connection():
#     # Cette fonction servira à toute notre application pour parler à wifi_db
#     return psycopg2.connect(
#         host="localhost",
#         database="wifi_db",
#         user="postgres",
#         password=MOT_DE_PASSE_POSTGRES
#     )

# def init_tables():
#     conn = get_db_connection()
#     cur = conn.cursor()
    
#     # 2. Création de la table des tickets Wi-Fi
#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS tickets (
#             id SERIAL PRIMARY KEY,
#             code VARCHAR(10) UNIQUE NOT NULL,
#             duree_minutes INT NOT NULL,
#             est_utilise BOOLEAN DEFAULT FALSE,
#             date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#         );
#     """)
    
#     # 3. Ajout d'un ticket de test
#     cur.execute("""
#         INSERT INTO tickets (code, duree_minutes) 
#         VALUES ('TEST2026', 60)
#         ON CONFLICT (code) DO NOTHING;
#     """)
    
#     conn.commit()
#     cur.close()
#     conn.close()
#     print("✅ Table 'tickets' prête avec le ticket de test : TEST2026 !")

# if __name__ == "__main__":
#     try:
#         creer_base_de_donnees()
#         init_tables()
#     except Exception as e:
#         print("❌ Erreur :", e)
