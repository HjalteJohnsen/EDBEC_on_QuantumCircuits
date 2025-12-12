import math

def computeSampleProb(storage_dict: dict, outputs: dict, shots: int, debug: bool = False):
    counts = outputs.copy()
    if debug:
        print(f"\nComputing Sample-Probabilities:\n")
    for i in counts:
        storage_dict[i] = counts[i]/shots
        if debug:
            print(f"Sample probability at key {i}: {storage_dict[i]}\n")
    return storage_dict

def computeLikelyhood(counts: dict, probabilities: dict, debug: bool = False) -> dict:
    # Compute likelyhood
    likelyhood = {}
    if debug:
        print("\nComputing Likelyhoods:\n")
    for key in counts.keys():
        try:
            likelyhood[key] = probabilities[key] ** counts[key]
            if debug:
                print(f"Key: {key}\nCount: {counts[key]}\n")
                print(f"Probabilities: {probabilities[key]}\nLikelyhood: {likelyhood[key]}\n")
        except KeyError:
            likelyhood[key] = 0
            if debug:
                print(f"Encountered a count of 0 at key: {key}\n")
    return likelyhood
    
def computeLogLikelyhood(counts: dict, probabilities: dict, debug: bool = False):
    likelyhoods = computeLikelyhood(counts, probabilities, debug).copy()
    for key in likelyhoods.keys():
        try:
            likelyhoods[key] = math.log(likelyhoods[key])
        except KeyError:
            likelyhoods[key] = 0
    return likelyhoods

def waldSE(proportion_i: float, proportion_j: float, n: int):
    return math.sqrt(((proportion_i + proportion_j) - (proportion_i - proportion_j)**2)/n)

def checkProbabilityEquivalence(lower_bound, upper_bound):
    return (lower_bound <= 0) and (upper_bound >= 0)