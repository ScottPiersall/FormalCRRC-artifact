from operator import itemgetter
import functools

def max_difference(test_list):
    # Sort the list of tuples in ascending order of the first element
    sorted_list = sorted(test_list, key=itemgetter(0))

    # Use reduce function to get the maximum of the second elements of the sorted list
    max_second = functools.reduce(lambda a, b: max(a[1], b[1]), sorted_list)

    # Use reduce function again to get the minimum of the second elements of the sorted list
    min_second = functools.reduce(lambda a, b: min(a[1], b[1]), sorted_list)

    # Return the difference between the maximum and minimum second elements
    return max_second - min_second
