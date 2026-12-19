from operator import itemgetter

def maximize_elements(test_tup1, test_tup2):
    max_tup1 = sorted(test_tup1, key=itemgetter(0), reverse=True)
    max_tup2 = sorted(test_tup2, key=itemgetter(0), reverse=True)
    return list(zip(max_tup1, max_tup2))
