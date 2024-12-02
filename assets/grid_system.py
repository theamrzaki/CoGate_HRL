#https://codereview.stackexchange.com/questions/82939/triangle-rasterization-using-a-scanline-algorithm-for-numpy-array-indexing
# Use real division everywhere
from __future__ import division
import numpy as np
import matplotlib.pyplot as plt

def rasterize_triangle_old(tri):
    """
    Given a 3x2 numpy array TRI describing the integer vertices of a general
    triangle, return an array containing all the points that lie within this
    triangle or on the triangle's edge, but not the triangle vertices
    themselves.
    This code is based on the description given in
    http://www.sunshine2k.de/coding/java/TriangleRasterization/TriangleRasterization.html
    """
    # Sort by increasing y coordinate
    tri = tri[tri[:, 1].argsort()]

    # Check for triangles with horizontal edge
    if tri[1, 1] == tri[2, 1]:
        # Bottom is horizontal
        points = rasterize_flat_triangle(tri)
    elif tri[0, 1] == tri[1, 1]:
        # Top is horizontal
        points = rasterize_flat_triangle(tri[(2, 0, 1), :])
    else:
        # General triangle.
        # We'll split this into two triangles with horizontal edges and process
        # them separately.
        # Find the additional vertex that splits the triangle.
        helper_point = np.array([tri[0, 0] + (tri[1, 1] - tri[0, 1]) /
                                         (tri[2, 1] - tri[0, 1]) *
                                         (tri[2, 0] - tri[0, 0]),
                                         tri[1, 1]]).round()
        # Top triangle
        points = rasterize_flat_triangle(tri[(0, 1), :],
            helper_point=helper_point)
        # Bottom triangle
        points = np.vstack([points, rasterize_flat_triangle(tri[(2, 1), :],
            helper_point=helper_point)])
    
    
    return points


def rasterize_flat_triangle_old(tri, helper_point=None):
    '''
    Given a 3x2 numpy array TRI describing the vertices of a triangle where the
    second and third vertex have the same y coordinate, return an array
    containing all the points that lie within this triangle or
    on the triangle's edge, but not the triangle vertices themselves.
    Or, given a 2x2 numpy array TRI containing two vertices and HELPER_POINT
    containing the third vertex, again return the same points as before, but
    additionally return the helper_point as well (used when treating a
    general triangle that's split into two triangles with horizontal edges)
    '''
    # Is the triangle we're treating part of a split triangle?
    if helper_point is not None:
        tri = np.vstack([tri, helper_point])

    # Is the bottom or the top edge horizontal?
    ydir = np.sign(tri[1, 1] - tri[0, 1])

    # Make sure that the horizontal edge is left-right oriented
    if tri[1, 0] > tri[2, 0]:
        tri[1, 0], tri[2, 0] = tri[2, 0], tri[1, 0]

    # Find the inverse slope (dx/dy) for the two non-horizontal edges
    invslope1 = ydir * (tri[1, 0] - tri[0, 0]) / (tri[1, 1] - tri[0, 1])
    invslope2 = ydir * (tri[2, 0] - tri[0, 0]) / (tri[2, 1] - tri[0, 1])

    # Initialize the first scan line, which is one y-step below or above the
    # first vertex
    curx1 = tri[0, 0] + invslope1
    curx2 = tri[0, 0] + invslope2
    points = []

    # Step vertically. Don't include the first row, because that row only
    # contains the first vertex and we don't want to return the vertices
    for y in np.arange(tri[0, 1] + ydir, tri[1, 1], ydir):
        for x in np.arange(curx1.round(), curx2.round() + 1):
            points.extend([(x, y)])
        curx1 += invslope1
        curx2 += invslope2

    # If we're dealing with the first half of a split triangle, add the
    # helper point (because that's not a "real" vertex of the triangle)
    if helper_point is not None and ydir == 1:
        points.extend([tuple(helper_point)])

    # If we're not dealing with a split triangle, or if we're dealing with the
    # first half of a split triangle, add the last line (but without the end
    # points, because they're the vertices of the triangle
    if helper_point is None or ydir == 1:
        for x in np.arange(tri[1, 0] + 1, tri[2, 0]):
            points.extend([(x, tri[1, 1])])
    #points.extend([(tri[0, 0], tri[0, 1])])
    points.extend([(tri[1, 0], tri[1, 1])])
    points.extend([(tri[2, 0], tri[2, 1])])
    return np.array(points, dtype='int')


