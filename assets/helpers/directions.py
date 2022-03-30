import math

from entities.type import Directions


"""
https://github.com/diogomg/MobFogSim/blob/master/src/org/fog/localization/Coordinate.java#L41
"""
def convertDirection(direction:float):

    degree = _radiansToDegree(direction)

    if (degree > 337.5 or degree <= 22.5):
        return Directions.EAST
    elif (degree > 22.5 and degree <= 67.5):
        return Directions.NORTHEAST
    elif (degree > 67.5 and degree <= 112.5):
        return Directions.NORTH
    elif (degree > 112.5 and degree <= 157.5):
        return Directions.NORTHWEST
    elif (degree > 157.5 and degree <= 202.5):
        return Directions.WEST
    elif (degree > 202.5 and degree <= 247.5):
        return Directions.SOUTHWEST
    elif (degree > 247.5 and degree <= 292.5):
        return Directions.SOUTH
    else:
        return Directions.SOUTHEAST


"""
https://github.com/diogomg/MobFogSim/blob/master/src/org/fog/localization/Coordinate.java#L31
"""
def _radiansToDegree(direction:float):
    degree = direction * (180 / math.pi)

    if (degree < 0):
        degree += 360

    return degree
	