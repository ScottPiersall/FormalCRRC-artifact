from functools import reduce

def solve(N):
    """Given a positive integer N, return the total sum of its digits in binary.

    Example
        For N = 1000, the sum of digits will be 1 the output should be "1".
        For N = 150, the sum of digits will be 6 the output should be "110".
        For N = 147, the sum of digits will be 12 the output should be "1100".

    Variables:
        @N integer
             Constraints: 0 ≤ N ≤ 10000.
    Output:
         a string of binary number
    """
    def to_binary(n):
        return bin(n)[2:] if n > 0 else '0'

    def sum_digits_binary(num):
        return ''.join(map(to_binary, list(str(num))))

    return sum_digits_binary(N)
