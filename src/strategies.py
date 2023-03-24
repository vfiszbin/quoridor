import random
from utils import find_random_wall_location, find_shortest_path_to_objective, attempt_wall_placement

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
        wall_coords = attempt_wall_placement(board, board.joueur_tour, path) #on essaye de placer un mur pour bloquer l'adversaire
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


def fictitious(board):
    matGains ={'move':{'move':7,'wall':10},'wall':{'move':2,'wall':7}}
    actions = ['move','wall']

    expectedGain = {'move':0,'wall':0}
    bestAction = actions[0]
    bestGain =0
    nbTotalActions = board.nbActions[board.joueur_tour]["move"] + board.nbActions[board.joueur_tour]["wall"]

    for actionMe in actions: 
        for actionOther in actions: 
            expectedGain[actionMe] += (board.nbActions[board.joueur_tour][actionMe]/nbTotalActions)*matGains[actionMe][actionOther]
        if expectedGain[actionMe]>bestGain:
            bestAction=actionMe
            bestGain=expectedGain[actionMe]

    if bestAction == "move": #avancer
        path = find_shortest_path_to_objective(board, board.joueur_tour)
        # on fait bouger le joueur 1 d'une case vers son objectif
        # en suivant le chemin trouve avec A* 
        row,col = path[1]
        return ("move", (row,col))

    else : #poser un mur
        path = find_shortest_path_to_objective(board, 1 - board.joueur_tour) #chemin de l'adversaire
        wall_coords = attempt_wall_placement(board, board.joueur_tour, path) #on essaye de placer un mur pour bloquer l'adversaire
        if wall_coords != None: #on a réussi à placer un mur
            return ("wall", wall_coords)
        else: #on n'a pas réussi à placer un mur, on avance vers l'objectif
            path = find_shortest_path_to_objective(board, board.joueur_tour)
            row,col = path[1]
            return ("move", (row,col))