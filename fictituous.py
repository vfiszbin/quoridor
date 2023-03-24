actions = ['move','wall']
matGains ={'move':{'move':7,'wall':10},'wall':{'move':2,'wall':7}}
prior = {}
if stratadverse == 'random':
    prior = {'move':1,'wall':1}
if stratadverse == 'move':
    prior = {'move':4,'wall':1}

nbObservations = sum (prior.values())
observations = prior.copy()

def fictitious(observations):
    actionsChosen =""
    expectedGain = {'move':0,'wall':0}
    bestAction = actions[0]
    bestGain =0

    for actionMe in actions: 
        for actionOther in actions: 
            expectedGain[actionMe] += (observations[actionMe]/nbObservations)*matGains[actionMe][actionOther]
        if expectedGain[actionMe]>bestGain:
            bestAction=actionMe
            bestGain=expectedGain[actionMe]
    actionsChosen= bestAction
    return actionsChosen


for i in range(nbIterations):
    print (observations)
    nextAction0, nextAction1 = fictitious(observations)
    print ("\n", nextAction0,nextAction1)
    observations[0][nextAction1]+=1
    observations[1][nextAction0]+=1
    nbObservations[0]+=1
    nbObservations[1]+=1