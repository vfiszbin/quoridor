import random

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