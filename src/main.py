# -*- coding: utf-8 -*-

# Nicolas, 2021-03-05
from __future__ import absolute_import, print_function, unicode_literals

import random 
import sys
from itertools import chain
import copy
import numpy as np


import pygame

from pySpriteWorld.gameclass import Game,check_init_game_done
from pySpriteWorld.spritebuilder import SpriteBuilder
from pySpriteWorld.players import Player
from pySpriteWorld.sprite import MovingSprite
from pySpriteWorld.ontology import Ontology
import pySpriteWorld.glo



from utils import genere_match, stats_tournois, stats_duels
from minimax import minimax_strat, minimax_strat_walls_around_opponent
from strategies import random_strat, move_strat, adapt_strat, fictitious
from Board import Board


### VARIABLES GLOBALES POUR PARAMETRER LE JEU ###
#les différentes stratégies que l'on veut tester et qui vont concourir lors des tournois
STRATEGIES_A_TESTER = [minimax_strat_walls_around_opponent, minimax_strat, adapt_strat, move_strat, fictitious, random_strat]
TOURNOIS = True #True si on veut faire des tournois, False sinon
NB_TOURNOIS = 100 #nombre de tournois à exécuter
DUELS = False #True si on veut faire des duels, False sinon
NB_DUELS = 2 #nombre de duels à exécuter entre chaque stratégie
################################################

# ---- ---- ---- ---- ---- ----
# ---- Main                ----
# ---- ---- ---- ---- ---- ----

game = Game()

def init(_boardname=None):
    global player,game
    name = _boardname if _boardname is not None else 'mini-quoridorMap'
    game = Game('./Cartes/' + name + '.json', SpriteBuilder)
    game.O = Ontology(True, 'SpriteSheet-32x32/tiny_spritesheet_ontology.csv')
    game.populate_sprite_names(game.O)
    game.fps = 100  # frames per second
    game.mainiteration()
    player = game.player
    
