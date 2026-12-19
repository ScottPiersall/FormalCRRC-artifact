from collections import Counter, defaultdict

def unique_sublists(list1):
    sublists = [tuple(sublist) for sublist in list1]
    counter = Counter(sublists)
    result = defaultdict(int)
    for k, v in counter.items():
        result[k] = v
    return dict(result)
