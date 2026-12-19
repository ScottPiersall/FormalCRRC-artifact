import ast

PLANETS = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]

def bf(planet1, planet2):
    if planet1 not in PLANETS or planet2 not in PLANETS:
        return tuple()

    index1 = PLANETS.index(planet1)
    index2 = PLANETS.index(planet2)

    return tuple(sorted(PLANETS[index1:index2+1]))