def main():

    #for arg in sys.argv:
    iterations = 100 # default
    if len(sys.argv) == 2:
        iterations = int(sys.argv[1])
    print ("Iterations: ")
    print (iterations)

    init()
    
    #-------------------------------
    # Initialisation
    #-------------------------------
    
    nbLignes = game.spriteBuilder.rowsize
    nbCols = game.spriteBuilder.colsize
    assert nbLignes == nbCols # a priori on souhaite un plateau carre
    lMin=2  # les limites du plateau de jeu (2 premieres lignes utilisees pour stocker les murs)
    lMax=nbLignes-2 
    cMin=2
    cMax=nbCols-2
   
    
    players = [o for o in game.layers['joueur']]
    nbPlayers = len(players)
    
       
           
    # on localise tous les états initiaux (loc du joueur)
    # positions initiales des joueurs
    initStates = [o.get_rowcol() for o in players]
    ligneObjectif = (initStates[1][0],initStates[0][0]) # chaque joueur cherche a atteindre la ligne ou est place l'autre 
    print(ligneObjectif)
    
    # on localise tous les murs
    # sur le layer ramassable    
    walls = [[],[]]
    walls[0] = [o for o in game.layers['ramassable'] if (o.get_rowcol()[0] == 0 or o.get_rowcol()[0] == 1)]  
    walls[1] = [o for o in game.layers['ramassable'] if (o.get_rowcol()[0] == nbLignes-2 or o.get_rowcol()[0] == nbLignes-1)]
    nbWalls = len(walls[0])
    assert len(walls[0])==len(walls[1]) # les 2 joueurs doivent avoir le mm nombre de murs
    
   
    #-------------------------------
    # Rapport de ce qui est trouve sur la carte
    #-------------------------------
    print("lecture carte")
    print("-------------------------------------------")
    print("lignes", nbLignes)
    print("colonnes", nbCols)
    print("Trouvé ", nbPlayers, " joueurs avec ", int(nbWalls/2), " murs chacun" )
    print ("Init states:", initStates)
    print("-------------------------------------------")

    #-------------------------------
    # Carte demo 
    # 2 joueurs 
    # Joueur 0: place au hasard
    # Joueur 1: A*
    #-------------------------------
    
        
    #-------------------------------
    # On choisit une case objectif au hasard pour chaque joueur
    #-------------------------------
    
    allObjectifs = ([(ligneObjectif[0],i) for i in range(cMin,cMax)],[(ligneObjectif[1],i) for i in range(cMin,cMax)])
    print("Tous les objectifs joueur 0", allObjectifs[0])
    print("Tous les objectifs joueur 1", allObjectifs[1])

    #-------------------------------
    # Lancement des duels entre les stratégies
    #-------------------------------

    #listes des actions des joueurs que l'on va remplir
    actionsJoueurs =[[],[]] #une liste par joueur

    #copie de la position d'origine des murs
    initWallsPos = [[],[]]
    for i in range(0,2):
        for wall in walls[i]:
            initWallsPos[i].append(wall.get_rowcol())
    
    #priors à utiliser en fonction des stratégies
    priors = {
        "move_strat":{'move':4,'wall':1},
        "random_strat":{'move':1,'wall':1},
    }

    global STRATEGIES_A_TESTER

    if DUELS == True:
        print ("\nDébut des duels avec les participants suivants: {}".format([strat.__name__ for strat in STRATEGIES_A_TESTER]))
        matrice_victoires = np.zeros((len(STRATEGIES_A_TESTER), len(STRATEGIES_A_TESTER))) #matrice qui va contenir le nombre de victoires de chaque strategie contre chaque autre
        nb_matchs_gagnes = dict() #dictionnaire qui va contenir le nombre de matchs gagnes pour chaque strategie
        nb_matchs_joues = dict() #dictionnaire qui va contenir le nombre de matchs joues pour chaque strategie
        #Chaque stratégie va affronter toutes les autres
        for i in range(len(STRATEGIES_A_TESTER)):
            for j in range(i + 1, len(STRATEGIES_A_TESTER)):
                for d in range(NB_DUELS):
                    if d % 2 == 0: #on alterne les joueurs qui commencent
                        match = [STRATEGIES_A_TESTER[i], STRATEGIES_A_TESTER[j]]
                    else:
                        match = [STRATEGIES_A_TESTER[j], STRATEGIES_A_TESTER[i]]
                    match_over = False
                    vainqueur = None
                    print(f"\nMatch: {match[0].__name__} (en haut) vs {match[1].__name__} (en bas)")

                    ###Déroulement d'une partie###
                    #(Ré)initialise la partie
                    #indices pour garder en mémoire quels murs ont déjà été posés
                    index_walls_players = [0,0]

                    #Choix du premier à jouer
                    joueur_tour = random.randint(0,1)
                            
                    #copie des positions de départ des joueurs et des murs
                    posPlayers = copy.deepcopy(initStates)
                    posWalls = copy.deepcopy(initWallsPos)

                    #replace les personnages du jeu à leur emplacement d'origine
                    players[0].set_rowcol(posPlayers[0][0], posPlayers[0][1])
                    players[1].set_rowcol(posPlayers[1][0], posPlayers[1][1])

                    #replace les murs du jeu à leur emplacement d'origine
                    for s in range(0,2):
                        p = 0
                        for wall in initWallsPos[s]:
                            row,col = initWallsPos[s][p]
                            walls[s][p].set_rowcol(row,col)
                            p+=1

                    #initialise le compte d'actions pour chaque joueur (prior) en fonction de la stratégie
                    nbActions = [priors.get(match[0].__name__, {'move':1,'wall':1}), priors.get(match[1].__name__, {'move':1,'wall':1})]
                    
                    board = Board(posPlayers, posWalls, index_walls_players, joueur_tour, nbLignes, nbCols, lMin, lMax, cMin, cMax, nbActions)
                    
                    # mise à jour du plateau de jeu
                    game.mainiteration() 
                    
                    #début de la partie
                    for it in range(iterations):
                        #Utilise une stratégie pour décider de la prochaine action
                        decision, coords = match[board.joueur_tour](board) #match est une liste avec les deux stratégies à utiliser

                        board.apply_move((decision, coords), board.joueur_tour) #applique l'action sur les données du board
                        
                        #Puis applique l'action visuellement sur le jeu
                        #si la prochaine action préconisée par la stratégie est de placer un mur
                        if decision == "wall":
                            ((x1,y1),(x2,y2)) = coords
                            walls[board.joueur_tour][board.index_walls_players[board.joueur_tour] - 2].set_rowcol(x1,y1)
                            walls[board.joueur_tour][board.index_walls_players[board.joueur_tour] - 1].set_rowcol(x2,y2)

                        #si la prochaine action préconisée par la stratégie est de se déplacer
                        elif decision == "move" :
                            row,col = coords
                            players[board.joueur_tour].set_rowcol(row,col)

                            #vérifie si le joueur a atteint une case objectif
                            if (row,col) in allObjectifs[board.joueur_tour]:
                                vainqueur = board.joueur_tour
                                match_over = True 

                        # mise à jour du plateau de jeu
                        game.mainiteration() 

                        #ajoute l'action à la liste des actions du joueur
                        actionsJoueurs[board.joueur_tour].append((decision,coords))

                        #c'est à l'autre joueur de jouer au prochain tour
                        board.joueur_tour = 1 - board.joueur_tour

                        if match_over:
                            break

                    #partie terminée
                    if vainqueur != None:
                        print(f"Vainqueur du match : {match[vainqueur].__name__}")
                        nb_matchs_gagnes[match[vainqueur]] = nb_matchs_gagnes.get(match[vainqueur], 0) + 1
                        nb_matchs_joues[match[vainqueur]] = nb_matchs_joues.get(match[vainqueur], 0) + 1
                        nb_matchs_joues[match[1-vainqueur]] = nb_matchs_joues.get(match[1-vainqueur], 0) + 1

                        if STRATEGIES_A_TESTER[i] == match[vainqueur]:
                            matrice_victoires[i][j] += 1
                        else:
                            matrice_victoires[j][i] += 1
                    else:
                        print("Match nul")
                        nb_matchs_joues[match[0]] = nb_matchs_joues.get(match[0], 0) + 1
                        nb_matchs_joues[match[1]] = nb_matchs_joues.get(match[1], 0) + 1
        #affiche les stats des duels                 
        stats_duels(STRATEGIES_A_TESTER, nb_matchs_gagnes, nb_matchs_joues, matrice_victoires)
            

    
    #-------------------------------
    # Lancement du/des tournoi(s)
    #-------------------------------

    if TOURNOIS == True:
        nb_tournois_gagnes = dict() #dictionnaire qui va contenir le nombre de tournois gagnes pour chaque strategie
        nb_matchs_gagnes = dict() #dictionnaire qui va contenir le nombre de matchs gagnes pour chaque strategie
        nb_matchs_joues = dict() #dictionnaire qui va contenir le nombre de matchs joues pour chaque strategie
        

        print ("\nDébut des tournois avec les participants suivants: {}".format([strat.__name__ for strat in STRATEGIES_A_TESTER]))
        for t in range(NB_TOURNOIS): #on peut lancer plusieurs tournois
            print(f"\n======TOURNOI {t+1}======")
            strategies = copy.deepcopy(STRATEGIES_A_TESTER)
            ###Déroulement du tournoi###
            while True:
                matchs = genere_match(strategies)
                vainqueurs = []
                for match in matchs :
                    #Si c'est un joueur seul car nombre impair de joueurs, il gagne d'office lors de ce round
                    if len(match) == 1 :
                        vainqueurs.append(match[0])
                    #S'il y a bien 2 joueurs
                    else: 
                        match_over = False
                        vainqueur = None
                        print(f"\nMatch: {match[0].__name__} (en haut) vs {match[1].__name__} (en bas)")

                        ###Déroulement d'une partie###
                        #(Ré)initialise la partie
                        #indices pour garder en mémoire quels murs ont déjà été posés
                        index_walls_players = [0,0]

                        #Choix du premier à jouer
                        joueur_tour = random.randint(0,1)
                                
                        #copie des positions de départ des joueurs et des murs
                        posPlayers = copy.deepcopy(initStates)
                        posWalls = copy.deepcopy(initWallsPos)

                        #replace les personnages du jeu à leur emplacement d'origine
                        players[0].set_rowcol(posPlayers[0][0], posPlayers[0][1])
                        players[1].set_rowcol(posPlayers[1][0], posPlayers[1][1])

                        #replace les murs du jeu à leur emplacement d'origine
                        for i in range(0,2):
                            j = 0
                            for wall in initWallsPos[i]:
                                row,col = initWallsPos[i][j]
                                walls[i][j].set_rowcol(row,col)
                                j+=1
                        
                        #initialise le compte d'actions pour chaque joueur (prior) en fonction de la stratégie
                        nbActions = [priors.get(match[0].__name__, {'move':1,'wall':1}), priors.get(match[1].__name__, {'move':1,'wall':1})]

                        board = Board(posPlayers, posWalls, index_walls_players, joueur_tour, nbLignes, nbCols, lMin, lMax, cMin, cMax, nbActions)
                        
                        # mise à jour du plateau de jeu
                        game.mainiteration() 
                        
                        #début de la partie
                        for it in range(iterations):
                            #Utilise une stratégie pour décider de la prochaine action
                            decision, coords = match[board.joueur_tour](board) #match est une liste avec les deux stratégies à utiliser

                            board.apply_move((decision, coords), board.joueur_tour) #applique l'action sur les données du board
                            
                            #Puis applique l'action visuellement sur le jeu
                            #si la prochaine action préconisée par la stratégie est de placer un mur
                            if decision == "wall":
                                ((x1,y1),(x2,y2)) = coords
                                walls[board.joueur_tour][board.index_walls_players[board.joueur_tour] - 2].set_rowcol(x1,y1)
                                walls[board.joueur_tour][board.index_walls_players[board.joueur_tour] - 1].set_rowcol(x2,y2)

                            #si la prochaine action préconisée par la stratégie est de se déplacer
                            elif decision == "move" :
                                row,col = coords
                                players[board.joueur_tour].set_rowcol(row,col)

                                #vérifie si le joueur a atteint une case objectif
                                if (row,col) in allObjectifs[board.joueur_tour]:
                                    vainqueur = board.joueur_tour
                                    match_over = True 

                            # mise à jour du plateau de jeu
                            game.mainiteration() 

                            #ajoute l'action à la liste des actions du joueur
                            actionsJoueurs[board.joueur_tour].append((decision,coords))

                            #c'est à l'autre joueur de jouer au prochain tour
                            board.joueur_tour = 1 - board.joueur_tour

                            if match_over:
                                break

                        #partie terminée
                        if vainqueur != None:
                            vainqueurs.append(match[vainqueur]) #ne garde que le vainqueur pour le round suivant
                            print(f"Vainqueur du match : {match[vainqueur].__name__}")
                            nb_matchs_gagnes[match[vainqueur]] = nb_matchs_gagnes.get(match[vainqueur], 0) + 1
                            nb_matchs_joues[match[vainqueur]] = nb_matchs_joues.get(match[vainqueur], 0) + 1
                            nb_matchs_joues[match[1-vainqueur]] = nb_matchs_joues.get(match[1-vainqueur], 0) + 1
                        else:
                            print("Match nul")
                            vainqueurs.append(match[0])
                            vainqueurs.append(match[1])
                            nb_matchs_joues[match[0]] = nb_matchs_joues.get(match[0], 0) + 1
                            nb_matchs_joues[match[1]] = nb_matchs_joues.get(match[1], 0) + 1

                #fin de round
                if len(vainqueurs) == 1:
                    print(f"\nVainqueur du tournoi : {vainqueurs[0].__name__}")
                    nb_tournois_gagnes[vainqueurs[0]] = nb_tournois_gagnes.get(vainqueurs[0], 0) + 1
                    break
                #S'il reste plusieurs stratégies en lice, on passe au round suivant du tournoi
                else:
                    strategies = vainqueurs
        
        #affiche les stats du tournoi
        stats_tournois(STRATEGIES_A_TESTER, nb_matchs_gagnes, nb_matchs_joues, nb_tournois_gagnes, NB_TOURNOIS)
    
    pygame.quit()
    
    
    
    
    #-------------------------------
    
        
    
    
   

if __name__ == '__main__':
    main()
    


