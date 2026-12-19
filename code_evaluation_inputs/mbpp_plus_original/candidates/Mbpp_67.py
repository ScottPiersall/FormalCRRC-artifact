from math import factorial

def bell_number(n):
    if n <= 1:
        return n

    bell = [0] * (n+1)
    bell[0], bell[1] = 1, 1

    for i in range(2, n+1):
        for j in range(i):
            bell[i] += bell[j] * bell[i-j-1]

    return bell[n]

assert bell_number(2) == 2