def plot_perception_views_old(users):
    total_perceptions = []
    for u in users:
        points = rasterize_triangle(u.triangular_sensor_range_tri)
        total_perceptions.append(points)
    max_x,max_y = 13508,13508
    array = np.zeros([max_x,max_y])
    for i,p in enumerate(total_perceptions):
        array[p[:,1], p[:,0]] = i

    plt.imshow(array, interpolation='none')
    plt.show()
    return

def get_perception_views_old(tri,max_x=int(50/2.5),max_y=int(50/2.5)):
    total_perceptions = []
    points = rasterize_triangle(tri)
    array = np.zeros([max_x,max_y])
    try:
        #array[p[:,1], p[:,0]] = 1
        for p in points:
            x = p[1]
            y = p[0]
            if x<max_x and y<max_y and x>=0 and y>=0:
                array[x, y] = 1
    except Exception as e:
        print(e)
    return array



def create_rhombus_vertical():
    triangleA = np.array([[5,10],[10,18],[15,10]])
    pointsA = rasterize_triangle(triangleA)

    triangleB = np.array([[5,10],[15,10],[10,2]])
    pointsB = rasterize_triangle(triangleB)

    array = np.zeros([20,20])
    array[pointsA[:,1], pointsA[:,0]] = 1
    array[pointsB[:,1], pointsB[:,0]] = 1

    with open('assets/pickles/rombus_vertical.npy', 'wb') as f:
        np.save(f, array)
    with open('assets/pickles/rombus_vertical.npy', 'rb') as f:
        arrayarray = np.load(f)
    plt.imshow(arrayarray, interpolation='none')
    plt.scatter(*triangleA.T, c='white')
    plt.scatter(*triangleB.T, c='white')
    plt.show()




def create_rhombus_horizontal():
    triangleA = np.array([[2,10],[10,15],[18,10]])
    pointsA = rasterize_triangle(triangleA)

    triangleB = np.array([[2,10],[18,10],[10,5]])
    pointsB = rasterize_triangle(triangleB)

    array = np.zeros([20,20])
    array[pointsA[:,1], pointsA[:,0]] = 1
    array[pointsB[:,1], pointsB[:,0]] = 1

    with open('assets/pickles/rombus_horizontal.npy', 'wb') as f:
        np.save(f, array)
    with open('assets/pickles/rombus_horizontal.npy', 'rb') as f:
        arrayarray = np.load(f)
    plt.imshow(arrayarray, interpolation='none')
    plt.scatter(*triangleA.T, c='white')
    plt.scatter(*triangleB.T, c='white')
    plt.show()



import numpy as np

def rasterize_triangle(tri):
    """
    Rasterizes a triangle, returning all points inside or on the edge of the triangle.
    """
    # Sort vertices by y-coordinate
    tri = tri[np.argsort(tri[:, 1])]

    if tri[1, 1] == tri[2, 1]:
        # Bottom-flat triangle case
        return rasterize_flat_triangle(tri)
    elif tri[0, 1] == tri[1, 1]:
        # Top-flat triangle case
        return rasterize_flat_triangle(tri[[2, 0, 1], :])
    else:
        # General triangle: Split into two flat triangles
        split_x = tri[0, 0] + (tri[1, 1] - tri[0, 1]) / (tri[2, 1] - tri[0, 1]) * (tri[2, 0] - tri[0, 0])
        split_point = np.array([split_x, tri[1, 1]])

        # Rasterize top and bottom triangles
        top_triangle = np.vstack([tri[0], tri[1], split_point])
        bottom_triangle = np.vstack([tri[2], tri[1], split_point])

        # Combine the two sets of points
        top_points = rasterize_flat_triangle(top_triangle)
        bottom_points = rasterize_flat_triangle(bottom_triangle)
        return np.vstack([top_points, bottom_points])


