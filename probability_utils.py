import math

def computeSampleProb(outputs: dict, shots: int):
    probabilities = outputs.copy()
    for i in probabilities:
        probabilities[i] = probabilities[i]/shots
    return probabilities

def computeLikelyhood(counts: dict, probabilities: dict) -> dict:
    # Compute likelyhood
    likelyhood = {}
    for key in counts.keys():
        try:
            likelyhood[key] = probabilities[key] * counts[key]
        except Exception:
            continue
    return likelyhood
    
def computeLogLikelyhood(counts: dict, probabilities: dict):
    log_likelyhood = {}
    for key in computeLikelyhood(counts, probabilities).keys():
        log_likelyhood[key] = math.log(counts[key])
    return log_likelyhood