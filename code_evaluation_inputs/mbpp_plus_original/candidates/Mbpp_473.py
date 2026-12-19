from collections import Counter

def tuple_intersection(test_list1, test_list2):
    counter = Counter(tuple(i) for i in test_list1)
    intersection = [item for item in test_list2 if counter[item] > 0 and counter[item] <= 1]
    return intersection
