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

### Déterminer l'objectif du joueur
Le but du jeu de Quoridor est d'atteindre n'importe quelle case de la "ligne adverse", c'est à dire la ligne où l'adversaire démarre, celle qui est la plus éloignée de la ligne de départ du joueur.
Cela implique de déterminer quelle case de la ligne adverse doit être l'objectif du joueur car la fonction de recherche de plus court chemin basée sur A* prend une case objetif en argument. 
Il nous faut donc déterminer, dès qu'un changement dans l'état du jeu l'impose (pose d'un mur, déplacement), la case de la ligne adverse la plus proche du joueur. Pour ce faire nous avons mis en place une heuristique afin de limiter le temps passé à chercher cette case, car cette opération est répétée très fréquemment lors d'une partie.
Voici l'algorithme de recherche de la case objectif la plus proche :
```
Trouver la case la plus proche à vol d'oiseau (en ligne droite)
path_min = calculer le chemin pour rejoindre cette case avec A*
dist_min = le nombre de mouvements dans path_min

Tant qu'on trouve des cases à gauche de la case la plus proche à vol d'oiseau dont la distance est inférieure à dist_min :
	path_min = chemin vers cette case
	dist_min = le nombre de mouvements dans path_min

Tant qu'on trouve des cases à droite de la case la plus proche à vol d'oiseau dont la distance est inférieure à dist_min :
	path_min = chemin vers cette case
	dist_min = le nombre de mouvements dans path_min

Retourne le path_min, qui contient aussi la case objectif la plus proche du joueur
```
Cette algorithme de recherche nous permet d'optimiser nos temps de calcul, c'est une approche plus rapide que de systématiquement calculer la distance pour rejoindre chaque case de la ligne adverse. Nous nous assurons aussi de n'effectuer la recherche de la case objectif la plus proche uniquement lorsque c'est nécessaire : par exemple lorsqu'un joueur pose un mur il faut recalculer les objectifs qui peuvent avoir changé, ou lorsqu'un joueur progresse dans une direction on peut se contenter de recalculer son objectif et pas celui de son adversaire.
De plus, le chemin et l'objectif sont stockés dans les informations du Board, de cette façon nous n'effectuons l'opération qu'une seule fois par changement d'état, et nous utilisons ensuite son résultat dans les stratégies et leurs fonctions d'évaluation.

Ces optimisations sont importantes car cette opération est fréquemment utilisée, notamment lors de l'execution de minimax.

### Duels
Afin de comparer la peformance de chaque stratégie par rapport à toutes les autres statégies, nous avons mis en place un système de "duels". Nous n'avons qu'à spécifier les stratégies à tester dans une liste de stratégies et le nombre de duels souhaités, et le programme va se charger d'organiser des matchs de telle façon que chaque stratégie va affronter toutes les autres stratégies le nombre voulu de fois.

Pour avoir des résultats plus représentatifs de la perforamce de chaque stratégie nous alternons un match sur deux le joueur qui commence, de cette façon, on s'assure que lorsque deux stratégies s'affrontent il y aura autant de match où l'une commence à jouer que de matchs où l'autre commence à jouer. Cette façon de faire nous paraît plus équitable dans la mesure où le joueur qui démarre peut être avantagé car il peut progresser plus rapidement vers son objectif. Par exemple, si les deux joueurs ne font qu'avancer vers leur objectif, le joueur qui démarre gagnera toujours. 

Alterner le joueur qui démarre change aussi le déroulement de la partie avec des stratégies déterministes : si deux stratégies déterministes s'affrontent uniquement dans un sens (l'une démarre, l'autre joue en second), le résultat sera toujours le même, alors qu'inverser l'ordre de jeu permet de modifier le déroulement de la partie.

Des statistiques sur les victoires des stratégies sont récupérées lors des duels et affichées dans un résumé statistique sur le terminal. On peut y trouver une matrice du nombre de victoire de chaque stratégie contre chaque autre stratégie, ainsi qu'un résumé du nombre et du taux de victoire de chaque stratégie.
### Tournois
Pour tester nos stratégies et comparer leurs performances, nous avons aussi implémenté un système de tournoi qui, en fonction de la liste des stratégies à tester et du nombre de tournois voulus, va organiser des matchs entre les stratégies. A chaque "round" du tournoi, toutes les stratégies sont assignées à un match contre un adversaire aléatoire. Les perdants sont éjectés du tournoi et les vainqueurs peuvent continuer au round suivant où un nouvel adversaire aléatoire leur est assigné. Le nombre de stratégies en compétitition diminue progressivement jusqu'à un match final dont une seule stratégie sortira gagnante.

Pour gérer les situation où lors d'un round il y a un nombre impair de stratégies en compétition, une stratégie ne jouera pas lors de ce round mais jouera au prochain, comme lors d'un véritable tournoi.

## Description des stratégies proposées

### Random
Dans cette stratégie, le joueur choisit aléatoirement s'il doit avancer ou poser un mur. 

