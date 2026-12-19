from collections import Counter, namedtuple

def check_occurences(test_list):
    # Define a namedtuple for the tuple elements to facilitate sorting and comparison
    TupleElement = namedtuple('TupleElement', 'x y')

    # Transform the input list of tuples into a list of namedtuples
    tuples_list = [TupleElement(*tup) for tup in test_list]

    # Sort each namedtuple and count the occurrences of each unique sorted tuple
    counter = Counter(sorted(tuples_list))

    # Convert the Counter object to a dictionary
    result = {tuple(tup): count for tup, count in counter.items()}

    return result
