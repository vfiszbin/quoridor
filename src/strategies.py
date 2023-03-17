import random
from utils import find_random_wall_location, find_shortest_path_to_objective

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