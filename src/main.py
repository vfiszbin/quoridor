# -*- coding: utf-8 -*-

# Nicolas, 2021-03-05
from __future__ import absolute_import, print_function, unicode_literals

import random 
import numpy as np
import sys
from itertools import chain


import pygame

from pySpriteWorld.gameclass import Game,check_init_game_done
from pySpriteWorld.spritebuilder import SpriteBuilder
from pySpriteWorld.players import Player
from pySpriteWorld.sprite import MovingSprite
from pySpriteWorld.ontology import Ontology
import pySpriteWorld.glo

from search.grid2D import ProblemeGrid2D
from search import probleme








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
    allWalls = walls[0]+walls[1]
    nbWalls = len(walls[0])
    assert len(walls[0])==len(walls[1]) # les 2 joueurs doivent avoir le mm nombre de murs
    
    print("allWalls")
    print(len(walls[0]))
    print()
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
        allWalls = walls[0]+walls[1]
        legal = ((pos not in wallStates(allWalls)) and (pos not in playerStates(players)) and row>lMin and row<lMax-1 and col>=cMin and col<cMax)
        if legal == False:
            return False

        x_prec,y_prec = walls[joueur_tour][index_walls_players[joueur_tour]].get_rowcol()
        walls[joueur_tour][index_walls_players[joueur_tour]].set_rowcol(row,col)
        path0 = find_shortest_path_to_objective(0)
        path1 = find_shortest_path_to_objective(1)
        walls[joueur_tour][index_walls_players[joueur_tour]].set_rowcol(x_prec,y_prec)

        print(f"{len(path0)} {len(path1)}")
        if len(path0) == 0 or len(path1) == 0:
            return False

        return True

    def draw_random_wall_location():
        # tire au hasard un couple de position permettant de placer un mur
        while True:
            random_loc = (random.randint(lMin,lMax),random.randint(cMin,cMax))
            if legal_wall_position(random_loc):  
                inc_pos =[(0,1),(0,-1),(1,0),(-1,0)] 
                random.shuffle(inc_pos)
                for w in inc_pos:
                    random_loc_bis = (random_loc[0] + w[0],random_loc[1]+w[1])
                    if legal_wall_position(random_loc_bis):
                        return(random_loc,random_loc_bis)

    #-------------------------------
    # Le joueur 0 place tous les murs au hasard
    #-------------------------------
                    
                     
    # for i in range(0,len(walls[0]),2): 
    #     ((x1,y1),(x2,y2)) = draw_random_wall_location()
    #     walls[0][i].set_rowcol(x1,y1)
    #     walls[0][i+1].set_rowcol(x2,y2)
    #     game.mainiteration()

    
    #-------------------------------
    # calcul A* pour le joueur 1
    #-------------------------------
    

    def find_shortest_path_to_objective(joueur_tour):
        #recalcule la position et l'objectif des joueurs
        initStates = [o.get_rowcol() for o in players]
        ligneObjectif = (initStates[1][0],initStates[0][0]) # chaque joueur cherche a atteindre la ligne ou est place l'autre 
        allObjectifs = ([(ligneObjectif[0],i) for i in range(cMin,cMax)],[(ligneObjectif[1],i) for i in range(cMin,cMax)])
        objectifs =  (allObjectifs[0][random.randint(cMin,cMax-3)], allObjectifs[1][random.randint(cMin,cMax-3)])
        
        allWalls = walls[0]+walls[1]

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
        p = ProblemeGrid2D(initStates[joueur_tour],objectifs[joueur_tour],g,'manhattan')
        path = probleme.astar(p,verbose=False)
        # print ("Chemin trouvé:", path)
        return path
        
    
    #-------------------------------
    # Boucle principale de déplacements 
    #-------------------------------

    #indices pour garder en mémoire quels murs ont déjà été posés
    index_walls_players = [0,0]

    #Choix du premier à jouer
    joueur_tour = random.randint(0,1)
    
            
    posPlayers = initStates

    for i in range(iterations):
        
        mur_ou_deplacement = random.randint(1,2)
        # print(mur_ou_deplacement)
        #le joueur choisit de placer un mur
        if (mur_ou_deplacement == 1 and index_walls_players[joueur_tour] < len(walls[joueur_tour])) :
            ((x1,y1),(x2,y2)) = draw_random_wall_location()
            walls[joueur_tour][index_walls_players[joueur_tour]].set_rowcol(x1,y1)
            walls[joueur_tour][index_walls_players[joueur_tour]+1].set_rowcol(x2,y2)
            index_walls_players[joueur_tour] += 2

            game.mainiteration()

            if joueur_tour == 0 :
                joueur_tour = 1
            else :
                joueur_tour = 0

        #le joueur se déplace vers son objectif
        else :

            path = find_shortest_path_to_objective(joueur_tour)

            # print()
            # print(initStates[joueur_tour])
            # print(path[0])
            # print()
            # on fait bouger le joueur 1 jusqu'à son but
            # en suivant le chemin trouve avec A* 
            try:
                row,col = path[1]
                posPlayers[1]=(row,col) #SERT A RIEN ?
                players[joueur_tour].set_rowcol(row,col)
                # print ("pos joueur 1:", row,col)
                if (row,col) == objectifs[joueur_tour]:
                    print(f"le joueur {joueur_tour} a atteint son but!")
                    break 

                # mise à jour du pleateau de jeu
                game.mainiteration()

                if joueur_tour == 0 :
                    joueur_tour = 1
                else :
                    joueur_tour = 0
            except:
                print("path probleme")
                print(path)
                break

    
    pygame.quit()
    
    
    
    
    #-------------------------------
    
        
    
    
   

if __name__ == '__main__':
    main()
    


