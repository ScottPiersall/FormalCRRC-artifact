from itertools import groupby

def check_Consecutive(l):
    for key, group in groupby(sorted(l)):
        if len(list(group)) != len(group) or (len(group) > 1 and list(group)[1] - list(group)[0] > 1):
            return False
    return True
