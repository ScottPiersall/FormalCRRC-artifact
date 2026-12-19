from collections import defaultdict

def max_aggregate(stdata):
    """
    This function calculates the maximum aggregate from the list of tuples.
    
    Args:
        stdata (list): A list of tuples, where each tuple contains a name and a score.
    
    Returns:
        tuple: A tuple containing the name with the maximum aggregate and the maximum aggregate.
    """
    
    # Create a dictionary to store the aggregate for each name
    aggregates = defaultdict(int)
    
    # Iterate over the list of tuples
    for name, score in stdata:
        # Add the score to the aggregate for the current name
        aggregates[name] += score
    
    # Find the name with the maximum aggregate
    max_name = max(aggregates, key=aggregates.get)
    
    # Return the name with the maximum aggregate and the maximum aggregate
    return max_name, aggregates[max_name]

# Test the function
assert max_aggregate([('Juan Whelan',90),('Sabah Colley',88),('Peter Nichols',7),('Juan Whelan',122),('Sabah Colley',84)])==('Juan Whelan', 212)
