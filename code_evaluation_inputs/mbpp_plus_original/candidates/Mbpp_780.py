from itertools import combinations

def find_combinations(test_list):
    result = []
    for i in range(1, len(test_list) + 1):
        for combo in combinations(test_list, i):
            sum_of_combo = sum(combo)
            result.append((sum_of_combo, -sum_of_combo))
    result = list(set(result))  # remove duplicates
    result.sort()  # sort the list
    return result
