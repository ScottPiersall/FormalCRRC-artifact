import re

def file_name_check(file_name):
    """Check if the given file name is valid or not based on the given conditions."""
    # Check if the file name contains more than three digits
    if re.search(r'\d{4,}', file_name):
        return 'No'

    # Check if the file name contains more than one dot
    if re.search(r'\.\.', file_name):
        return 'No'

    # Check if the substring before the dot is empty or starts with a non-letter
    if not re.match(r'[a-zA-Z]\w*', file_name.split('.')[0]) or not file_name.split('.')[0]:
        return 'No'

    # Check if the substring after the dot is not one of ['txt', 'exe', 'dll']
    if file_name.split('.')[1] not in ['txt', 'exe', 'dll']:
        return 'No'

    # If all conditions are met, return 'Yes'
    return 'Yes'
