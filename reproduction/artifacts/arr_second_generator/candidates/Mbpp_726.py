def multiply_elements(test_tup):
    """
    This function takes a tuple of numbers as input and returns a tuple of length N-1 
    where the i-th element of the tuple is equal to t_i * t_{i+1}.

    Args:
        test_tup (tuple): A tuple of numbers.

    Returns:
        tuple: A tuple of length N-1 where the i-th element is the product of the i-th and (i+1)-th elements of the input tuple.
    """
    # Check if the input tuple has at least two elements
    if len(test_tup) < 2:
        raise ValueError("Input tuple must have at least two elements")

    # Use list comprehension to generate the result list
    # The expression test_tup[i] * test_tup[i+1] calculates the product of the i-th and (i+1)-th elements
    # The range(len(test_tup) - 1) generates indices from 0 to N-2
    result = [test_tup[i] * test_tup[i+1] for i in range(len(test_tup) - 1)]

    # Convert the result list to a tuple and return it
    return tuple(result)

# Test the function
assert multiply_elements((1, 5, 7, 8, 10)) == (5, 35, 56, 80)
