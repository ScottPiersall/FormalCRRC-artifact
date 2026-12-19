from collections import Counter

def max_occurrences(nums):
    counter = Counter(nums)
    max_frequency = max(counter.values())
    return list(filter(lambda x: counter[x] == max_frequency, counter.keys()))
