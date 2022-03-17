from entities.vehicle import vehicle
from entities.worker    import worker
from assets.services    import *


v_1 = vehicle(id=1)
v_1.set_service(Intersection_Safety)


n = worker(id=2,cpuFreq=25,ram=64)
n.add_vehicle(v_1)

print()