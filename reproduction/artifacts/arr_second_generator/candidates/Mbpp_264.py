def dog_age(h_age):
    """
    Calculate a dog's age in dog's years.

    The first two years of a dog's life are equivalent to 10.5 years in human years.
    Each subsequent year is equivalent to 4 years in human years.

    Args:
        h_age (int): The dog's age in human years.

    Returns:
        int: The dog's age in dog's years.
    """
    if h_age <= 0:
        raise ValueError("Age cannot be less than or equal to zero.")
    elif h_age <= 2:
        return h_age * 10.5
    else:
        return 21 + (h_age - 2) * 4

# Test the function
assert dog_age(12) == 61
