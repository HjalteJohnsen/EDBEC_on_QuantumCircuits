import math

def computeSampleProb(outputs: dict, shots: int, debug: bool = False):
    probabilities = outputs.copy()
    if debug:
        print(f"\nComputing Sample-Probabilities:\n")
    for i in probabilities:
        probabilities[i] = probabilities[i]/shots
        if debug:
            print(f"Sample probability at key {i}: {probabilities[i]}\n")
    return probabilities

def computeLikelyhood(counts: dict, probabilities: dict, debug: bool = False) -> dict:
    # Compute likelyhood
    likelyhood = {}
    if debug:
        print("\nComputing Likelyhoods:\n")
    for key in counts.keys():
        try:
            likelyhood[key] = probabilities[key] * counts[key]
            if debug:
                print(f"Key: {key}\nCount: {counts[key]}\nProbabilities: {probabilities[key]}\nLikelyhood: {likelyhood[key]}\n")
        except Exception:
            if debug:
                print(f"Encountered a count of 0 at key: {key}\n")
            continue # Perhaps likelyhood[key] = 0?
    return likelyhood
    
def computeLogLikelyhood(counts: dict, probabilities: dict, debug: bool = False):
    likelyhoods = computeLikelyhood(counts, probabilities, debug)
    for key in likelyhoods.keys():
        likelyhoods[key] = math.log(likelyhoods[key])
    return likelyhoods