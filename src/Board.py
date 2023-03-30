from utils import legal_wall_position, attempt_wall_placement, find_shortest_path_to_closest_objective
from minimax import adjusted_dist
from collections import deque

class Board:
    def __init__(self, posPlayers, posWalls, index_walls_players, joueur_tour, nbLignes, nbCols, lMin, lMax, cMin, cMax, nbActions, n_players=2):
        self.n_players = n_players
        self.posPlayers = posPlayers # positions des joueurs
        self.index_walls_players = index_walls_players
        self.joueur_tour = joueur_tour #quel joueur doit jouer
        self.posWalls = posWalls  # liste des murs placés
        self.nbLignes = nbLignes
        self.nbCols = nbCols
        self.lMin = lMin
        self.lMax = lMax
        self.cMin = cMin
        self.cMax = cMax
        self.last_moves = [deque(maxlen=2), deque(maxlen=2)]  # Stocke les dernier mouvements pour chaque joueur
        self.nbActions = nbActions

        #dès l'initialisaiton du plateau, on calcule les chemins les plus courts vers les objectifs
        self.paths_to_closest_objective = [find_shortest_path_to_closest_objective(self, 0), find_shortest_path_to_closest_objective(self, 1)]
        self.closest_objectives = [self.paths_to_closest_objective[0][-1], self.paths_to_closest_objective[1][-1]]

    def is_valid_move(self, move):
        # vérifie si le mouvement est valide
        pass

    def apply_move(self, move, player):
        # applique le mouvement au plateau
        decision, coords = move
        #si la prochaine action préconisée par la stratégie est de placer un mur
        if decision == "wall":
            ((x1,y1),(x2,y2)) = coords
            self.posWalls[player][self.index_walls_players[player]] = (x1,y1)
            self.posWalls[player][self.index_walls_players[player]+1] = (x2,y2)
            self.index_walls_players[player] += 2
            self.nbActions[player]["wall"] += 1
            #on recalcule les chemins les plus courts vers les objectifs
            self.paths_to_closest_objective = [find_shortest_path_to_closest_objective(self, 0), find_shortest_path_to_closest_objective(self, 1)]
            self.closest_objectives = [self.paths_to_closest_objective[0][-1], self.paths_to_closest_objective[1][-1]]

        #si la prochaine action préconisée par la stratégie est de se déplacer
        elif decision == "move" :
            row,col = coords
            self.posPlayers[player]=(row,col) #mise a jour de la position du joueur
            self.nbActions[player]["move"] += 1
            self.paths_to_closest_objective[player].pop(0) #on avancé d'une case dans le chemin le plus court vers l'objectif

            #on recalcule les chemin le plus court vers les objectifs
            self.paths_to_closest_objective[player] = find_shortest_path_to_closest_objective(self, player) #pas besoin de recalculer celui de l'autre joueur
            self.closest_objectives[player] = self.paths_to_closest_objective[player][-1]
        
        self.last_moves[player].append(move)

    def get_adjacent_positions(self, pos):
        '''Retourne la liste des positions adjacentes à pos'''
        x, y = pos
        adjacent_positions = [
            (x - 1, y), #en haut ?
            (x + 1, y), #en bas
            (x, y - 1), #à gauche
            (x, y + 1) #à droite
        ]
        return [p for p in adjacent_positions if self.lMin <= p[0] < self.lMax and self.cMin <= p[1] < self.cMax] #vérifier condition !!!

    def get_possible_moves(self, player, walls_around_opponent):
        # retourne la liste des mouvements possibles pour le joueur donné
        self.joueur_tour = player
        player_pos = self.posPlayers[player]
        opponent_pos = self.posPlayers[1 - player]

        possible_moves = []
        pos_Walls = self.posWalls[0] + self.posWalls[1]
        # Mouvement
        if walls_around_opponent:
            possible_moves.append(("move", self.paths_to_closest_objective[player][1]))
        else:
            for adj_pos in self.get_adjacent_positions(player_pos):
                if adj_pos not in pos_Walls: #vérifie si un mur ne bloque pas la position 
                    possible_moves.append(("move", adj_pos))

        # Placement des murs
        if self.index_walls_players[player] < (len(self.posWalls[player]) - 1) : #si le joueur peut encore placer des murs
            if not walls_around_opponent:
                wall_coords = attempt_wall_placement(self, player, self.paths_to_closest_objective[1 - player])
                if wall_coords is not None:
                    possible_moves.append(("wall", wall_coords))
            else:
                # Distance des cases à considérer autour de l'adversaire
                distance = adjusted_dist(self, 2)

                start_x = max(opponent_pos[0] - distance, self.lMin)
                end_x = min(opponent_pos[0] + distance, self.lMax)
                start_y = max(opponent_pos[1] - distance, self.cMin)
                end_y = min(opponent_pos[1] + distance, self.cMax)
                
                for x in range(start_x, end_x):
                    for y in range(start_y, end_y):
                        possible_walls = [
                        ("wall", ((x, y),(x,y+1))), #horizontal
                        ("wall", ((x, y),(x+1,y))) #vertical
                        ]

                        for wall in possible_walls: #pour traiter le mur horizontal et vertical
                            _, ((x1,y1),(x2,y2)) = wall
                            # Filtrer les murs qui bloquent complètement un joueur
                            x_prec1,y_prec1 = self.posWalls[player][self.index_walls_players[player]] #sauvegarde les coordonnées précédentes du mur pour le remettre à sa place
                            x_prec2,y_prec2 = self.posWalls[player][self.index_walls_players[player]]
                            if legal_wall_position(self, (x1,y1)):
                                if legal_wall_position(self, (x2,y2)):
                                    #supprime les murs temporaires
                                    self.index_walls_players[player] -= 1
                                    self.posWalls[player][self.index_walls_players[player]] = (x_prec2,y_prec2)
                                    self.index_walls_players[player] -= 1
                                    self.posWalls[player][self.index_walls_players[player]] = (x_prec1,y_prec1)
                                    #ajoute cette action à la liste 
                                    possible_moves.append(wall)
                                else: #si le 2eme morceau de mur n'a pas pu être placé, il faut suppr le 1er morceau temporaire
                                    self.index_walls_players[player] -= 1
                                    self.posWalls[player][self.index_walls_players[player]] = (x_prec1,y_prec1)
        return possible_moves

    def reached_objective(self, player):
        ligne_adverse = self.lMin if player == 1 else self.lMax - 1
        # vérifie si le joueur a atteint son objectif
        return self.posPlayers[player][0] == ligne_adverse