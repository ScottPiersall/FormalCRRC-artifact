from collections import Counter

def count_Pairs(arr, n):
    counter = Counter(arr)
    pairs = 0
    for num in counter.values():
        pairs += num * (num - 1) // 2  # (num-1) // 2 is the number of unique pairs of the same number, and // 2 is to divide by 2 since each pair is counted twice
    return pairs
