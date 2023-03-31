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

Au début de son tour, le joueur évalue la situation de jeu en executant une **fonction d'évaluation**. La formule utilisée dans cette fonction est la suivante :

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
Cette stratégie est une implémentation de l'algorithme minimax. Son principe est de construire un arbre des états de jeu possibles et, une fois l'arbre complété, d'attribuer un score à ses feuilles avec notre fonction d'évaluation.

Ensuite, on fait progressivement remonter les scores vers la racine. Chaque étage de l'arbre correspond au tour de l'un des joueurs : le premier joueur va chercher à maximiser le score, le second à le minimiser, c'est ainsi qu'on sélectionne quel score va être choisi pour remonter à l'étage supérieure de l'arbre.
A la fin de ce processus, le joueur maximisant va choisir quelle action il doit jouer pour son prochan coup, il s'agit de l'action qui maximise son score. 
En faisant l'hypothèse que lui et son adversaire vont jouer de façon rationnelle et optimale, il s'assure donc de choisir l'action qui, en considérant toutes les séquences d'action jusqu'aux feuilles de l'arbre, sera la plus optimale pour lui (selon la fonction d'évaluation).

Nous construisons notre arbre minimax récursivement, et chaque noeud de l'arbre devant être un état du jeu, nous copions une instance de Board à laquelle nous appliquons l'action considérée pour représenter cet état de jeu.
Une optimisation possible que nous n'avons pas eu le temps d'implémenter ici : au lieu de copier une instance de Board, il suffirait de créer une fonction qui annule une action (l'inverse d'appliquer l'action), ce qui éviterait de recopier toutes les variables de Board, on ne travaillerait alors qu'avec une unique instance de Board à laquelle sur laquelle on applique et annule les actions considerées au besoin.

Tout nouveau noeud dans notre arbre correspond à un action possible que le joueur peut effectuer à partir d'un état du jeu. Pour déterminer ces actions possibles nous faisons appel à une fonction qui retourne toutes les actions possibles en fonction de l'état actuel du Board.
Voici la liste des actions considérées à chaque fois :
- Se déplacer vers le haut, le bas, la gauche ou la droite : si ces déplacements sont possibles, ils sont tous considérés comme des actions potentielles à ajouter dans l'arbre minimax
- Placer un mur pour bloquer l'adversaire : ici on pourrait théoriquement considérer l'ensemble des cases libres sur le plateau car ce sont autant d'action possibles, mais cela s'avère bien trop couteux en temps de calcul. Nous avons donc fait le choix d'utiliser la même fonction que celle de la stratégie adapt pour sélectionner le mur (horizontal ou vertical : le plus optimal en foncton de l'orientation de l'adversaire) sur la prochaine case entre l'adversaire et son objectif le plus proche.
Nous ne considérons donc qu'une seule action de pose de mur parmi les actions possibles. Ce qui limite grandement le nombre de noeuds créés dans l'arbre minimax et réduit considérablement le temps de calcul.

Le temps de calcul est la problématique principale lors de la création de l'arbre minimax. Idéalement il faudrait laisser l'arbre se construire et gagner en profondeur jusqu'à atteindre les actions de fin de partie, on aurait alors une très bonne vision du jeu jusqu'à la fin de la partie, et on pourrait choisir la prochaine action en conséquence, mais cela impacte trop négativement la performance. Il est donc nécessaire de spécifier une profondeur limite que l'arbre ne peut pas dépasser, cela revient à imposer un "nombre de tours que l'algorithme peut prédire" avant de prendre une décision. Sur notre machine, nous avons opté pour profondeur de 5, qui nous semble être un bon compromis entre pertinence des choix faits par la stratégie et temps de calcul. Avec ce niveau de profondeur, le temps passé par un joueur minimax a décider de sa prochaine action reste rapide.
Lors de nos tests nous avons constaté qu'une profondeur supérieure accroit considérablement le temps de calcul pour un gain de performance (en taux de victoires) qui est négligeable.

Toujours par souci de performance en terme de temps de calcul, nous avons implémenté un **élagage alpha-beta** qui permet d'ignorer des branches entières de l'arbre dès que l'on sait qu'un joueur ne la considèrera pas car le score d'une autre branche est déjà plus intéressant. Cela nous permet d'un peu plus optimiser le temps de calcul de notre stratégie minimax. Il suffit de passer une option à la fonction de la stratégie minimax pour spécifier si l'on souhaite utiliser l'élagage alpha-beta ou non.

Enfin, la **fonction d'évaluation** utilisée pour attribuer un score aux feuilles de l'arbre est la suivante :
$$ value = minimizing\_player\_distance - maximizing\_player\_distance $$
La logique de cette fonction d'évaluation est similaire à celle de la stratégie adapt. On ne considère ici plus l'adversaire et le joueur mais bien le joueur minimisant et le joueur maximisant, puisque ce score doit calculé de la même façon par les deux joueurs afin que l'un cherche à le maximiser, et l'autre à le minimiser. Le joueur qui execute la stratégie minimax est toujours le joueur maximisant.
D'autres fonctions d'évaluation ont été considérées :
- Calculer la distance à vol d'oiseau du joueur minimisant et du joueur maximisant par rapport à la ligne adverse : cela aurait le mérite d'être bien plus rapide, car avec notre fonction d'évaluation actuelle, le calcul des distances est exact et utilise A*, ce qui est bien plus couteux en temps de calcul. Toutefois nous avons jugé que ce coût supplémentaire pour calculer les distances était justifié car cela offre une bien meilleure estimation de l'état du jeu.
- Pondérer le calcul : nous avons par exemple effectué des tests où minimizing\_player\_distance était multiplié par un coefficient comme 1.2 ou 1.5. Cela a pour effet d'accroitre l'importance de la distance entre l'adversaire et son objectif, le joueur va alors être plus agressif dans son utilisation des murs et tout faire pour ralentir la progression adverse.
- Utiliser le nombre de murs restants dans le calcul : on peut aussi pondérer le calcul en fonction du nombre de murs restants pour inciter le joueur à poser ses murs s'il en a encore beaucoup en réserve.

Un cas particulier dans notre fonction d'évaluation : celle-ci détecte une situation de **défaite imminente** du joueur (l'ennemi est sur le point d'atteindre son objectif) et attribue alors un score très négatif. De cette façon, nous poussons le joueur à agir pour éviter de perdre, il va alors être plus enclin à bloquer son adversaire avec des murs s'il lui en reste.

### Minimax avec placements des murs autour de l'adversaire
Nous avons implémenté une version modifiée de notre stratégie minimax afin d'expérimenter avec d'autres approches. Cette version de a stratégie reprend en grande partie le principe de la précédente, mais se différence de plusieurs façons.
#### Placement de murs
Plutôt que de simplement considérer un emplacement de mur possible à chaque fois que l'on récupère l'ensemble des actions possibles, nous avons voulu étendre les possibilités de ce joueur minimax en augmentant le nombre d'emplacement de murs possibles. Le même problème de performance se pose : on ne peut pas considérer toutes les cases du plateau pour les murs, nous avons donc opté pour une autre approche : ne considérer que les murs possibles dans un certain rayon (ici une zone rectangulaire) autour du joueur adverse. 
Cela permet au joueur de considérer plus de positions pour le placement de ses murs et nous avons effectivement constaté dans certains cas que ce joueur pose plus intelligement ses murs. Quelques fois il arrive à percevoir que placer un mur un peu plus loin, à un endroit stratégique permet d'accroitre encore plus la distance entre l'adversaire et son objectif.
Pour autant, nous garantissons un temps de calcul raisonnable en nous concentrant sur les cases autour de l'adversaire.

#### Déplacement unique
Etant donné que le nombre de murs considérés est bien plus important, les temps de calcul et la taille de l'arbre vont augmenter bien plus vite dans cette version, pour cette raisons nous ne considérons pas 4 déplacements possibles mais un seul : celui qui nous rapproche le plus de notre objectif.
#### Profondeur et rayon de murs considérés variables
Selon la profondeur de l'arbre et le rayon considéré pour les murs possibles, le temps de calcul de cette version peut rapidement augmenter. Nous avons donc mis en place un système permettant d'adapter progressivement cette profondeur et ce rayon à mesure que la partie progresse.
Au début de la partie, les joueurs ont à la fois beaucoup de murs restants et beaucoup d'emplacement possible de murs, c'est le moment où le temps de calcul est à son plus haut. Pour limiter le temps de calcul nous avons fait le choix d'avoir une profondeur intitiale de 2 et un rayon de 2.
Mais à mesure que la partie progresse et que les joueurs posent des mur, la profondeur et le rayon sont réhaussés en fonction du pourcentage de murs déjà posés. Cela a pour effet de progressivement rendre la stratégie plus "intelligente" à mesure que le terrain se remplit de murs et que la partie est avancée.
Ainsi, le joueur a plus de chance de prendre de meilleures décisions et de placer des murs à des endroits intéressants lorsque la partie se complexifie.
Pourtant le temps de calcul n'augmente pas énormément, car le joueur a moins de murs à placer et une plus grande partie de la surface du plateau est déjà couverte de murs (donc des emplacements illégaux pour un mur potentiel).

Nous avons imaginé d'autres stratégies minimax alternatives comme une stratégie qui considérerait une certains nombre des cases sur le chemin entre l'adversaire et son objectif, ce qui pourrait limiter le temps de calcul et permettre de se concentrer sur des cases ayant de fortes chance de bloquer la progression adverse. Cependant, nous n'avons pas eu le temps de l'implémenter.

### Fictitious play
À chaque tour de jeu, le joueur qui adopte cette stratégie met à jour sa propre stratégie en se basant sur l'historique des coups joués jusqu'à présent, en maximisant son gain moyen attendu contre la distribution de probabilité supposée de son adversaire.

Cependant, un des inconvénients de cette stratégie est que les prédicttions faites sur la prochaine action de l'adversaire peuvent être fausses car l'adversaire peut avoir une distribution de probabilité sur ses actions différente de celle supposée.

Plutôt que de se baser uniquement sur coups joués précédemment, on suppose que le joueur connait la stratégie de son adversaire, et peut affiner la distribution de probabilité supposée de son adversaire et ainsi avoir une meilleure prédiction.

Un autre inconvénient rencontré dans ce projet est le choix des gains initiaux sur les actions. Il n'existe pas une unique façon de choisir les gains initiaux.
- Les gains initiaux peuvent être choisis de manière aléatoire dans un certain intervalle de valeurs. Cette approche est simple et rapide, mais elle peut ne pas être optimale pour la convergence.
- Les gains initiaux peuvent être basés sur les résultats des itérations précédentes du jeu. Par exemple, les gains initiaux pourraient être les moyennes des résultats des itérations précédentes. Mais le problème de cette approche est que le joueur n'aura pas le temps d'affiner ses prédictions que le jeu sera déjà terminé.

## Description des résultats

### Résultats des duels
#### Petite carte
Matrice des victoires :
Lire dans cet ordre : ligne->colonne. Par exemple minimax_strat_walls_around_opponent a gagné 6 fois contre minimax_strat comme on peut le voir dans la ligne 1 colonne 2.
|                                | minimax_strat_walls_around_opponent | minimax_strat | adapt_strat | move_strat | fictitious | random_strat |
|--------------------------------|-------------------------------------|---------------|-------------|------------|------------|--------------|
| minimax_strat_walls_around_opponent |                   0                 |       6       |      10     |     10     |     10     |      10      |
| minimax_strat                  |                   4                 |       0       |      9      |     10     |     10     |      10      |
| adapt_strat                    |                   0                 |       1       |      0      |     10     |     10     |      9       |
| move_strat                     |                   0                 |       0       |      0      |      0     |      4     |      10      |
| fictitious                     |                   0                 |       0       |      0      |      6     |      0     |      10      |
| random_strat                   |                   0                 |       0       |      1      |      0     |      0     |      0       |

La stratégie minimax_strat_walls_around_opponent a gagné 46 matchs sur 50 (92.00%)\
La stratégie minimax_strat a gagné 43 matchs sur 50 (86.00%)\
La stratégie adapt_strat a gagné 30 matchs sur 50 (60.00%)\
La stratégie move_strat a gagné 14 matchs sur 50 (28.00%)\
La stratégie fictitious a gagné 16 matchs sur 50 (32.00%)\
La stratégie random_strat a gagné 1 matchs sur 50 (2.00%)

Pour ces duels chaque stratégie a affronté chaque autre stratégie 10 fois. Avec alternance de la stratégie qui joue en premier. Dans le cas des stratégies déterministes, il n'est pas nécessaire de répéter les matchs autant de fois.

Les stratégies de type minimax sont les grandes gagnantes lors de ces duels, minimax_strat a un taux de victorie de 86%, elle n'a perdu qu'une seule fois contre adapt_strat, le reste de ses défaites se font face à minimax_strat_walls_around_opponent.
On note ici un très léger avantage de minimax_strat_walls_around_opponent avec un taux de victoire de 92%. Cela indique que cette version de minimax peut se révéler supérieure à la version minimax d'origine, ce qui est attendu car elle trouve parfois des placements de murs plus intéressants. La stratégie n'a jamais perdu contre les autres, hormis contre minimax_strat elle même, mais même là minimax_strat_walls_around_opponent gagne un peu plus souvent ses duels contre minimax_strat (6 victoires, 4 défaites).

adpat_strat a un taux de victoire respectable de 60%, ses défaites sont principalement arrivées lors des duels contres les stratégies minimax, mais elle présente un taux de victoire écrasant face au reste de stratégies.

move_strat et fictitious sont respectivement à 28 et 32% de taux de victoire, elles gagnent systématiquement contre random_strat mais perdent toujours contre les stratégies minimax et adapt_strat. fictitious tend à gagner plus de duels face à move_strat, ce qui est compréhensible car move_strat ne pose jamais de murs et il suffit que fictitious en pose un pour prendre l'avantage.

random_strat perd presque tous ses matchs, ce qui est attendu. 


### Grande carte
Sur notre machine le temps de calcul nous semblait trop long pour lancer une batterie de tests avec la stratégie minimax_strat_walls_around_opponent. Il est possible de réduire ce temps de calcul en diminuant le rayon de recherche de murs possibles autour de l'adversaire mais cela diminue grandement l'intérêt de cette stratégie, en particulier sur une carte plus grand où le rayon de recherche devrait être plus large pour mieux fonctionner.
Nous avons donc lancé des tests avec toutes les stratégies sauf celle ci qui est de loin la plus lente à executer.

|               | minimax_strat | adapt_strat | move_strat | fictitious | random_strat |
|---------------|---------------|-------------|------------|------------|--------------|
| minimax_strat |       0       |      8      |    10      |    10      |      10      |
| adapt_strat   |       2       |      0      |    10      |    10      |      10      |
| move_strat    |       0       |      0      |     0      |     7      |      10      |
| fictitious    |       0       |      0      |     3      |     0      |      10      |
| random_strat  |       0       |      0      |     0      |     0      |       0      |


La stratégie minimax_strat a gagné 38 matchs sur 40 (95.00%)\
La stratégie adapt_strat a gagné 32 matchs sur 40 (80.00%)\
La stratégie move_strat a gagné 17 matchs sur 40 (42.50%)\
La stratégie fictitious a gagné 13 matchs sur 40 (32.50%)\
La stratégie random_strat a gagné 0 matchs sur 40 (0.00%)

Sur la grande carte, la stratégie minimax domine avec un taux de victoire de 95%, elle gagne tous ses duels contre toutes les autres stratégies à l'exception d'adapt_strat qui parvient à arracher quelques victoires à minimax.

adapt_strat se démarque sur cette carte avec 80% de taux de victoire (une augmentation en partie due à l'absence de défaites face à minimax_strat_walls_around_opponent).

L'avantage qu'avait fictitious face à move_strat n'est plus sur cette carte, move_strat a l'avantage.


### Résultats des tournois

#### Petite carte
En réalisant 100 tournois, nous obtenons ces statistiques :

La stratégie minimax_strat_walls_around_opponent a gagné 162 matchs sur 217 (74.65%) et 45 tournois sur 100 (45.00%)\
La stratégie minimax_strat a gagné 174 matchs sur 230 (75.65%) et 44 tournois sur 100 (44.00%)\
La stratégie adapt_strat a gagné 107 matchs sur 196 (54.59%) et 11 tournois sur 100 (11.00%)\
La stratégie move_strat a gagné 31 matchs sur 131 (23.66%) et 0 tournois sur 100 (0.00%)\
La stratégie fictitious a gagné 26 matchs sur 126 (20.63%) et 0 tournois sur 100 (0.00%)\
La stratégie random_strat a gagné 0 matchs sur 100 (0.00%) et 0 tournois sur 100 (0.00%)

Cette fois le taux de victoire de minimax_strat (75.65%) est très légèrement supérieure à celui de minimax_strat_walls_around_opponent (74.65%), lors de tous les tournois, elle a présenté un meilleur ratio de victoires. Ces chiffres varient car dans chaque tournoi les matchs sont aléatoires et lorsqu'il y a un nombre impair de participants dans un round, l'un d'entre eux ne joue pas et est directement qualifié pour le round suivant.
Toutefois, c'est bien minimax_strat_walls_around_opponent qui a remporté le plus de tournois avec 45 tournois gagnés sur 100, contre 44 sur 100 pour minimax_strat.

adapt_strat est parvenue à remporter 11 tournois sur 100, cette stratégie arrive à remporter un tournoi lorsqu'elle arrive en finale contre minimax_strat, et comme nous l'avons vu dans l'analyse des duels, il arrive très rarement qu'elle l'emporte face à minimax_strat.

Les autres stratégies n'ont remporté aucun tournoi, elles ne sont pas suffisemment performantes pour se hisser jusqu'en finale et en sortir gagnante.

### Grande carte
Nous avons lancé 50 tournois sur la grande carte :

La stratégie minimax_strat a gagné 104 matchs sur 111 (93.69%) et 43 tournois sur 50 (86.00%)\
La stratégie adapt_strat a gagné 57 matchs sur 100 (57.00%) et 7 tournois sur 50 (14.00%)\
La stratégie move_strat a gagné 25 matchs sur 75 (33.33%) et 0 tournois sur 50 (0.00%)\
La stratégie fictitious a gagné 14 matchs sur 64 (21.88%) et 0 tournois sur 50 (0.00%)\
La stratégie random_strat a gagné 0 matchs sur 50 (0.00%) et 0 tournois sur 50 (0.00%)

Comme les résultats des duels sur la grande carte le laissaient penser, la stratégie minimax_strat domine les tournois avec 93.69% de taux de victoires lors de ses matchs et 43 tournois remportés sur 50.


La seule autre stratégie à remporter des tournois est sans surprise adapt_strat avec 7 tournois gagnés sur 50.