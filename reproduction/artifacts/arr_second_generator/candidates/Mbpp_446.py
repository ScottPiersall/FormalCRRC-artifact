def count_Occurrence(tup, lst):
    """
    This function counts the occurrence of all elements of list in a tuple.

    Args:
        tup (tuple): The input tuple.
        lst (list): The list of elements to be searched in the tuple.

    Returns:
        int: The total count of elements from the list found in the tuple.
    """
    # Initialize a variable to store the total count
    total_count = 0
    
    # Iterate over each element in the list
    for element in lst:
        # Count the occurrence of the current element in the tuple
        count = tup.count(element)
        
        # Add the count to the total count
        total_count += count
    
    # Return the total count
    return total_count

# Test the function
assert count_Occurrence(('a', 'a', 'c', 'b', 'd'), ['a', 'b']) == 3
assert count_Occurrence(('apple', 'banana', 'apple', 'orange'), ['apple', 'banana']) == 2
assert count_Occurrence(('hello', 'world', 'hello', 'hello'), ['hello', 'world']) == 3
