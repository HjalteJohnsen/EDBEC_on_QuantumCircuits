import math
from scipy.stats import norm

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


def euclidean_equivalence_test(counts_p: dict, counts_q: dict, n_p: int, n_q: int, epsilon: float, alpha: float):
    """Large-sample Euclidean-distance based equivalence test (Wellek 2010 style).

    Tests H0: D >= epsilon vs H1: D < epsilon where D = ||p - q||_2 and p,q are outcome
    probability vectors. Uses epsilon-method on D^2 to obtain an approximate Normal
    distribution for the test statistic.

    Returns a dict with keys: 'equivalent'(bool or None if inconclusive), 'D', 'D2', 'z', 'SE'.
    """
    # align keys
    keys = sorted(set(counts_p.keys()) | set(counts_q.keys()))
    if n_p <= 0 or n_q <= 0:
        return { 'equivalent': None, 'D': None, 'D2': None, 'z': None, 'SE': None }

    p = [counts_p.get(k, 0)/n_p for k in keys]
    q = [counts_q.get(k, 0)/n_q for k in keys]
    m = len(keys)

    # difference vector
    v = [p[i] - q[i] for i in range(m)]

    # squared Euclidean distance
    D2 = sum(vi*vi for vi in v)

    # compute quadratic form v^T Cov_diff v where Cov_diff = Cov_p/n_p + Cov_q/n_q
    cov_quad = 0.0
    for i in range(m):
        for j in range(m):
            cov_p = (p[i]*(1-p[i]) if i == j else -p[i]*p[j]) / n_p
            cov_q = (q[i]*(1-q[i]) if i == j else -q[i]*q[j]) / n_q
            cov = cov_p + cov_q
            cov_quad += v[i] * v[j] * cov

    var_D2 = 4.0 * cov_quad
    
    # Effective sample size (use harmonic mean if n_p != n_q, else use common size)
    if n_p == n_q:
        n_eff = n_p
    else:
        n_eff = 2.0 * n_p * n_q / (n_p + n_q)

    # numerical safety
    if var_D2 <= 0:
        SE = 0.0
    else:
        # SE = sqrt(var_D2) / sqrt(n_eff) per Wellek's formulation
        SE = math.sqrt(var_D2) / math.sqrt(n_eff)

    # Test statistic for H0: D^2 >= epsilon^2 (left-tailed)
    # Wellek's inequality: D^2 < epsilon^2 - (crit * sqrt(var_D2)) / sqrt(n_eff)
    if SE > 0:
        crit = norm.ppf(alpha)
        threshold = (epsilon**2) - (crit * math.sqrt(var_D2)) / math.sqrt(n_eff)
        equivalent = (D2 < threshold)
        z = (D2 - (epsilon**2)) / SE
    else:
        z = None
        # if SE==0 we cannot rely on asymptotic normal approx; fall back to simple comparison
        equivalent = (D2 < (epsilon**2))

    return { 'equivalent': equivalent, 'D': math.sqrt(D2), 'D2': D2, 'z': z, 'SE': SE }