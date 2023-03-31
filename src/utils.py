import random
import numpy as np
from search.grid2D import ProblemeGrid2D
from search import probleme
import pandas as pd

#-------------------------------
# Fonction permettant de générer un match aléatoire
#-------------------------------

def genere_match(participants):
	'''Génère une liste de matchs (1c1) aléatoires entre les éléments de la liste participants donnée en argument'''

	if len(participants) <= 1:
		print("Il faut au moins 2 participants pour organiser un match !")
		exit(1)

	# Mélanger la liste des participants
	random.shuffle(participants)
	nb_matchs = len(participants) // 2
	joueurs_en_paire = nb_matchs * 2
	# Générer le bracket de tournoi
	matchs = []

	i = 0
	while (i < joueurs_en_paire):
		matchs.append([participants[i], participants[i+1]])
		i+=2

	# Si un joueur n'a pas de partenaire pour ce round (car nombre impair de joueurs)
	if (joueurs_en_paire < len(participants)):
		matchs.append([participants[i]]) #il est seul dans un "match" donc directement vainqueur

	return matchs

#-------------------------------
# Fonctions definissant les positions legales et placement de mur aléatoire
#-------------------------------

def legal_wall_position(board, pos):
	row,col = pos
	# une position legale est dans la carte et pas sur un mur deja pose ni sur un joueur
	# attention: pas de test ici qu'il reste un chemin vers l'objectif
	legal = ((pos not in board.posWalls[0] + board.posWalls[1]) and (pos not in board.posPlayers) and row>board.lMin and row<board.lMax-1 and col>=board.cMin and col<board.cMax)
	if legal == False:
		return False

	#place temporairement le premier morceau de mur pour tester sa validité
	x_prec,y_prec = board.posWalls[board.joueur_tour][board.index_walls_players[board.joueur_tour]]
	board.posWalls[board.joueur_tour][board.index_walls_players[board.joueur_tour]] = (row,col)
	board.index_walls_players[board.joueur_tour] += 1

	#cherche s'il existe toujour un chemin vers l'objectif pour chaque joueur
	path0 = find_shortest_path_to_objective(board, 0, board.closest_objectives[0])
	path1 = find_shortest_path_to_objective(board, 1, board.closest_objectives[1])

	if path0[-1] != board.closest_objectives[0] or path1[-1] != board.closest_objectives[1]:
		#supprime directement le mur temporaire si l'emplacement est illégal
		board.index_walls_players[board.joueur_tour] -= 1
		board.posWalls[board.joueur_tour][board.index_walls_players[board.joueur_tour]] = (x_prec,y_prec)
		return False

	return True


def find_random_wall_location(board):
	# tire au hasard un couple de position permettant de placer un mur
	while True:
		#tire aléatoirement des coordonnées
		random_loc = (random.randint(board.lMin,board.lMax),random.randint(board.cMin,board.cMax))
		x_prec1,y_prec1 = board.posWalls[board.joueur_tour][board.index_walls_players[board.joueur_tour]] #sauvegarde les coordonnées précédentes du mur pour le remettre à sa place
		if legal_wall_position(board, random_loc):  
			inc_pos =[(0,1),(0,-1),(1,0),(-1,0)] 
			random.shuffle(inc_pos)
			for w in inc_pos:
				#tire aléatoirement des coordonnées adjacentes au premier morceau de mur
				random_loc_bis = (random_loc[0] + w[0],random_loc[1]+w[1])
				x_prec2,y_prec2 = board.posWalls[board.joueur_tour][board.index_walls_players[board.joueur_tour]]

				if legal_wall_position(board, random_loc_bis):
					#supprime les murs temporaires
					board.index_walls_players[board.joueur_tour] -= 1
					board.posWalls[board.joueur_tour][board.index_walls_players[board.joueur_tour]] = (x_prec2,y_prec2)
					board.index_walls_players[board.joueur_tour] -= 1
					board.posWalls[board.joueur_tour][board.index_walls_players[board.joueur_tour]] = (x_prec1,y_prec1)
					#retourne les coordonnées possibles pour placer un mur
					return(random_loc,random_loc_bis)
			#si le 2eme morceau de mur n'a pas pu être placé, il faut suppr le 1er morceau temporaire
			board.index_walls_players[board.joueur_tour] -= 1
			board.posWalls[board.joueur_tour][board.index_walls_players[board.joueur_tour]] = (x_prec1,y_prec1)


