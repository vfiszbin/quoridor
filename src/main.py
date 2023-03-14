# -*- coding: utf-8 -*-

# Nicolas, 2021-03-05
from __future__ import absolute_import, print_function, unicode_literals

import random 
import numpy as np
import sys
from itertools import chain
import copy


import pygame

from pySpriteWorld.gameclass import Game,check_init_game_done
from pySpriteWorld.spritebuilder import SpriteBuilder
from pySpriteWorld.players import Player
from pySpriteWorld.sprite import MovingSprite
from pySpriteWorld.ontology import Ontology
import pySpriteWorld.glo

from search.grid2D import ProblemeGrid2D
from search import probleme

from utils import genere_match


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
    game.fps = 5  # frames per second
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
    allWalls = walls[0] + walls[1]
    nbWalls = len(walls[0])
    assert len(walls[0])==len(walls[1]) # les 2 joueurs doivent avoir le mm nombre de murs
    
    #-------------------------------
    # Fonctions permettant de récupérer les listes des coordonnées
    # d'un ensemble d'objets murs ou joueurs
    #-------------------------------
    
    def wallStates(walls): 
        # donne la liste des coordonnees dez murs
        return [w.get_rowcol() for w in walls]
    
    def playerStates(players):
        # donne la liste des coordonnees dez joueurs
        return [p.get_rowcol() for p in players]
    
   
    #-------------------------------
    # Rapport de ce qui est trouve sut la carte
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
    objectifs =  (allObjectifs[0][random.randint(cMin,cMax-3)], allObjectifs[1][random.randint(cMin,cMax-3)])
    print("Objectif joueur 0 choisi au hasard", objectifs[0])
    print("Objectif joueur 1 choisi au hasard", objectifs[1])

    #-------------------------------
    # Fonctions definissant les positions legales et placement de mur aléatoire
    #-------------------------------
    
    def legal_wall_position(pos):
        row,col = pos
        # une position legale est dans la carte et pas sur un mur deja pose ni sur un joueur
        # attention: pas de test ici qu'il reste un chemin vers l'objectif
        legal = ((pos not in wallStates(allWalls)) and (pos not in playerStates(players)) and row>lMin and row<lMax-1 and col>=cMin and col<cMax)
        if legal == False:
            return False

        #place temporairement le premier morceau de mur pour tester sa validité
        x_prec,y_prec = walls[joueur_tour][index_walls_players[joueur_tour]].get_rowcol()
        walls[joueur_tour][index_walls_players[joueur_tour]].set_rowcol(row,col)
        index_walls_players[joueur_tour] += 1

        path0 = find_shortest_path_to_objective(0)
        path1 = find_shortest_path_to_objective(1)

        if path0[-1] != objectifs[0] or path1[-1] != objectifs[1]:
            #supprime directement le mur temporaire si l'emplacement est illégal
            index_walls_players[joueur_tour] -= 1
            walls[joueur_tour][index_walls_players[joueur_tour]].set_rowcol(x_prec,y_prec)
            return False

        return True
    

    def find_random_wall_location():
        # tire au hasard un couple de position permettant de placer un mur
        while True:
            #tire aléatoirement des coordonnées
            random_loc = (random.randint(lMin,lMax),random.randint(cMin,cMax))
            x_prec1,y_prec1 = walls[joueur_tour][index_walls_players[joueur_tour]].get_rowcol() #sauvegarde les coordonnées précédentes du mur pour le remettre à sa place
            if legal_wall_position(random_loc):  
                inc_pos =[(0,1),(0,-1),(1,0),(-1,0)] 
                random.shuffle(inc_pos)
                for w in inc_pos:
                    #tire aléatoirement des coordonnées adjacentes au premier morceau de mur
                    random_loc_bis = (random_loc[0] + w[0],random_loc[1]+w[1])
                    x_prec2,y_prec2 = walls[joueur_tour][index_walls_players[joueur_tour]].get_rowcol()

                    if legal_wall_position(random_loc_bis):
                        #supprimme les murs temporaires
                        index_walls_players[joueur_tour] -= 1
                        walls[joueur_tour][index_walls_players[joueur_tour]].set_rowcol(x_prec2,y_prec2)
                        index_walls_players[joueur_tour] -= 1
                        walls[joueur_tour][index_walls_players[joueur_tour]].set_rowcol(x_prec1,y_prec1)
                        #retourne les coordonnées possibles pour placer un mur
                        return(random_loc,random_loc_bis)

    
    #-------------------------------
    # Trouve le plus court chemin vers l'objectif avec A*
    #-------------------------------
    

    def find_shortest_path_to_objective(joueur_tour):        
        g = np.ones((nbLignes,nbCols),dtype=bool)  # une matrice remplie par defaut a True  
        for w in wallStates(allWalls):            # on met False quand murs
            g[w]=False
        for i in range(nbLignes):                 # on exclut aussi les bordures du plateau
            g[0][i]=False
            g[1][i]=False
            g[nbLignes-1][i]=False
            g[nbLignes-2][i]=False
            g[i][0]=False
            g[i][1]=False
            g[i][nbLignes-1]=False
            g[i][nbLignes-2]=False
        p = ProblemeGrid2D(posPlayers[joueur_tour], objectifs[joueur_tour], g, 'manhattan')
        path = probleme.astar(p,verbose=False)
        return path
    
    #-------------------------------
    # Stratégies
    #-------------------------------

    def random_strat():
        '''Choisit aléatoirement s'il doit placer à mur (position aléatoire) ou avancer vers l'objectif'''
        mur_ou_deplacement = random.randint(1,2)
        #le joueur choisit de placer un mur
        if (mur_ou_deplacement == 1 and index_walls_players[joueur_tour] < (len(walls[joueur_tour]) - 1)) :
            return ("wall", find_random_wall_location())

        #le joueur se déplace vers son objectif
        else :

            path = find_shortest_path_to_objective(joueur_tour)

            # on fait bouger le joueur 1 d'une case vers son objectif
            # en suivant le chemin trouve avec A* 
            row,col = path[1]
            return ("move", (row,col))

    def move_strat():
        '''Avance toujours vers l'objectif sans placer de murs'''
        path = find_shortest_path_to_objective(joueur_tour)

        # on fait bouger le joueur 1 d'une case vers son objectif
        # en suivant le chemin trouve avec A* 
        row,col = path[1]
        return ("move", (row,col))
        
    
    #-------------------------------
    # Lancement du/des tournoi(s)
    #-------------------------------

    #listes des actions des joueurs que l'on va remplir
    actionsJoueurs =[[],[]] #une liste par joueur

    #les différentes stratégies que l'on veut tester et qui vont concourir lors des tournois
    strategiesATester = [random_strat, move_strat]

    #copie de la position d'origine des murs
    initWallsPos = [[],[]]
    for i in range(0,2):
        for wall in walls[i]:
            initWallsPos[i].append(wall.get_rowcol())

    ###Déroulement du tournoi###
    while True:
        matchs = genere_match(strategiesATester)
        vainqueurs = []
        for match in matchs :
            #Si c'est un joueur seul car nombre impair de joueurs, il gagne d'office lors de ce round
            if len(match) == 1 :
                vainqueurs.append(match[0])
            #S'il y a bien 2 joueurs
            else:
                vainqueur = None

                ###Déroulement d'une partie###
                #(Ré)initialise la partie
                #indices pour garder en mémoire quels murs ont déjà été posés
                index_walls_players = [0,0]

                #Choix du premier à jouer
                joueur_tour = random.randint(0,1)
                        
                #copie des positions de départ des joueurs
                posPlayers = copy.deepcopy(initStates)

                #replace les murs à leur emplacement d'origine
                for i in range(0,2):
                    j = 0
                    for wall in initWallsPos[i]:
                        row,col = initWallsPos[i][j]
                        walls[i][j].set_rowcol(row,col)
                        j+=1

                # mise à jour du plateau de jeu
                game.mainiteration() 
                
                #début de la partie
                for it in range(iterations):
                    #Utilise une stratégie pour décider de la prochaine action
                    decision, coords = match[joueur_tour]() #match est une liste avec les deux stratégies à utiliser

                    #si la prochaine action préconisée par la stratégie est de placer un mur
                    if decision == "wall":
                        ((x1,y1),(x2,y2)) = coords
                        walls[joueur_tour][index_walls_players[joueur_tour]].set_rowcol(x1,y1)
                        walls[joueur_tour][index_walls_players[joueur_tour]+1].set_rowcol(x2,y2)
                        index_walls_players[joueur_tour] += 2

                    #si la prochaine action préconisée par la stratégie est de se déplacer
                    elif decision == "move" :
                        row,col = coords
                        posPlayers[joueur_tour]=(row,col) #mise a jour de la position du joueur
                        players[joueur_tour].set_rowcol(row,col)

                        #vérifie si le joueur a atteint sa case objectif
                        if (row,col) == objectifs[joueur_tour]:
                            print(f"le joueur {joueur_tour} a atteint son but!")
                            vainqueur = joueur_tour
                            break 

                    # mise à jour du plateau de jeu
                    game.mainiteration() 

                    #ajoute l'action à la liste des actions du joueur
                    actionsJoueurs[joueur_tour].append((decision,coords))

                    #c'est à l'autre joueur de jouer au prochain tour
                    if joueur_tour == 0 :
                        joueur_tour = 1
                    else :
                        joueur_tour = 0
                #partie terminée
                vainqueurs.append(match[vainqueur]) #ne garde que le vainqueur pour le round suivant
        #fin de round
        if len(vainqueurs) == 1:
            print(f"Vainqueur du tournoi : {vainqueurs[0]}")
            break
        #S'il reste plusieurs stratégies en lice, on passe au round suivant du tournoi
        else:
            strategiesATester = vainqueurs
    
    pygame.quit()
    
    
    
    
    #-------------------------------
    
        
    
    
   

if __name__ == '__main__':
    main()
    


