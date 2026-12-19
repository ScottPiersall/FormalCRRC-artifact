from typing import List

def mul_even_odd(list1: List[int]) -> int:
    even_numbers = [num for num in list1 if num % 2 == 0]
    odd_numbers = [num for num in list1 if num % 2 != 0]

    if not even_numbers or not odd_numbers:
        raise ValueError("List must contain at least one even and one odd number.")

    return even_numbers[0] * odd_numbers[0]

# Test the function
assert mul_even_odd([1,3,5,7,4,1,6,8]) == 4
