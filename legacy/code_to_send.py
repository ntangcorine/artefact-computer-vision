import math as m
#Scheduling de choix de qui va ou.
#on assume que la position des robots est la suivante au lancement de la phase 2 :
#robot 0 : (0,0), 1 : (0,1), 2:(0,2), 3:(0,4), 4:(0,5)

def distance_case_case(case_a, case_b):
    """case_a et case_b sont des tuples (i,j) avec i pour la ligne et j pour la colonne"""
    i1,j1,i2,j2 = case_a[0], case_a[1], case_b[0], case_b[1]
    distance = m.sqrt((i2-i1)**2 + (j2-j1)**2)
    return distance

def choix_phase_2(dispo, robot, balise_prennable):
    """Robot de la forme [(id_robot, nb_balise scanné, (coordonné de sa case de départ)),(),...]
    balise_prennable de la forme [(i,j),...] où (i,j) est la coordonné de la case"""
    robot_trié = sorted(robot, key = lambda x : x[1]) #tri robot par rapport au nb de balise stocké.
    robot_dispo = [x for x in robot_trié if x[1] != 3]
    while balise_prennable:
        chasseur = robot_dispo[0] #robot avec le moins de balise scannée
        #print(chasseur)
        pos_initiale = chasseur[2]
        pos = pos_initiale
        #print("pos : ",pos)
        for i in range(2-chasseur[1]): #le robot chasseur va aller chercher suffisament de balise pour en avoir scannée 2 au total
            balise_distance = sorted([(balise, distance_case_case(balise, pos)) for balise in balise_prennable], key = lambda x:x[1]) #tri en fonction de la distance entre la balise considéré et la position acutelle
            #for x in balise_distance:
              #  print(x[0], x[1])
            next_balise, distance = balise_distance[0] #chasseur va chercher la balise la plus proche de sa position actuelle
            #TO-DO : Dire a chasseur d'aller à next_balise avec une requête
            #print("va chercher la balise en : ", next_balise)
            id = balise_prennable.index(next_balise)
            var = balise_prennable.pop(id)
            #print("a supprimer :",var)
            pos = next_balise
        #A ce niveau là, chasseur a capturé 2 drapeau
        if dispo != 0: #Va chercher une troisième balise si possible.
            balise_distance = sorted([(balise, distance_case_case(balise, pos)) for balise in balise_prennable], key = lambda x:x[1])
            next_balise, distance = balise_distance[0] #chasseur va chercher la balise la plus proche de sa position actuelle
            #TO-DO : Dire a chasseur d'aller à next_balise avec une requête
            #print("balise 3 : ", next_balise)
            id = balise_prennable.index(next_balise)
            var = balise_prennable.pop(id)
            pos = next_balise
            #To-do : dire a chasseur de revenir a pos_initiale
            robot_dispo.pop(0) #chasseur a fini son travail et se met au repos.