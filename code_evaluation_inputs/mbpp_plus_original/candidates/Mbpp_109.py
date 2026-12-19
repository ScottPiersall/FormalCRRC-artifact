import functools

def odd_Equivalent(s, n):
    # Convert the binary string to an integer
    binary_int = int(s, 2)

    # Define a helper function to perform a single rotation
    @functools.lru_cache(maxsize=None)
    def rotate(num, k):
        return (num >> k) | (num << (32 - k))

    # Rotate the binary number 'n' times and convert it back to binary
    rotated_binary = bin(rotate(binary_int, n))[2:]

    # Count the number of odd numbers in the rotated binary string
    count = sum(int(digit) % 2 for digit in rotated_binary)

    return count
