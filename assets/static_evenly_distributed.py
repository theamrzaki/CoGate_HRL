import random

from entities.worker    import worker
from entities.type import Worker_Type

def add_workers_evenly_distributed(MAX_X_Y = 16000, CLOUDLET_COVERAGE = 1000):
    coordX = 0
    coordY= 0
    workers = []
    id = 0
    while coordX < MAX_X_Y:
        coordY = 0
        while coordY < MAX_X_Y:
            coordY += (2 * CLOUDLET_COVERAGE - (2 * CLOUDLET_COVERAGE / 3))
        

            w = worker(id=id,cpuFreq=20  ,ram=64,upBw=150,downBw=150,Worker_Type_=Worker_Type.static)
            w.update_x_y(coordX,coordY)
            workers.append(w)
            id+=1
        coordX += (2 * CLOUDLET_COVERAGE - (2 * CLOUDLET_COVERAGE / 3))
    return workers