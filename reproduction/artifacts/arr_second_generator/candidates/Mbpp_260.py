def newman_prime(n):
    """
    Returns the nth Newman-Shanks-Williams prime number.

    A Newman-Shanks-Williams prime is a prime number of the form 6k ± 1, 
    where k is a positive integer.

    :param n: The index of the Newman-Shanks-Williams prime number to find.
    :return: The nth Newman-Shanks-Williams prime number.
    """
    def is_prime(num):
        """
        Checks if a number is prime.

        :param num: The number to check.
        :return: True if the number is prime, False otherwise.
        """
        if num < 2:
            return False
        for i in range(2, int(num ** 0.5) + 1):
            if num % i == 0:
                return False
        return True

    count = 0
    num = 1
    while True:
        num += 1
        if (num - 1) % 6 == 0 or (num + 1) % 6 == 0:
            if is_prime(num):
                count += 1
                if count == n:
                    return num

# Test the function
assert newman_prime(3) == 7
