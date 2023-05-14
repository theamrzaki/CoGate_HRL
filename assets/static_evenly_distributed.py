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

    coords =   [(100.00, 387.50), 
                #(175.00, 325.00), 
                #(187.50, 300.00), 
                #(187.50, 262.50), 
                #(212.50, 262.50), 
                #(212.50, 300.00), 
                #(200.00, 325.00), 
                #(175.00, 362.50), 
                #(150.00, 387.50), 
                #(112.50, 400.00), 
                (75.00, 412.50),  
                (125.00, 375.00),  
                (75.00, 387.50),  
                (150.00, 350.00)]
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
    

