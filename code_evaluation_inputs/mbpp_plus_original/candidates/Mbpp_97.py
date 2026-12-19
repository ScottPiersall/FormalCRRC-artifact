from collections import Counter

def frequency_lists(list1):
    flattened_list = [item for sublist in list1 for item in sublist]
    return dict(Counter(flattened_list))