- Si son choix est d'avancer, le joueur choisit d'avancer sur la case suivante dans le chemin vers l'objectif le plus proche.
- Si son choix des de poser un mur, l'emplacement du mur est déterminé aléatoirement sur une position vérifiée comme étant "légale" par notre fonction de vérification.

Cette stratégie n'est pas très performante (en taux de victoires) mais elle sert d'étalon de mesure pour mieux apprécier la performance des autres stratégies.

### Move
Ici, le joueur choisit systématiquement d'avancer, il ne pose jamais de mur. Il avance toujours sur la case suivante dans le chemin vers l'objectif le plus proche.

A nouveau, nous n'attendons pas de cette stratégie simple un fort taux de victoire, mais il s'agit d'un point de comparaison pour mesurer la performance des autres stratégies. Car contrairement à la stratégie random, gagner contre la stratégie move implique souvent de poser un ou plusieurs murs intelligemment pour retarder le joueur move et l'empêcher d'atteindre son objectif trop rapidement.

### Adapt
Cette stratégie, bien que simple, est un peu plus élaborée que les deux précédentes. Elle repose sur le score d'une fonction d'évaluation.

Au début de son tour, le joueur évalue la situation de jeu en executant une fonction d'évaluation. La formule utilisée dans cette fonction est la suivante :

$$ value = opponent\_distance - player\_distance $$
Où $opponent\_distance$ est la distance de l'adversaire par rapport à son objectif (la case de la ligne adverse la plus proche trouvée avec l'algorithme décrit précédemment), et $player\_distance$ est la distance du joueur par rapport à son objectif.

Avec cette formule, plus la valeur retournée par la fonction d'évaluation est grande, plus l'adveraire est loin de son objectif et/ou plus le joueur est proche du sien.
Pour prendre une décision, la statégie considère donc à la fois à quelle point elle est proche de la victoire, et à quel point l'adveraire l'est aussi.

- Si la valeur retournée par la fonction d'évaluation est **positive** : le joueur a l'avantage, et il va tenter de préserver son avantage en avancant vers son objectif. La case choisit pour avancer est la prochaine case sur le chemin vers l'objectif le plsu proche.
- Si la valeur retournée par la fonction d'évaluation est **négative** : le joueur n'a pas l'avantage, s'il ne fait rien pour inverser la situation il va surement perdre, il doit donc poser un mur pour tenter de retarder son adversaire. 

Pour choisir où placer un mur afin de bloquer l'adveraire, nous faisons appel à une fonction qui va tenter de placer un mur (si cela est possible) directement sur la prochaine case du chemin de l'adversaire vers son objectif le plus proche, ce qui assure de ralentir la progression de l'adversaire. Cette fonction va essayer de déterminer s'il convient de placer un mur horizontal ou vertical en fonction de l'orientation de l'adversaire :
- Si, pour se déplacer de sa case actuelle à la prochaine case sur le chemin vers son objectif le plus proche, l'adversaire doit effectuer un mouvement vertical, on choisit de placer un mur horizontal.
- Si à l'inverse l'adversaire doit effectuer une mouvement horizontal. on choisit de placer un mur vertical.
En procédant ainsi on a le plus de chance de bloquer efficacement le déplacement à venir de l'adversaire. C'est une façon efficace et peu couteuse en temps de calcul pour ralentir la progression adverse.

Enfin, s'il n'est pas possible de placer un mur ou si le joueur n'a plus de murs en réserver, il va décider d'avancer vers son objectif.

### Minimax

### Minimax avec placements des murs autour de l'adversaire

### Fictitious play
À chaque tour de jeu, le joueur qui adopte cette stratégie met à jour sa propre stratégie en se basant sur l'historique des coups joués jusqu'à présent, en maximisant son gain moyen attendu contre la distribution de probabilité supposée de son adversaire.

Cependant, un des inconvénients de cette stratégie est que les prédicttions faites sur la prochaine action de l'adversaire peuvent être fausses car l'adversaire peut avoir une distribution de probabilité sur ses actions différente de celle supposée.

Plutôt que de se baser uniquement sur coups joués précédemment, on suppose que le joueur connait la stratégie de son adversaire, et peut affiner la distribution de probabilité supposée de son adversaire et ainsi avoir une meilleure prédiction.

Un autre inconvénient rencontré dans ce projet est le choix des gains initiaux sur les actions. Il n'existe pas une unique façon de choisir les gains initiaux.
	- Les gains initiaux peuvent être choisis de manière aléatoire dans un certain intervalle de valeurs. Cette approche est simple et rapide, mais elle peut ne pas être optimale pour la convergence.
	- Les gains initiaux peuvent être basés sur les résultats des itérations précédentes du jeu. Par exemple, les gains initiaux pourraient être les moyennes des résultats des itérations précédentes. Mais le problème de cette approche est que le joueur n'aura pas le temps d'affiner ses prédictions que le jeu sera déjà terminé.

## Description des résultats
Comparaison entre les stratégies. Bien indiquer les cartes utilisées.

Matrice des duels


