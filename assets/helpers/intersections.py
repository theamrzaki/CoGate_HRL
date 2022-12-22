import shapely
from shapely.geometry import LineString, Point


#https://stackoverflow.com/questions/20677795/how-do-i-compute-the-intersection-point-of-two-lines
def _line_intersection(line1, line2):
    xdiff = (line1[0][0] - line1[1][0], line2[0][0] - line2[1][0])
    ydiff = (line1[0][1] - line1[1][1], line2[0][1] - line2[1][1])

    def det(a, b):
        return a[0] * b[1] - a[1] * b[0]

    div = det(xdiff, ydiff)
    if div == 0:
       return None

    d = (det(*line1), det(*line2))
    x = det(d, xdiff) / div
    y = det(d, ydiff) / div
    return x, y

"""
def line_rectangle_intersections(line, rectangle):
    res1 = _line_intersection(line, (rectangle[0],rectangle[1]))
    res2 = _line_intersection(line, (rectangle[1],rectangle[2]))
    res3 = _line_intersection(line, (rectangle[2],rectangle[3]))
    res4 = _line_intersection(line, (rectangle[3],rectangle[0]))
    if res1 != None or res2 != None or res3 != None or res4 != None:
        return True
    else:
        return False

"""
#https://stackoverflow.com/a/56791549
def line_rectangle_intersections(line, rectangle):
    line = LineString([line[0], line[1]])

    res1 = line.intersection(LineString([rectangle[0],rectangle[1]]))
    res2 = line.intersection(LineString([rectangle[1],rectangle[2]]))
    res3 = line.intersection(LineString([rectangle[2],rectangle[3]]))
    res4 = line.intersection(LineString([rectangle[3],rectangle[0]]))
    if res1.is_empty != True or res2.is_empty != True or res3.is_empty != True or res4.is_empty != True:
        return True
    else:
        return False
