def noprofit_noloss(actual_cost, sale_amount):
    """
    This function checks whether the given amount has no profit and no loss.
    
    Args:
        actual_cost (float): The actual cost of the item.
        sale_amount (float): The amount at which the item is sold.
    
    Returns:
        bool: True if the sale amount is equal to the actual cost, False otherwise.
    """
    return sale_amount == actual_cost

# Test the function
assert noprofit_noloss(1500, 1200) == False
assert noprofit_noloss(1500, 1500) == True
assert noprofit_noloss(1500, 1300) == False
