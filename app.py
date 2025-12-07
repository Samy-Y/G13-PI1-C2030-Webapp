"""
G13-Webapp - Application Flask pour contrôler un moteur DC via Arduino
Communication série avec la carte Arduino pour envoyer les commandes de contrôle.
"""

#  ██████╗  ██╗██████╗ 
# ██╔════╝ ███║╚════██╗
# ██║  ███╗╚██║ █████╔╝
# ██║   ██║ ██║ ╚═══██╗
# ╚██████╔╝ ██║██████╔╝
#  ╚═════╝  ╚═╝╚═════╝ 
                     
from flask import Flask, render_template, jsonify, request
import serial
import serial.tools.list_ports
import time
import threading

app = Flask(__name__)

# Configuration série
BAUD_RATE = 9600
arduino = None
arduino_lock = threading.Lock()

# État actuel du moteur (cache côté serveur)
etat_moteur = {
    "vitesse": 0,
    "direction": 1,  # 1 = avant, 0 = arrière
    "actif": False,
    "connecte": False,
    "port": None
}


def lister_ports_serie():
    """Liste tous les ports série disponibles"""
    ports = serial.tools.list_ports.comports()
    return [{"port": port.device, "description": port.description} for port in ports]


def connecter_arduino(port):
    """Établit la connexion série avec l'Arduino"""
    global arduino, etat_moteur
    
    try:
        with arduino_lock:
            if arduino and arduino.is_open:
                arduino.close()
            
            arduino = serial.Serial(port, BAUD_RATE, timeout=1)
            time.sleep(2)  # Attendre que l'Arduino se réinitialise
            
            # Vider le buffer
            arduino.reset_input_buffer()
            arduino.reset_output_buffer()
            
            etat_moteur["connecte"] = True
            etat_moteur["port"] = port
            
            print(f"Connecté à l'Arduino sur {port}")
            return True
    except Exception as e:
        print(f"Erreur de connexion: {e}")
        etat_moteur["connecte"] = False
        etat_moteur["port"] = None
        return False


def deconnecter_arduino():
    """Ferme la connexion série avec l'Arduino"""
    global arduino, etat_moteur
    
    try:
        with arduino_lock:
            if arduino and arduino.is_open:
                # Arrêter le moteur avant de déconnecter
                arduino.write(b"STOP\n")
                time.sleep(0.1)
                arduino.close()
            
            arduino = None
            etat_moteur["connecte"] = False
            etat_moteur["port"] = None
            etat_moteur["actif"] = False
            
            return True
    except Exception as e:
        print(f"Erreur de déconnexion: {e}")
        return False


def envoyer_commande(commande):
    """Envoie une commande à l'Arduino et retourne la réponse"""
    global arduino
    
    if not arduino or not arduino.is_open:
        return {"success": False, "message": "Arduino non connecté"}
    
    try:
        with arduino_lock:
            # Envoyer la commande
            arduino.write(f"{commande}\n".encode())
            time.sleep(0.05)  # Petit délai pour la réponse
            
            # Lire la réponse
            reponse = ""
            if arduino.in_waiting > 0:
                reponse = arduino.readline().decode().strip()
            
            return {"success": True, "reponse": reponse}
    except Exception as e:
        print(f"Erreur d'envoi: {e}")
        etat_moteur["connecte"] = False
        return {"success": False, "message": str(e)}


# ============== ROUTES WEB ==============

@app.route('/')
def index():
    """Page principale avec l'interface de contrôle"""
    return render_template('index.html')


@app.route('/api/ports', methods=['GET'])
def api_lister_ports():
    """API: Liste les ports série disponibles"""
    ports = lister_ports_serie()
    return jsonify({"ports": ports})


@app.route('/api/connecter', methods=['POST'])
def api_connecter():
    """API: Connecter à un port série"""
    data = request.get_json()
    port = data.get('port')
    
    if not port:
        return jsonify({"success": False, "message": "Port non spécifié"})
    
    success = connecter_arduino(port)
    return jsonify({
        "success": success,
        "message": f"Connecté à {port}" if success else "Échec de la connexion",
        "etat": etat_moteur
    })


@app.route('/api/deconnecter', methods=['POST'])
def api_deconnecter():
    """API: Déconnecter de l'Arduino"""
    success = deconnecter_arduino()
    return jsonify({
        "success": success,
        "etat": etat_moteur
    })


@app.route('/api/vitesse', methods=['POST'])
def api_vitesse():
    """API: Définir la vitesse du moteur (0-255)"""
    data = request.get_json()
    vitesse = data.get('vitesse', 0)
    
    # Valider la vitesse
    vitesse = max(0, min(255, int(vitesse)))
    
    result = envoyer_commande(f"V{vitesse}")
    
    if result["success"]:
        etat_moteur["vitesse"] = vitesse
    
    return jsonify({
        "success": result["success"],
        "etat": etat_moteur,
        "reponse": result.get("reponse", "")
    })


@app.route('/api/direction', methods=['POST'])
def api_direction():
    """API: Définir la direction du moteur (0=arrière, 1=avant)"""
    data = request.get_json()
    direction = data.get('direction', 1)
    
    # Valider la direction
    direction = 1 if direction else 0
    
    result = envoyer_commande(f"D{direction}")
    
    if result["success"]:
        etat_moteur["direction"] = direction
    
    return jsonify({
        "success": result["success"],
        "etat": etat_moteur,
        "reponse": result.get("reponse", "")
    })


@app.route('/api/demarrer', methods=['POST'])
def api_demarrer():
    """API: Démarrer le moteur"""
    result = envoyer_commande("START")
    
    if result["success"]:
        etat_moteur["actif"] = True
    
    return jsonify({
        "success": result["success"],
        "etat": etat_moteur,
        "reponse": result.get("reponse", "")
    })


@app.route('/api/arreter', methods=['POST'])
def api_arreter():
    """API: Arrêter le moteur"""
    result = envoyer_commande("STOP")
    
    if result["success"]:
        etat_moteur["actif"] = False
    
    return jsonify({
        "success": result["success"],
        "etat": etat_moteur,
        "reponse": result.get("reponse", "")
    })


@app.route('/api/status', methods=['GET'])
def api_status():
    """API: Obtenir l'état actuel du moteur"""
    # Demander le status à l'Arduino si connecté
    if etat_moteur["connecte"]:
        result = envoyer_commande("STATUS")
        return jsonify({
            "success": True,
            "etat": etat_moteur,
            "reponse_arduino": result.get("reponse", "")
        })
    
    return jsonify({
        "success": True,
        "etat": etat_moteur
    })


if __name__ == '__main__':
    print("=" * 50)
    print("G13-Webapp - Contrôleur Moteur DC")
    print("Application démarée avec succès.")
    print("=" * 50)
    
    # Lancer le serveur accessible sur tout le réseau
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