def attempt_wall_placement(board, player, opponent_path):
    '''Retourne les coodonnées d'un mur si le mur peut être placé à la position pos horizontalement ou verticalement, None sinon.
	La fonction va choisir une mur horizontal ou vertical en fonction de l'orientation de l'adversaire'''
    if len(opponent_path) < 2: #si l'adversaire ne bouge plus, on ne peut pas placer de mur
        return None
    current_row, current_col = opponent_path[0]
    next_row, next_col = opponent_path[1]

    #choisit s'il est préférable de placer le mur horizontalement ou verticalement en fonction de l'orientation de l'adversaire
    if current_row == next_row: #l'adversaire se déplace horizontalement, on place le mur verticalement
        inc_pos =[(-1,0),(1,0),(0,-1),(0,1)] #on essaye de placer le mur verticalement en priorité
    else :#l'adversaire se déplace verticalement, on place le mur horizontalement
        inc_pos =[(0,-1),(0,1),(-1,0),(1,0)] #on essaye de placer le mur horizontalement en priorité
       
    #on vérifie que le premier morceau de mur peut être placé
    x_prec1,y_prec1 = board.posWalls[player][board.index_walls_players[player]] #sauvegarde les coordonnées précédentes du mur pour le remettre à sa place
    if legal_wall_position(board, (next_row, next_col)):  
        #on cherche à placer le 2eme morceau du mur
        for w in inc_pos:
            loc_bis = (next_row + w[0], next_col + w[1])
            x_prec2,y_prec2 = board.posWalls[player][board.index_walls_players[player]]

            if legal_wall_position(board, loc_bis):
                #supprime les murs temporaires
                board.index_walls_players[player] -= 1
                board.posWalls[player][board.index_walls_players[player]] = (x_prec2,y_prec2)
                board.index_walls_players[player] -= 1
                board.posWalls[player][board.index_walls_players[player]] = (x_prec1,y_prec1)
                #retourne les coordonnées possibles pour placer un mur
                return((next_row, next_col),loc_bis)
        #si le 2eme morceau de mur n'a pas pu être placé, il faut suppr le 1er morceau temporaire
        board.index_walls_players[player] -= 1
        board.posWalls[player][board.index_walls_players[player]] = (x_prec1,y_prec1)
    
    #aucun mur n'a pu être placé
    return None


#-------------------------------
# Trouve le plus court chemin vers l'objectif avec A*
#-------------------------------


def find_shortest_path_to_objective(board, joueur_tour, objectif):        
	g = np.ones((board.nbLignes, board.nbCols),dtype=bool)  # une matrice remplie par defaut a True  
	for w in board.posWalls[0] + board.posWalls[1]:            # on met False quand murs
		g[w]=False
	for i in range(board.nbLignes):                 # on exclut aussi les bordures du plateau
		g[0][i]=False
		g[1][i]=False
		g[board.nbLignes-1][i]=False
		g[board.nbLignes-2][i]=False
		g[i][0]=False
		g[i][1]=False
		g[i][board.nbLignes-1]=False
		g[i][board.nbLignes-2]=False
	p = ProblemeGrid2D(board.posPlayers[joueur_tour], objectif, g, 'manhattan')
	path = probleme.astar(p,verbose=False)
	return path