def rasterize_flat_triangle(tri):
    """
    Rasterizes a flat-sided triangle (either top-flat or bottom-flat).
    """
    points = []
    # Sort the vertices by x-coordinate for a proper left-right orientation
    if tri[1, 0] > tri[2, 0]:
        tri[[1, 2]] = tri[[2, 1]]

    # Inverse slopes
    invslope1 = (tri[1, 0] - tri[0, 0]) / (tri[1, 1] - tri[0, 1])
    invslope2 = (tri[2, 0] - tri[0, 0]) / (tri[2, 1] - tri[0, 1])

    # Initialize starting x positions
    curx1 = tri[0, 0]
    curx2 = tri[0, 0]

    # Rasterize the triangle by iterating over y-coordinates
    for y in np.arange(tri[0, 1], tri[1, 1]):
        points.extend([(x, y) for x in np.arange(curx1, curx2 + 1)])
        curx1 += invslope1
        curx2 += invslope2

    # Add the points on the flat edge
    points.extend([(x, tri[1, 1]) for x in np.arange(tri[1, 0], tri[2, 0] + 1)])

    return np.array(points, dtype=int)


def get_perception_views(tri, max_x=int(50 / 2.5), max_y=int(50 / 2.5)):
    """
    Converts the rasterized triangle points into a perception view array.
    """
    points = rasterize_triangle(tri)
    array = np.zeros((max_x, max_y), dtype=bool)  # Use boolean array for efficiency

    # Vectorized boundary checking
    valid_points = (points[:, 0] >= 0) & (points[:, 0] < max_x) & (points[:, 1] >= 0) & (points[:, 1] < max_y)
    valid_points = points[valid_points]

    array[valid_points[:, 0], valid_points[:, 1]] = 1
    return array





if __name__ == "__main__":
    #triangleA = np.array([[10,17],[2,10],[10,2]])
    #pointsA = rasterize_triangle(triangleA)
    #array = np.zeros([20,20])
    #array[pointsA[:,1], pointsA[:,0]] = 1
    #with open('assets/pickles/masks/left.npy', 'wb') as f:
    #    np.save(f, array)
    #plt.imshow(array, interpolation='none')
    #plt.show()
#
    #triangleR = np.array([[10,17],[17,10],[10,2]])
    #pointsR = rasterize_triangle(triangleR)
    #array = np.zeros([20,20])
    #array[pointsR[:,1], pointsR[:,0]] = 1
    #with open('assets/pickles/masks/right.npy', 'wb') as f:
    #    np.save(f, array)
    #plt.imshow(array, interpolation='none')
    #plt.show()


    #triangleC = np.array([[10,10],[2,10],[10,17]])
    #pointsC = rasterize_triangle(triangleC)
    #array = np.zeros([20,20])
    #array[pointsC[:,1], pointsC[:,0]] = 1
    #with open('assets/pickles/masks/lower_left.npy', 'wb') as f:
    #    np.save(f, array)
    #plt.imshow(array, interpolation='none')
    #plt.scatter(*triangleC.T, c='white')
    #plt.show()
#
    #triangleD = np.array([[10,10],[19,10],[10,17]])
    #pointsD = rasterize_triangle(triangleD)
    #array = np.zeros([20,20])
    #array[pointsD[:,1], pointsD[:,0]] = 1
    #with open('assets/pickles/masks/lower_right.npy', 'wb') as f:
    #    np.save(f, array)
    #plt.imshow(array, interpolation='none')
    #plt.scatter(*triangleD.T, c='white')
    #plt.show()
#
    ##with open('assets/pickles/rombus_20_20.npy', 'wb') as f:
    ##    np.save(f, array)
    ##with open('assets/pickles/rombus_20_20.npy', 'rb') as f:
    ##    arrayarray = np.load(f)
    #create_rhombus_vertical()
    print()