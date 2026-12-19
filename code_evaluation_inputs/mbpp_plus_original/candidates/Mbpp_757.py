from collections import Counter

def count_reverse_pairs(test_list):
    reversed_strings = [s[::-1] for s in test_list]
    counter = Counter(reversed_strings)
    pairs = 0
    for count in counter.values():
        if count > 1:
            pairs += count * (count - 1) // 2
    return pairs
