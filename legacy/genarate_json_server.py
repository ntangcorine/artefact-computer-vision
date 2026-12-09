# -*- coding: utf-8 -*-
"""
Created on Wed Nov 20 20:47:35 2024

@author: ntang
"""

import json
import time

test_mode=2 #vaut 2 si on en est en mode test et 1 si on est en mode course


def generate_json():  # script de structuration du fichier JSON
    # Calcul du temps écoulé
    elapsed_time = 0 if test_mode else int((time.time() - start_time) * 1000)  # temps depuis le debut de la course en millisecondes

    # Construction de la liste des drapeaux détectés
    markers = [
        {
            "team": flag["team"],
            "id": flag["id"],
            "x": flag["x"],
            "y": flag["y"],
            "col": flag["col"],
            "row": flag["row"],
            "valid": flag["valid"]
        }
        for flag in detected_flags  #detected flags représente la liste de balises trouvés
    ]

    # Construction de l'objet JSON pour l'équipe
    positions = [
        {
            "team": team_id,  #id de notre équipe , je crois 5.2
            "x": pos_x_y_cm[0],  #position en x du robot mammy
            "y": pos_x_y_cm[1], #position en y du robot mammy
            "num_markers": len(detected_flags),  #nombre total de marqueurs
            "markers": markers  #liste des marqueurs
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
#Fonction doit être appelée dans la focntion move _to, strategy_test2 et scanflag
print(json.dumps(generate_json(), indent=4))
