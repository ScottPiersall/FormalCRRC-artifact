from itertools import groupby

def pack_consecutive_duplicates(list1):
    return list(list(g) for k, g in groupby(list1))
