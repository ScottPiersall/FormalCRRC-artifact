from collections import deque

def even_odd_palindrome(n):
    """
    Given a positive integer n, return a tuple that has the number of even and odd
    integer palindromes that fall within the range(1, n), inclusive.
    """

    # Initialize counters for even and odd palindromes
    even_count = 0
    odd_count = 0

    # Create a deque to store the palindromes
    palindromes = deque()

    # Generate palindromes up to the given number n
    for i in range(1, n + 1):
        # Check if the number is a palindrome
        if str(i) == str(i)[::-1]:
            # If it is a palindrome, add it to the deque and update the counters
            palindromes.append(i)
            if i % 2 == 0:
                even_count += 1
            else:
                odd_count += 1

    # Pop palindromes from the deque until we find an odd palindrome
    while palindromes and palindromes[0] % 2 == 0:
        # If the popped palindrome is even, update the even_count
        even_count -= 1
        palindromes.popleft()
    # Update the odd_count with the remaining odd palindromes
    odd_count += len(palindromes)

    # Return the final count of even and odd palindromes
    return even_count, odd_count
