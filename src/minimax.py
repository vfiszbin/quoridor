from utils import find_shortest_path_to_objective, wallStates, legal_wall_position
import copy


def evaluate(board, player, maximizing_player):
    # retourne une valeur estimée pour l'état du jeu, positive pour un avantage du joueur
    if maximizing_player :
        player_max = player
    else:
        player_max = 1 - player

    player_distance = len(find_shortest_path_to_objective(board, player_max))
    opponent_distance = len(find_shortest_path_to_objective(board, 1 - player_max))

    # Calcul de la valeur : plus l'adveraire est loin de son objectif et plus le joueur est proche du sien, plus la valeur est grande
    # Ici, on donne une valeur plus importante à la distance de l'adversaire par rapport à la distance du joueur
    # Il faut que le joueur cherche à s'approcher de son objectif tout en rendant la position de l'adversaire moins favorable
    value = opponent_distance - player_distance

    return value

def minimax(board, player, depth, maximizing_player):
    board.joueur_tour = player
    if depth == 0 or board.reached_objective(player):
        return evaluate(board, player, maximizing_player)

    if maximizing_player:
        max_eval = float('-inf')
        for move in board.get_possible_moves(player):
            new_board = copy.deepcopy(board) #copie d'un nouveau board
            new_board.apply_move(move, player)
            eval = minimax(new_board, 1 - player, depth - 1, False)
            max_eval = max(max_eval, eval)
        return max_eval
    else:
        min_eval = float('inf')
        for move in board.get_possible_moves(player):
            new_board = copy.deepcopy(board) #copie d'un nouveau board
            new_board.apply_move(move, player)
            eval = minimax(new_board, 1 - player, depth - 1, True)
            min_eval = min(min_eval, eval)
        return min_eval
    
def minimax_alpha_beta(board, player, depth, alpha, beta, maximizing_player):
    board.joueur_tour = player
    if depth == 0 or board.reached_objective(player):
        return evaluate(board, player, maximizing_player)

    if maximizing_player:
        max_eval = float('-inf')
        for move in board.get_possible_moves(player):
            new_board = copy.deepcopy(board)  # copie d'un nouveau board
            new_board.apply_move(move, player)
            eval = minimax_alpha_beta(new_board, 1 - player, depth - 1, alpha, beta, False)
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break  # élagage beta
        return max_eval
    else:
        min_eval = float('inf')
        for move in board.get_possible_moves(player):
            new_board = copy.deepcopy(board)  # copie d'un nouveau board
            new_board.apply_move(move, player)
            eval = minimax_alpha_beta(new_board, 1 - player, depth - 1, alpha, beta, True)
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break  # élagage alpha
        return min_eval

    
def get_best_move(board, player, depth, alpha_beta):
    best_move = None
    best_eval = float('-inf')

    moves = board.get_possible_moves(player) #mettre direct dans boucle !!!
    scores = []
    for move in moves:
        new_board = copy.deepcopy(board) #copie d'un nouveau board
        new_board.apply_move(move, player)
        if alpha_beta :
            eval = minimax_alpha_beta(new_board, 1 - player, depth - 1, float('-inf'), float('inf'), False)
        else :
            eval = minimax(new_board, 1 - player, depth - 1, False) #init à False car on est déjà sur la 2eme ligne de l'arbre
        scores.append(eval)
        if eval > best_eval:
            best_eval = eval
            best_move = move

    return best_move

def adjusted_depth(board, base_depth):
    total_walls = len(board.posWalls[0]) * 2  # Nombre total de murs
    walls_placed = board.index_walls_players[0] + board.index_walls_players[1]  # Nombre de murs placés par les deux joueurs
    walls_placed_percentage = walls_placed / total_walls

    # Augmenter la depth en fonction du pourcentage de murs placés
    # Par exemple, ajouter 1 à la profondeur de base lorsque 50 % des murs sont placés,
    # et ajouter 2 lorsque 75 % des murs sont placés ...
    additional_depth = int(walls_placed_percentage * 3)
    new_depth = base_depth + additional_depth

    return new_depth

def adjusted_dist(board, base_dist):
    total_walls = len(board.posWalls[0]) * 2  # Nombre total de murs
    walls_placed = board.index_walls_players[0] + board.index_walls_players[1]  # Nombre de murs placés par les deux joueurs
    walls_placed_percentage = walls_placed / total_walls

    # Augmentez la distance en fonction du pourcentage de murs placés
    additional_dist = int(walls_placed_percentage * 1.5)
    new_dist = base_dist + additional_dist

    return new_dist


def minimax_strat(board, depth=2, alpha_beta = True):
    depth = adjusted_depth(board, depth)
    return get_best_move(board, board.joueur_tour, depth, alpha_beta)






