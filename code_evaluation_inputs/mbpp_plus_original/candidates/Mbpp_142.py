from collections import Counter

def count_samepair(list1, list2, list3):
    counter = Counter(zip(*[list1, list2, list3]))
    return sum(count for count in counter.values() if count >= 3)
