def removezero_ip(ip):
    """
    This function removes leading zeroes from an IP address.

    Args:
        ip (str): The IP address to remove leading zeroes from.

    Returns:
        tuple: A tuple containing the IP address with leading zeroes removed.
    """
    # Split the IP address into its four parts
    parts = ip.split('.')

    # Initialize an empty list to store the modified parts
    modified_parts = []

    # Iterate over each part of the IP address
    for part in parts:
        # Remove leading zeroes from the part
        modified_part = str(int(part))
        # Add the modified part to the list
        modified_parts.append(modified_part)

    # Join the modified parts back into a string with '.' in between
    modified_ip = '.'.join(modified_parts)

    # Return the modified IP address as a tuple
    return tuple(modified_ip.split('.'))

# Test the function
assert removezero_ip("216.08.094.196") == ('216.8.94.196')
