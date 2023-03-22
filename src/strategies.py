import random
from utils import find_random_wall_location, find_shortest_path_to_objective, legal_wall_position

#-------------------------------
# Stratégies
#-------------------------------
def random_strat(board):
    '''Choisit aléatoirement s'il doit placer à mur (position aléatoire) ou avancer vers l'objectif'''
    mur_ou_deplacement = random.randint(1,2)
    #le joueur choisit de placer un mur
    if (mur_ou_deplacement == 1 and board.index_walls_players[board.joueur_tour] < (len(board.posWalls[board.joueur_tour]) - 1)) :
        return ("wall", find_random_wall_location(board))

    #le joueur se déplace vers son objectif
    else :

        path = find_shortest_path_to_objective(board, board.joueur_tour)

        # on fait bouger le joueur 1 d'une case vers son objectif
        # en suivant le chemin trouve avec A* 
        row,col = path[1]
        return ("move", (row,col))

def move_strat(board):
    '''Avance toujours vers l'objectif sans placer de murs'''
    path = find_shortest_path_to_objective(board, board.joueur_tour)

    # on fait bouger le joueur 1 d'une case vers son objectif
    # en suivant le chemin trouve avec A* 
    row,col = path[1]
    return ("move", (row,col))

def adapt_strat(board):
    '''L'agent adapte son choix d'action selon une fonction d'évaluation qui prend 
    en compte les distances à l'objectif des 2 joueurs, ainsi que le nombre de murs restants'''
    #on récupère la valeur de l'évaluation
    value = adapt_strat_evaluate(board, board.joueur_tour)

    if value >= 0: #le joueur a l'avantage et doit avancer, ou il n'a plus de murs
        path = find_shortest_path_to_objective(board, board.joueur_tour)
        row,col = path[1]
        return ("move", (row,col))
    else: #le joueur n'a pas l'avantage et/ou doit poser un mur
        path = find_shortest_path_to_objective(board, 1 - board.joueur_tour) #chemin de l'adversaire
        wall_coords = attempt_wall_placement(board, 1 - board.joueur_tour, path) #on essaye de placer un mur pour bloquer l'adversaire
        if wall_coords != None: #on a réussi à placer un mur
            return ("wall", wall_coords)
        else: #on n'a pas réussi à placer un mur, on avance vers l'objectif
            path = find_shortest_path_to_objective(board, board.joueur_tour)
            row,col = path[1]
            return ("move", (row,col))

def adapt_strat_evaluate(board, player):
    '''Retourne une valeur estimée pour l'état du jeu, positive si le joueur à l'avantage et devrait avancer, 
    négative sinon (ou s'il est préférable de poser un mur)'''
    #si le joueur n'a plus de murs, il doit avancer dans tous les cas
    if board.index_walls_players[player] == len(board.posWalls[player]):
        return 1
    
    player_distance = len(find_shortest_path_to_objective(board, player))
    opponent_distance = len(find_shortest_path_to_objective(board, 1 - player))

    # Calcul de la valeur : plus l'adveraire est loin de son objectif et plus le joueur est proche du sien, plus la valeur est grande
    value = opponent_distance - player_distance

    return value

def attempt_wall_placement(board, opponent, opponent_path):
    '''Retourne True si le mur peut être placé à la position pos horizontalement ou verticalement, False sinon'''
    current_row, current_col = opponent_path[0]
    next_row, next_col = opponent_path[1]

    #choisit s'il est préférable de placer le mur horizontalement ou verticalement en fonction de l'orientation de l'adversaire
    if current_row == next_row: #l'adversaire se déplace horizontalement, on place le mur verticalement
        inc_pos =[(-1,0),(1,0),(0,-1),(0,1)] #on essaye de placer le mur verticalement en priorité
    else :#l'adversaire se déplace verticalement, on place le mur horizontalement
        inc_pos =[(0,-1),(0,1),(-1,0),(1,0)] #on essaye de placer le mur horizontalement en priorité
       
    #on vérifie que le premier morceau de mur peut être placé
    x_prec1,y_prec1 = board.posWalls[opponent][board.index_walls_players[opponent]] #sauvegarde les coordonnées précédentes du mur pour le remettre à sa place
    if legal_wall_position(board, (next_row, next_col)):  
        #on cherche à placer le 2eme morceau du mur
        for w in inc_pos:
            loc_bis = (next_row + w[0], next_col + w[1])
            x_prec2,y_prec2 = board.posWalls[opponent][board.index_walls_players[opponent]]

            if legal_wall_position(board, loc_bis):
                #supprime les murs temporaires
                board.index_walls_players[opponent] -= 1
                board.posWalls[opponent][board.index_walls_players[opponent]] = (x_prec2,y_prec2)
                board.index_walls_players[opponent] -= 1
                board.posWalls[opponent][board.index_walls_players[opponent]] = (x_prec1,y_prec1)
                #retourne les coordonnées possibles pour placer un mur
                return((next_row, next_col),loc_bis)
        #si le 2eme morceau de mur n'a pas pu être placé, il faut suppr le 1er morceau temporaire
        board.index_walls_players[opponent] -= 1
        board.posWalls[opponent][board.index_walls_players[opponent]] = (x_prec1,y_prec1)
    
    #aucun mur n'a pu être placé
    return None