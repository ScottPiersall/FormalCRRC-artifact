import math

def next_smallest_palindrome(num):
    # Convert the number to a string
    num_str = str(num)
    # Find the middle index of the number
    mid = math.floor((len(num_str) - 1) / 2)
    # Check if the number is odd or even
    is_odd = len(num_str) % 2 != 0
    # If the number is odd, increment the middle character
    if is_odd:
        mid += 1
        if mid >= len(num_str):
            # If the number is 99, the next palindrome is 101
            return 101
        num_str = num_str[:mid] + str(int(num_str[mid]) + 1) + num_str[mid:][::-1]
    else:
        # If the number is even, both middle characters are the same
        # Increment both and check if they are less than 10
        if int(num_str[mid]) + 1 >= 10:
            # If the number is 99, the next palindrome is 101
            return 101
        num_str = num_str[:mid] + str(int(num_str[mid]) + 1) + num_str[mid + 1:][::-1]
    # Convert the string back to an integer and return it
    return int(num_str)
