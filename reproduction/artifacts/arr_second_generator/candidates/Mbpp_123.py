def sum_of_divisors(n):
    """
    Calculate the sum of divisors of a number.
    
    Args:
    n (int): The number to calculate the sum of divisors for.
    
    Returns:
    int: The sum of divisors of the number.
    """
    return sum(i for i in range(1, n) if n % i == 0)


def amicable_numbers_sum(limit):
    """
    Calculate the sum of all amicable numbers from 1 to a specified number.
    
    Args:
    limit (int): The upper limit to calculate the sum of amicable numbers.
    
    Returns:
    int: The sum of all amicable numbers from 1 to the specified number.
    """
    total = 0
    for num in range(1, limit):
        # Calculate the sum of divisors of the number
        sum_of_num = sum_of_divisors(num)
        
        # Check if the sum of divisors of the number is equal to the number itself
        if sum_of_divisors(sum_of_num) == num and num != sum_of_num:
            # Add the number to the total sum
            total += num
    return total


# Test the function
assert amicable_numbers_sum(999) == 504
