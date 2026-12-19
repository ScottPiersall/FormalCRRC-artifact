from itertools import islice, chain

def list_split(S, step):
    return list(chain.from_iterable(islice(S, step) for _ in range(len(S) // step + 1)))

# Test the function
assert list_split(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n'], 3) == [['a', 'd', 'g', 'j', 'm'], ['b', 'e', 'h', 'k', 'n'], ['c', 'f', 'i', 'l']]
