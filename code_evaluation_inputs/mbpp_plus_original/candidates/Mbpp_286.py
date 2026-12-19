from functools import reduce

def max_sub_array_sum_repeated(a, n, k):
    repeated_array = a * k
    total = sum(repeated_array)
    max_sum = float('-inf')
    current_sum = 0

    for i in range(n):
        current_sum += repeated_array[i]
        for j in range(i + 1, min(n, len(repeated_array) - (n - i))):
            current_sum -= repeated_array[j]
            if current_sum > max_sum:
                max_sum = current_sum
            if current_sum < 0:
                break

    return max_sum
