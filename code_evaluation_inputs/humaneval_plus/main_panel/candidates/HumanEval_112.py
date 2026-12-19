from collections import deque

def reverse_delete(s, c):
    # Create a deque for efficient reversing
    s_rev = deque(reversed(s))

    # Filter out characters in c from both sides of the string
    filtered_s = [char for char in s if char not in c] + list(reversed(filter(lambda char: char not in c, s_rev)))

    # Check if the filtered string is a palindrome
    if filtered_s == filtered_s[::-1]:
        return ("".join(filtered_s), True)
    else:
        return ("".join(filtered_s), False)
