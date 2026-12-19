from functools import reduce

def specialFilter(nums):
    """
    Returns the number of elements in the array that are greater than 10 and
    both first and last digits of a number are odd (1, 3, 5, 7, 9).
    """

    def is_special(n):
        """
        Checks if a number is special (greater than 10 and both first and last digits are odd).
        """
        if n <= 10:
            return False
        n_str = str(n)
        first_digit = int(n_str[0])
        last_digit = int(n_str[-1])
        return first_digit % 2 != 0 and last_digit % 2 != 0

    return len(list(filter(is_special, nums)))
