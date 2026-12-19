from math import sqrt, pi

def lateralsurface_cube(l):
    # Calculate the surface area of one face of the cube
    face_area = l * l

    # Calculate the lateral surface area (4 faces)
    lateral_area = 4 * face_area

    # Calculate the diagonal of the cube
    diagonal = sqrt(l * l * 3)

    # Calculate the area of the circular ends (2 ends)
    radius = l / 2
    end_area = 2 * pi * radius * diagonal

    # Calculate the total lateral surface area
    total_lateral_area = lateral_area + end_area

    return total_lateral_area

assert lateralsurface_cube(5) == 100
