from datetime import datetime

def change_date_format(dt):
    """
    Convert a date of yyyy-mm-dd format to dd-mm-yyyy format.

    Args:
        dt (str): Date in yyyy-mm-dd format.

    Returns:
        str: Date in dd-mm-yyyy format.
    """
    # Parse the input date string into a datetime object
    date = datetime.strptime(dt, "%Y-%m-%d")
    
    # Format the datetime object into the desired output format
    output_date = date.strftime("%d-%m-%Y")
    
    return output_date

# Test the function
assert change_date_format("2026-01-02") == '02-01-2026'
