from typing import List, Tuple

def max_aggregate(stdata: List[Tuple[str, int]]) -> Tuple[str, int]:
    names_scores = {}

    for name, score in stdata:
        if name in names_scores:
            names_scores[name] += score
        else:
            names_scores[name] = score

    max_score = max(names_scores.values())
    max_name = max(names_scores, key=names_scores.get)

    return max_name, max_score

# Test the function
assert max_aggregate([('Juan Whelan',90),('Sabah Colley',88),('Peter Nichols',7),('Juan Whelan',122),('Sabah Colley',84)]) == ('Juan Whelan', 212)
