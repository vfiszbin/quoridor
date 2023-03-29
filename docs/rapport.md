# Rapport de projet

## Groupe
* Groupe TD-TME 3
* Ninine SITANG 3801541
* Vincent FISZBIN 28711002

## Description des choix importants d'implémentation
### Organisation du code
Nous avons réparti les fonctions et classes de notre projet dans des fichiers différents :
- main.py : c'est ici que le programme principal démarre, on y initialise les paramètres de jeu et lance les parties
- strategies.py : comprend toutes les stratégies dites "simples" que les joueurs peuvent executer
- minimax.py : contient les fonctions nécessaires à l'execution des stratégies de type minimax
- Board.py : la classe Board ainsi que toutes ses méthodes
- utils.py : des fonctions support utilisées dans le reste du projet. Par exemple : définir si un emplacement de mur est autorisé, générer un match aléatoire, trouver le plus court chemin vers l'objectif

### Instances de Board
Nous avons fait le choix de définir une classe Board qui représente l'état du plateau de jeu à un instant t. 
Les attributs de la classe Board sont toutes les informations nécessaires au déroulement de la partie, ensemble ils reflètent l'état du jeu à un moment donné.
Cela nous permet par exemple de créer une instance de Board fraiche lorsqu'une nouvelle partie démarre afin de ne pas "mélanger" les informations des différentes parties au cours d'une séquence de parties.

Dans notre implémentation de minimax, la classe Board est aussi particulièrement utile : puisque chaque noeud de l'arbre minimax est censé représenter un état de jeu particulier, nous créons une instance de Board pour chaque noeud afin de représenter cet état de jeu.

### Duels

### Tournois
Pour tester nos stratégies et comparer leurs performances, nous avons

## Description des stratégies proposées

### Random

### Move

### Adapt

### Minimax

### Minimax avec placements des murs autour de l'adversaire

## Description des résultats
Comparaison entre les stratégies. Bien indiquer les cartes utilisées.

Matrice des duels


