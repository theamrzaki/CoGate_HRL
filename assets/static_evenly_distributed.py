from entities.worker    import worker

def add_workers_evenly_distributed(MAX_X_Y = 16000, CLOUDLET_COVERAGE = 1000):
    coordX = 0
    coordY= 0
    workers = []
    while coordX < MAX_X_Y:
        coordY = 0
        while coordY < MAX_X_Y:
            coordY += (2 * CLOUDLET_COVERAGE - (2 * CLOUDLET_COVERAGE / 3))
        

            w = worker(id=2,cpuFreq=25,ram=64,upBw=150,downBw=150)
            w.update_x_y(coordX,coordY)
            workers.append(w)

        coordX += (2 * CLOUDLET_COVERAGE - (2 * CLOUDLET_COVERAGE / 3))
    return workers