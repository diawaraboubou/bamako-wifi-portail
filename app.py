from flask import Flask, render_template, request, redirect, url_for, session
import random
import string
from datetime import datetime, timedelta
from database import get_db_connection
from reseau import autoriser_appareil_sur_routeur

app = Flask(__name__)
app.secret_key = "cle_secrete_bamako_wifi_pro"
MOT_DE_PASSE_ADMIN = "admin123"

# Catalogue des forfaits en FCFA
FORFAITS = {
    "30": {"nom": "30 Minutes", "duree": 30, "prix": 100},
    "60": {"nom": "1 Heure", "duree": 60, "prix": 150},
    "180": {"nom": "3 Heures", "duree": 180, "prix": 300},
    "1440": {"nom": "24 Heures (Illimité)", "duree": 1440, "prix": 500},
}

def generer_code(taille=6):
    caracteres = string.ascii_uppercase + string.digits
    return ''.join(random.choice(caracteres) for _ in range(taille))

# --- ROUTE 1 : ACCUEIL APP MOBILE (PIN 4 CHIFFRES + BOUTIQUE + CHRONO) ---
@app.route("/", methods=["GET", "POST"])
def login():
    erreur = None
    ip_client = request.remote_addr
    conn = get_db_connection()
    cur = conn.cursor()

    # Étape A : Connexion ou création de compte PIN 4 chiffres
    if request.method == "POST" and request.form.get("action") == "auth_pin":
        tel = request.form.get("telephone").strip()
        pin = request.form.get("pin").strip()

        if len(pin) != 4 or not pin.isdigit():
            erreur = "❌ Le code PIN doit contenir exactement 4 chiffres."
        else:
            cur.execute("SELECT id, pin FROM clients WHERE telephone = %s;", (tel,))
            client = cur.fetchone()
            
            if client is None:
                # Nouveau client : on crée son compte automatiquement !
                cur.execute("INSERT INTO clients (telephone, pin) VALUES (%s, %s);", (tel, pin))
                conn.commit()
                session["client_tel"] = tel
            elif client[1] == pin:
                # Client existant avec le bon PIN
                session["client_tel"] = tel
            else:
                erreur = "❌ Code PIN incorrect pour ce numéro."

    # Si le client n'est pas encore identifié par son PIN, on affiche l'écran PIN
    if "client_tel" not in session:
        cur.close()
        conn.close()
        return render_template("login.html", etape="pin", erreur=erreur)

    tel_client = session["client_tel"]

    # Vérifier si ce client a déjà un ticket en cours (non expiré)
    cur.execute("""
        SELECT code, heure_expiration, duree_minutes 
        FROM tickets 
        WHERE telephone_client = %s AND heure_expiration > %s 
        ORDER BY id DESC LIMIT 1;
    """, (tel_client, datetime.now()))
    ticket_actif = cur.fetchone()

    cur.close()
    conn.close()

    if ticket_actif:
        reste = ticket_actif[1] - datetime.now()
        minutes_restantes = max(1, int(reste.total_seconds() // 60))
        return render_template("login.html", etape="connecte", tel=tel_client, code=ticket_actif[0], minutes=minutes_restantes, ip=ip_client)

    return render_template("login.html", etape="boutique", tel=tel_client, forfaits=FORFAITS)

# --- ROUTE 2 : PAIEMENT MOBILE MONEY & GÉNÉRATION AUTOMATIQUE DU TICKET ---
@app.route("/payer", methods=["POST"])
def payer():
    if "client_tel" not in session:
        return redirect(url_for("login"))

    tel_client = session["client_tel"]
    id_forfait = request.form.get("forfait")
    operateur = request.form.get("operateur") # Orange Money, Moov Money ou Wave
    ip_client = request.remote_addr

    if id_forfait not in FORFAITS:
        return redirect(url_for("login"))

    forfait = FORFAITS[id_forfait]
    nouveau_code = generer_code()
    expiration = datetime.now() + timedelta(minutes=forfait["duree"])

    # NOTE PAIEMENT RÉEL : Ici on appellera l'API CinetPay / PayDunya.
    # Dès confirmation du paiement sur ton compte marchand (numéro masqué), on exécute la suite :
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO tickets (code, duree_minutes, est_utilise, heure_expiration, ip_appareil, prix_fcfa, operateur, telephone_client)
        VALUES (%s, %s, TRUE, %s, %s, %s, %s, %s);
    """, (nouveau_code, forfait["duree"], expiration, ip_client, forfait["prix"], operateur, tel_client))
    conn.commit()
    cur.close()
    conn.close()

    # On ouvre l'accès Internet sur le routeur automatiquement !
    autoriser_appareil_sur_routeur(ip_client, nouveau_code, forfait["duree"])

    return redirect(url_for("login"))

@app.route("/logout")
def logout():
    session.pop("client_tel", None)
    return redirect(url_for("login"))

# --- ADMIN ---
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    erreur = None
    if request.method == "POST":
        if request.form.get("password") == MOT_DE_PASSE_ADMIN:
            session["est_admin"] = True
            return redirect(url_for("admin"))
        erreur = "❌ Mot de passe incorrect."
    return render_template("admin_login.html", erreur=erreur)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("est_admin"):
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    cur = conn.cursor()

    # Calcul du chiffre d'affaires total encaissé
    cur.execute("SELECT COALESCE(SUM(prix_fcfa), 0) FROM tickets WHERE est_utilise = TRUE;")
    total_fcfa = cur.fetchone()[0]

    cur.execute("SELECT code, duree_minutes, prix_fcfa, operateur, telephone_client, heure_expiration FROM tickets ORDER BY id DESC;")
    liste_tickets = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("admin.html", tickets=liste_tickets, total_fcfa=total_fcfa, maintenant=datetime.now())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)










# from flask import Flask, render_template, request, redirect, url_for, session
# import random
# import string
# from datetime import datetime, timedelta
# from database import get_db_connection
# from reseau import autoriser_appareil_sur_routeur


# app = Flask(__name__)
# app.secret_key = "cle_secrete_wifi_bamako"  # Nécessaire pour mémoriser la session du client et de l'admin
# MOT_DE_PASSE_ADMIN = "admin123"

# def generer_code(taille=6):
#     caracteres = string.ascii_uppercase + string.digits
#     return ''.join(random.choice(caracteres) for _ in range(taille))

# # --- ROUTE 1 : PORTAIL CAPTIF (Clients Wi-Fi) ---
# @app.route("/", methods=["GET", "POST"])
# def login():
#     message = None
#     succes = False
#     temps_restant = None
#     ip_client = request.remote_addr  # Récupère l'adresse IP réseau de l'appareil !

#     conn = get_db_connection()
#     cur = conn.cursor()

#     # 1. Si le client a déjà un ticket actif en mémoire dans son navigateur
#     if "ticket_code" in session:
#         cur.execute("SELECT heure_expiration FROM tickets WHERE code = %s;", (session["ticket_code"],))
#         res = cur.fetchone()
#         if res and res[0] and res[0] > datetime.now():
#             succes = True
#             reste = res[0] - datetime.now()
#             minutes_restantes = int(reste.total_seconds() // 60)
#             message = f"✅ Vous êtes connecté (IP : {ip_client})."
#             temps_restant = f"Temps restant : {minutes_restantes} minutes."
#             cur.close()
#             conn.close()
#             return render_template("login.html", message=message, succes=succes, temps_restant=temps_restant)
#         else:
#             session.pop("ticket_code", None)  # Le temps est écoulé, on le déconnecte !

#     # 2. Si le client soumet un nouveau code
#     if request.method == "POST":
#         code_saisi = request.form.get("code").strip().upper()
        
#         cur.execute("SELECT id, duree_minutes, est_utilise, heure_expiration, ip_appareil FROM tickets WHERE code = %s;", (code_saisi,))
#         ticket = cur.fetchone()
        
#         if ticket is None:
#             message = "❌ Code invalide. Vérifiez votre ticket."
#         elif ticket[2] is True:
#             # Si le ticket est déjà utilisé, on vérifie s'il est expiré ou utilisé par un autre appareil
#             if ticket[3] and ticket[3] < datetime.now():
#                 message = "⏳ Ce ticket est expiré."
#             elif ticket[4] != ip_client:
#                 message = "🚫 Ce ticket est déjà actif sur un autre appareil."
#             else:
#                 session["ticket_code"] = code_saisi
#                 return redirect(url_for("login"))
#         else:
#             # Activation du ticket : on calcule l'heure exacte de fin !
#             expiration = datetime.now() + timedelta(minutes=ticket[1])
#             cur.execute("""
#                 UPDATE tickets 
#                 SET est_utilise = TRUE, heure_expiration = %s, ip_appareil = %s 
#                 WHERE id = %s;
#             """, (expiration, ip_client, ticket[0]))
#             conn.commit()
            
#             session["ticket_code"] = code_saisi
#             autoriser_appareil_sur_routeur(ip_client, code_saisi, ticket[1])
#             cur.close()
#             conn.close()
#             return redirect(url_for("login"))

#         # else:
#         #     # Activation du ticket : on calcule l'heure exacte de fin !
#         #     expiration = datetime.now() + timedelta(minutes=ticket[1])
#         #     cur.execute("""
#         #         UPDATE tickets 
#         #         SET est_utilise = TRUE, heure_expiration = %s, ip_appareil = %s 
#         #         WHERE id = %s;
#         #     """, (expiration, ip_client, ticket[0]))
#         #     conn.commit()

            
#         #     session["ticket_code"] = code_saisi
#         #     cur.close()
#         #     conn.close()
#         #     return redirect(url_for("login"))

#     cur.close()
#     conn.close()
#     return render_template("login.html", message=message, succes=succes, temps_restant=temps_restant)

# # --- ROUTE DE DÉCONNEXION CLIENT ---
# @app.route("/logout")
# def logout():
#     session.pop("ticket_code", None)
#     return redirect(url_for("login"))

# # --- ROUTE 2 : CONNEXION ADMIN ---
# @app.route("/admin_login", methods=["GET", "POST"])
# def admin_login():
#     erreur = None
#     if request.method == "POST":
#         if request.form.get("password") == MOT_DE_PASSE_ADMIN:
#             session["est_admin"] = True
#             return redirect(url_for("admin"))
#         else:
#             erreur = "❌ Mot de passe incorrect."
#     return render_template("admin_login.html", erreur=erreur)

# # --- ROUTE 3 : TABLEAU DE BORD ADMIN PROTÉGÉ ---
# @app.route("/admin", methods=["GET", "POST"])
# def admin():
#     # Sécurité : si pas connecté en tant qu'admin, on renvoie vers le login admin
#     if not session.get("est_admin"):
#         return redirect(url_for("admin_login"))

#     conn = get_db_connection()
#     cur = conn.cursor()

#     if request.method == "POST":
#         duree = int(request.form.get("duree"))
#         nouveau_code = generer_code()
#         cur.execute("INSERT INTO tickets (code, duree_minutes) VALUES (%s, %s);", (nouveau_code, duree))
#         conn.commit()
#         cur.close()
#         conn.close()
#         return redirect(url_for("admin"))

#     cur.execute("SELECT code, duree_minutes, est_utilise, heure_expiration, ip_appareil FROM tickets ORDER BY id DESC;")
#     liste_tickets = cur.fetchall()
    
#     cur.close()
#     conn.close()
#     return render_template("admin.html", tickets=liste_tickets, maintenant=datetime.now())

# if __name__ == "__main__":
#     app.run(host="0.0.0.0", port=5000, debug=True)










# from flask import Flask, render_template, request, redirect, url_for
# import random
# import string
# from database import get_db_connection

# app = Flask(__name__)

# # Fonction utilitaire pour générer un code aléatoire de 6 caractères (ex: A8K9P2)
# def generer_code(taille=6):
#     caracteres = string.ascii_uppercase + string.digits
#     return ''.join(random.choice(caracteres) for _ in range(taille))

# # --- ROUTE 1 : PORTAIL CAPTIF (Page de connexion des clients Wi-Fi) ---
# @app.route("/", methods=["GET", "POST"])
# def login():
#     message = None
#     succes = False

#     if request.method == "POST":
#         code_saisi = request.form.get("code").strip().upper()
        
#         conn = get_db_connection()
#         cur = conn.cursor()
        
#         # On cherche le ticket dans PostgreSQL
#         cur.execute("SELECT id, duree_minutes, est_utilise FROM tickets WHERE code = %s;", (code_saisi,))
#         ticket = cur.fetchone()
        
#         if ticket is None:
#             message = "❌ Code invalide. Vérifiez votre ticket."
#         elif ticket[2] is True:
#             message = "⚠️ Ce ticket a déjà été utilisé."
#         else:
#             # Le ticket est bon ! On le marque comme utilisé
#             cur.execute("UPDATE tickets SET est_utilise = TRUE WHERE id = %s;", (ticket[0],))
#             conn.commit()
            
#             succes = True
#             message = f"✅ Connexion autorisée ! Vous avez accès à Internet pour {ticket[1]} minutes."
#             # NOTE RÉSEAU : C'est exactement ici qu'on enverra l'ordre au routeur Wi-Fi !
            
#         cur.close()
#         conn.close()

#     return render_template("login.html", message=message, succes=succes)

# # --- ROUTE 2 : TABLEAU DE BORD ADMIN (Générer et voir les tickets) ---
# @app.route("/admin", methods=["GET", "POST"])
# def admin():
#     conn = get_db_connection()
#     cur = conn.cursor()

#     # Si l'admin clique sur "Créer un ticket"
#     if request.method == "POST":
#         duree = int(request.form.get("duree"))
#         nouveau_code = generer_code()
        
#         cur.execute(
#             "INSERT INTO tickets (code, duree_minutes) VALUES (%s, %s);",
#             (nouveau_code, duree)
#         )
#         conn.commit()
#         cur.close()
#         conn.close()
#         return redirect(url_for("admin"))

#     # On récupère tous les tickets du plus récent au plus ancien
#     cur.execute("SELECT code, duree_minutes, est_utilise, date_creation FROM tickets ORDER BY id DESC;")
#     liste_tickets = cur.fetchall()
    
#     cur.close()
#     conn.close()
#     return render_template("admin.html", tickets=liste_tickets)

# if __name__ == "__main__":
#     # host="0.0.0.0" permet d'accéder au portail depuis un téléphone sur le même Wi-Fi !
#     app.run(host="0.0.0.0", port=5000, debug=True)
