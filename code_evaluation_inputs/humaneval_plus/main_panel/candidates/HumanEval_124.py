from datetime import datetime

def valid_date(date):
    try:
        date_format = "%m-%d-%Y"
        datetime.strptime(date, date_format)
    except ValueError:
        return False

    month, day, year = map(int, date.split('-'))

    if month < 1 or month > 12:
        return False

    if month in [1, 3, 5, 7, 8, 10, 12]:
        if day < 1 or day > 31:
            return False
    elif month in [4, 6, 9, 11]:
        if day < 1 or day > 30:
            return False
    else:  # month == 2
        if day < 1 or day > 29:  # assuming non-leap year
            return False

    return True
