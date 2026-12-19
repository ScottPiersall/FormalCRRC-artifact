from bisect import bisect_right

def right_insertion(a, x):
    index = bisect_right(a, x)
    return index
