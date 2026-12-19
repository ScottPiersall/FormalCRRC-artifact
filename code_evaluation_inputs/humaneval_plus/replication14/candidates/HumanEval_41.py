from math import inf

def car_race_collision(n: int) -> int:
    # The speed of each car
    speed = 1

    # The initial distance between the two sets of cars
    distance = inf

    # The number of cars in each set
    cars = 2 * n

    # The number of collisions
    collisions = 0

    # Iterate through the cars from left to right
    for i in range(cars):
        # Calculate the relative speed and distance for each pair of cars
        if i < n:
            relative_speed = speed * 2
            other_car_index = i + n
            other_car_distance = distance - (i + 1)
        else:
            relative_speed = -speed * 2
            other_car_index = i - n
            other_car_distance = i - distance

        # Check for a collision
        if other_car_distance <= relative_speed:
            collisions += 1

    return collisions
