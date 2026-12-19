from collections import Counter

def find_Odd_Pair(A, N):
    count_dict = Counter(A)
    odd_pairs_count = 0

    for number in count_dict:
        complement = N - 1 - number
        if number ^ complement == 1:
            odd_pairs_count += count_dict[number] * count_dict[complement]

    return odd_pairs_count

# Test the function
assert find_Odd_Pair([5, 4, 7, 2, 1], 5) == 6
