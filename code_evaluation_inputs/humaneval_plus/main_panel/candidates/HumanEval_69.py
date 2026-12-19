from collections import Counter

def search(lst):
    counter = Counter(lst)
    for num in lst:
        if num > 0 and counter[num] >= num:
            return num
    return -1
