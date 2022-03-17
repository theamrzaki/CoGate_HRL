import matplotlib.pyplot as plt
from entities.vehicle import vehicle
from entities.worker    import worker
from assets.services    import *

v_1 = vehicle(id=1)
v_1.set_service(Intersection_Safety)

workers = []

"""evenly distributed"""
i = 0
coordX = 0
coordY= 0
MAX_X_Y = 16000
CLOUDLET_COVERAGE = 1000

coordX = 0
while coordX < MAX_X_Y:
    coordY = 0
    while coordY < MAX_X_Y:
        coordY += (2 * CLOUDLET_COVERAGE - (2 * CLOUDLET_COVERAGE / 3))
      

        w = worker(id=2,cpuFreq=25,ram=64)
        w.add_vehicle(v_1)
        w.update_x_y(coordX,coordY)
        workers.append(w)

        i+=1
    coordX += (2 * CLOUDLET_COVERAGE - (2 * CLOUDLET_COVERAGE / 3))


for w in workers:
    plt.scatter(w.x,w.y)
plt.show()