def find_shortest_path_to_closest_objective(board, joueur_tour):
	'''Trouve le plus court chemin vers la case de la ligne adverse la plus proche (l'objectif)'''
	#on trouve la case de la ligne adverse la plus proche à vol d'oiseau
	ligne_adverse = board.lMin if joueur_tour == 1 else board.lMax - 1
	case_plus_proche_vol_oiseau = (ligne_adverse, board.posPlayers[joueur_tour][1])
	path_to_case_plus_proche_vol_oiseau = find_shortest_path_to_objective(board, joueur_tour, case_plus_proche_vol_oiseau)

	dist_min = len(path_to_case_plus_proche_vol_oiseau)
	path_min = path_to_case_plus_proche_vol_oiseau

	#on regarde ensuite si les cases à gauche de la case la plus proche à vol d'oiseau sont plus proches
	#on arrête de chercher dès qu'on trouve une case plus éloignée et non plus proche
	col = case_plus_proche_vol_oiseau[1] - 1
	while col >= board.cMin:
		case = (ligne_adverse, col)
		path = find_shortest_path_to_objective(board, joueur_tour, case)
		if len(path) < dist_min:
			dist_min = len(path)
			path_min = path
		else:
			break
		col -= 1
	
	#on fait de même pour les cases à droite de la case la plus proche à vol d'oiseau
	col = case_plus_proche_vol_oiseau[1] + 1
	while col < board.cMax:
		case = (ligne_adverse, col)
		path = find_shortest_path_to_objective(board, joueur_tour, case)
		if len(path) < dist_min:
			dist_min = len(path)
			path_min = path
		else:
			break
		col += 1

	return path_min
	
#-------------------------------
# Fonctions permettant de récupérer les listes des coordonnées
# d'un ensemble d'objets murs ou joueurs
#-------------------------------

def wallStates(walls): 
	# donne la liste des coordonnees des murs
	return [w.get_rowcol() for w in walls]

def playerStates(players):
	# donne la liste des coordonnees des joueurs
	return [p.get_rowcol() for p in players]


#-------------------------------
# Fonction de calcul de statistiques à la fin d'un tournoi ou des duels
#-------------------------------

def stats_duels(participants, nb_matchs_gagnes, nb_matchs_joues, matrice_victoires):
	'''Calcule et affiche les statistiques à la fin des duels'''
	print("\n=====================================\n")
	print("======Statistiques des tournois======\n")
	noms_participants = [strat.__name__ for strat in participants]
	# Création d'un DataFrame pandas pour afficher la matrice avec des étiquettes de lignes et de colonnes
	victoires_df = pd.DataFrame(matrice_victoires, index=noms_participants, columns=noms_participants)
	print(victoires_df.astype(int))
	print()
	for participant in participants:
		nb_victoires_matchs = nb_matchs_gagnes.get(participant, 0)
		nb_matchs = nb_matchs_joues.get(participant, 0)
		taux_victoires_matchs = (nb_victoires_matchs / nb_matchs) * 100
		print(f"La stratégie {participant.__name__} a gagné {nb_victoires_matchs} matchs sur {nb_matchs} ({taux_victoires_matchs:.2f}%)")

def stats_tournois(participants, nb_matchs_gagnes, nb_matchs_joues, nb_tournois_gagnes, nb_tournois):
	'''Calcule et affiche les statistiques à la fin des tournois'''
	print("\n=====================================\n")
	print("======Statistiques des tournois======")
	for participant in participants:
		nb_victoires_matchs = nb_matchs_gagnes.get(participant, 0)
		nb_matchs = nb_matchs_joues.get(participant, 0)
		taux_victoires_matchs = (nb_victoires_matchs / nb_matchs) * 100
		nb_victoires_tournois = nb_tournois_gagnes.get(participant, 0)
		taux_victoires_tournois = (nb_victoires_tournois / nb_tournois) * 100
		print(f"La stratégie {participant.__name__} a gagné {nb_victoires_matchs} matchs sur {nb_matchs} ({taux_victoires_matchs:.2f}%) et {nb_victoires_tournois} tournois sur {nb_tournois} ({taux_victoires_tournois:.2f}%)")