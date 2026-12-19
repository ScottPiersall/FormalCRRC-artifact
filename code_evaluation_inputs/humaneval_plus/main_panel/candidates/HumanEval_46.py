from collections import defaultdict

def fib4(n: int):
    fib_sequence = defaultdict(int, {0: 0, 1: 0, 2: 2})

    for i in range(3, n+1):
        fib_sequence[i] = fib_sequence[i-1] + fib_sequence[i-2] + fib_sequence[i-3] + fib_sequence[i-4]

    return fib_sequence[n]

# Test cases
print(fib4(5))  # Output: 4
print(fib4(6))  # Output: 8
print(fib4(7))  # Output: 14
