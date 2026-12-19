def cube_nums(nums):
    """
    This function takes a list of numbers as input and returns a new list with the cube of each number.

    Args:
        nums (list): A list of numbers.

    Returns:
        list: A list of cubes of the input numbers.
    """
    return [num ** 3 for num in nums]

# Test the function
assert cube_nums([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) == [1, 8, 27, 64, 125, 216, 343, 512, 729, 1000]
