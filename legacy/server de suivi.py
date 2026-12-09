import json
import time

# Variables globales pour stocker les données nécessaires
start_time = time.time()
test_mode = True  # si en autonome vrai, sinon false
team_id = "5.2"  # Identifiant de l'équipe
captured_flags = []  # Liste des drapeaux capturés

def generate_json(): # script de structuration du fichierjson
    # Calcul du temps écoulé
    elapsed_time = 0 if test_mode else int((time.time() - start_time) * 1000)

    # Construction de la liste des drapeaux capturés
    markers = [
        {
            "team": flag["team"],
            "id": flag["id"],
            "col": flag["col"],
            "row": flag["row"],
            "time": flag["time"],
            "valid": flag["valid"]
        }
        for flag in captured_flags
    ]

    # Construction de l'objet JSON pour l'équipe
    positions = [
        {
            "team": team_id,
            "x": pos_x_y_cm[0],
            "y": pos_x_y_cm[1],
            "num_markers": len(captured_flags),
            "markers": markers
        }
    ]

    # Construction de l'objet JSON final
    data = {
        "status": 2 if test_mode else 1,
        "elapsed": elapsed_time,
        "positions": positions
    }

    # Enregistrement dans un fichier JSON
    with open("robot_status.json", "w") as f:
        json.dump(data, f, indent=4)

    return data


# Exemple d'appel après déplacement
def update_position():
    generate_json()  # Mise à jour du fichier JSON
