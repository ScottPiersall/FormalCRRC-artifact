from typing import List

def fibfib(n: int) -> int:
    # Initialize a list to store the FibFib numbers
    fib_fib = [0, 0, 1]

    # If the length of the list is less than n, calculate and append the missing FibFib numbers
    if len(fib_fib) < n:
        for i in range(2, n+1):
            fib_fib.append(fib_fib[i-1] + fib_fib[i-2] + fib_fib[i-3])

    # Return the n-th FibFib number
    return fib_fib[n]

# Test cases
if __name__ == "__main__":
    import doctest
    doctest.testmod()
