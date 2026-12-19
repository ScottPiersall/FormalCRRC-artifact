from collections import defaultdict

def find_even_pair(A):
    count = 0
    even_xor = defaultdict(int)

    for num in A:
        xor = num ^ 1  # XOR with 1 to get the parity (0 for even, 1 for odd)
        if xor == 0:  # If the number is even, increment the count
            count += even_xor[1]
        else:
            even_xor[num] += 1  # If the number is odd, store the count of its occurrences

    return count * 2  # Multiply the count by 2 because each even number has two odd numbers that XOR to it

assert find_even_pair([5, 4, 7, 2, 1]) == 4
