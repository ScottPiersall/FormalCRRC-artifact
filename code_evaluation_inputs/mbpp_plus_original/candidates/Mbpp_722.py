from typing import Dict, Tuple

def filter_data(students: Dict[str, Tuple[float, float]], h: float, w: float) -> Dict[str, Tuple[float, float]]:
    filtered_students = {}
    for name, (height, weight) in students.items():
        if height > h and weight > w:
            filtered_students[name] = (height, weight)
    return filtered_students
