def count_Primes_nums(n):
    """
    This function takes a non-negative number as input and returns the count of prime numbers less than the given number.

    Args:
        n (int): A non-negative number.

    Returns:
        int: The count of prime numbers less than n.

    Raises:
        ValueError: If n is a negative number.
    """
    if n < 0:
        raise ValueError("Input number should be non-negative.")

    # Initialize a boolean array, prime, of size n+1
    prime = [True] * (n + 1)
    prime[0] = prime[1] = False

    # Iterate from 2 to sqrt(n)
    for p in range(2, int(n ** 0.5) + 1):
        # If p is a prime, mark as composite all the multiples of p
        if prime[p]:
            for i in range(p * p, n + 1, p):
                prime[i] = False

    # Count the number of prime numbers
    count = sum(prime)

    return count

# Test the function
assert count_Primes_nums(5) == 2
assert count_Primes_nums(10) == 4
assert count_Primes_nums(0) == 0
assert count_Primes_nums(1) == 0
