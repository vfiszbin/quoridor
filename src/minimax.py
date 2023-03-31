import copy


def evaluate(board, player, maximizing_player):
    if maximizing_player :
        player_max = player
    else:
        player_max = 1 - player

    player_distance = len(board.paths_to_closest_objective[player_max])
    opponent_distance = len(board.paths_to_closest_objective[1 - player_max])

    #Détecte une défaite imminente
    if opponent_distance <= 2:
        return -100 #score très bas pour encourager une alternative
    
    # Calcul de la valeur : plus l'adveraire est loin de son objectif et plus le joueur est proche du sien, plus la valeur est grande
    # Il faut que le joueur cherche à s'approcher de son objectif tout en rendant la position de l'adversaire moins favorable
    value = opponent_distance - player_distance

    return value

def minimax(board, player, depth, maximizing_player, walls_around_opponent):
    board.joueur_tour = player
    if depth == 0 or board.reached_objective(player):
        return evaluate(board, player, maximizing_player)

    if maximizing_player:
        max_eval = float('-inf')
        for move in board.get_possible_moves(player, walls_around_opponent):
            new_board = copy.deepcopy(board) #copie d'un nouveau board
            new_board.apply_move(move, player)
            eval = minimax(new_board, 1 - player, depth - 1, False, walls_around_opponent)
            max_eval = max(max_eval, eval)
        return max_eval
    else:
        min_eval = float('inf')
        for move in board.get_possible_moves(player, walls_around_opponent):
            new_board = copy.deepcopy(board) #copie d'un nouveau board
            new_board.apply_move(move, player)
            eval = minimax(new_board, 1 - player, depth - 1, True, walls_around_opponent)
            min_eval = min(min_eval, eval)
        return min_eval
    
def minimax_alpha_beta(board, player, depth, alpha, beta, maximizing_player, walls_around_opponent):
    board.joueur_tour = player
    if depth == 0 or board.reached_objective(player):
        return evaluate(board, player, maximizing_player)

    if maximizing_player:
        max_eval = float('-inf')
        for move in board.get_possible_moves(player, walls_around_opponent):
            new_board = copy.deepcopy(board)  # copie d'un nouveau board
            new_board.apply_move(move, player)
            eval = minimax_alpha_beta(new_board, 1 - player, depth - 1, alpha, beta, False, walls_around_opponent)
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break  # élagage beta
        return max_eval
    else:
        min_eval = float('inf')
        for move in board.get_possible_moves(player, walls_around_opponent):
            new_board = copy.deepcopy(board)  # copie d'un nouveau board
            new_board.apply_move(move, player)
            eval = minimax_alpha_beta(new_board, 1 - player, depth - 1, alpha, beta, True, walls_around_opponent)
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break  # élagage alpha
        return min_eval

    
def get_best_move(board, player, depth, alpha_beta, walls_around_opponent):
    best_move = None
    best_eval = float('-inf')

    moves = board.get_possible_moves(player, walls_around_opponent) #mettre direct dans boucle !!!
    scores = []
    for move in moves:
        new_board = copy.deepcopy(board) #copie d'un nouveau board
        new_board.apply_move(move, player)
        if alpha_beta :
            eval = minimax_alpha_beta(new_board, 1 - player, depth - 1, float('-inf'), float('inf'), False, walls_around_opponent)
        else :
           
            eval = minimax(new_board, 1 - player, depth - 1, False, walls_around_opponent) #init à False car on est déjà sur la 2eme ligne de l'arbre
        
        # Calcul d'un penalty pour éviter les répétitions de mouvements
        if len(board.last_moves[player]) == 2:
            old_decision, old_coords = board.last_moves[player][0]
            new_decision, new_coords = move
            if new_decision == "move" and old_decision == "move" and new_coords == old_coords:
                eval -= 10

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


def minimax_strat(board, depth=5, alpha_beta = True, walls_around_opponent = False):
    return get_best_move(board, board.joueur_tour, depth, alpha_beta, walls_around_opponent)

def minimax_strat_walls_around_opponent(board, depth=2, alpha_beta = True, walls_around_opponent = True):
    depth = adjusted_depth(board, depth)
    return get_best_move(board, board.joueur_tour, depth, alpha_beta, walls_around_opponent)






