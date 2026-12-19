from math import sqrt, fibonacci

def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

def cal_sum(n):
    fib_sequence = [1, 1]
    for i in range(2, n):
        fib_sequence.append(fib_sequence[i - 1] + fib_sequence[i - 2])

    return round(2 * sum([1 / fibonacci(k) for k in range(1, n)]))

assert cal_sum(9) == 49
