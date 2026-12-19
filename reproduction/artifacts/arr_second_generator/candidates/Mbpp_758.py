from collections import Counter

def unique_sublists(list1):
    """
    This function takes a list of lists as input, converts each sublist to a tuple, 
    and returns a dictionary where the keys are the tuples and the values are the 
    number of occurrences of each tuple in the original list.

    Args:
        list1 (list): A list of lists.

    Returns:
        dict: A dictionary where the keys are tuples and the values are the number 
        of occurrences of each tuple in the original list.
    """
    # Convert each sublist to a tuple and store them in a list
    tuples_list = [tuple(sublist) for sublist in list1]
    
    # Use Counter to count the occurrences of each tuple
    counter = Counter(tuples_list)
    
    return dict(counter)

# Test the function
assert unique_sublists([[1, 3], [5, 7], [1, 3], [13, 15, 17], [5, 7], [9, 11]]) == {(1, 3): 2, (5, 7): 2, (13, 15, 17): 1, (9, 11): 1}
