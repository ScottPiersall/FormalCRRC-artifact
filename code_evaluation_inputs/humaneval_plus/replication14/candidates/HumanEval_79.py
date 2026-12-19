from functools import (reduce)

def decimal_to_binary(decimal):
    """
    Convert a decimal number to binary format with extra characters 'db' at the beginning and end.

    Examples:
    decimal_to_binary(15)   # returns "db1111db"
    decimal_to_binary(32)   # returns "db100000db"
    """

    def to_binary(n, binary):
        if n == 0:
            return binary
        return to_binary(n // 2, binary + ('1' if n % 2 == 1 else '0'))

    binary = to_binary(decimal, '')
    return 'db' + binary + 'db'
