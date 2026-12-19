def filter_data(students, h, w):
    """
    Filter students with height and weight above the minimum.

    Args:
        students (dict): A dictionary with student names as keys and tuples of float (student_height, student_weight) as values.
        h (float): Minimal height.
        w (float): Minimal weight.

    Returns:
        dict: A dictionary with students that have height and weight above the minimum.
    """
    return {name: (height, weight) for name, (height, weight) in students.items() if height > h and weight > w}

# Test the function
assert filter_data({'Cierra Vega': (6.2, 70), 'Alden Cantrell': (5.9, 65), 'Kierra Gentry': (6.0, 68), 'Pierre Cox': (5.8, 66)}, 6.0, 70) == {'Cierra Vega': (6.2, 70)}
