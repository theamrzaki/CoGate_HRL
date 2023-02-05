import random
import alphashape
from descartes import PolygonPatch
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np

from entities.worker    import worker
from entities.type import Worker_Type
from assets.helpers    import map,saver_loader





def add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE,cpuFreq_limit,power_static,rands):
    new_workers = []

    coords = [  (125.00,  375.00),
                (100.00,  387.50),
                (156.25,  350.00),
                (162.50,  343.75),
                (168.75,  337.50),
                (175.00,  331.25),
                (181.25,  325.00),
                (181.25,  318.75),
                (187.50,  312.50),
                (187.50,  306.25),
                (187.50,  300.00),
                (112.50,  381.25),
                (206.25,  312.50),
                (200.00,  325.00),
                (193.75,  337.50),
                (181.25,  350.00),
                (175.00,  362.50),
                (168.75,  368.75),
                (162.50,  375.00),
                (156.25,  381.25),
                (150.00,  381.25),
                (143.75,  387.50),
                (137.50,  368.75),
                (137.50,  393.75),
                (131.25,  400.00),
                (125.00,  400.00),
                (118.75,  406.25),
                (106.25,  406.25),
                (81.25,  406.25), 
                (81.25,  387.50), 
                (68.75,  387.50), 
                (50.00,  387.50), 
                (50.00,  412.50), 
                (37.50,  412.50), 
                (37.50,  387.50), 
                (187.50,  287.50),
                (212.50,  287.50),
                (212.50,  275.00),
                (187.50,  275.00),
                (187.50,  262.50),
                (212.50,  262.50),
                (212.50,  250.00),
                (187.50,  250.00),
                (100.00,  400.00),
                (200.00,  300.00),
                (150.00,  356.25),
                (143.75,  362.50)]
    id = len(workers)
    for h in coords:
        w = worker(id=id,cpuFreq=cpuFreq_limit[rands[id]%len(cpuFreq_limit)]  ,ram=64,upBw=150,downBw=150,power=power_static,comm_range = CLOUDLET_COVERAGE,Worker_Type_=Worker_Type.static)
        w.update_x_y(h[0],h[1])
        new_workers.append(w)
        id+=1

    
    #fig, ax = plt.subplots()
    #for w in new_workers:
    #    ax.scatter(w.x,w.y,color='red')
    #for w in workers:
    #    ax.scatter(w.x,w.y,color='green')
    ###plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/workers_evenly_distributed.pdf')
    #for u in users:
    #    ax.scatter(u.x,u.y,color='blue')
    #plt.show()
    
    return new_workers
    

