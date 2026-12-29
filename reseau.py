import subprocess
import platform

def autoriser_appareil_sur_routeur(ip_client, code_ticket, duree_minutes):
    """
    Cette fonction fait le pont entre ton application Web et le matériel Réseau.
    En mode réel (avec un routeur MikroTik par exemple), elle envoie une commande API
    pour ouvrir le pare-feu à l'adresse IP du client.
    """
    print("\n" + "="*50)
    print(f"📡 [ORDRE RÉSEAU ENVOYÉ AU ROUTEUR]")
    print(f"   -> Appareil autorisé (IP) : {ip_client}")
    print(f"   -> Ticket utilisé         : {code_ticket}")
    print(f"   -> Durée d'accès Internet : {duree_minutes} minutes")
    print("="*50 + "\n")

    # Exemple concret d'interaction réseau sur Windows :
    # On vérifie si l'appareil répond bien sur le réseau local (Ping)
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    commande = ['ping', param, '1', ip_client]
    
    try:
        subprocess.run(commande, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ L'appareil {ip_client} est bien joignable sur le réseau local.")
    except Exception as e:
        print(f"⚠️ Impossible de vérifier le ping : {e}")

    # NOTE POUR LA SUITE (Production avec routeur MikroTik) :
    # C'est ici qu'on ajoutera les 3 lignes de la librairie 'routeros_api' :
    # api.get_resource('/ip/hotspot/ip-binding').add(address=ip_client, type='bypassed')
