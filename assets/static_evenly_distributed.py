import random
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np

from entities.worker    import worker
from entities.type import Worker_Type
from assets.helpers    import map,saver_loader





def add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE,cpuFreq_limit,power_static,rands,bids):
    new_workers = []

    coords =   [(482.39,517.26), 
                (514.97,515.89),  
                (483.21,489.33),  
                (483.21,489.33)]
    id = len(workers)
    for i,h in enumerate(coords):
        cpu_selected = cpuFreq_limit[id%len(cpuFreq_limit)]
        """
            if the selected cpu -> max
                then bid -> max 
        """
        if cpu_selected == max(cpuFreq_limit):
            bid_selected = max(bids)
        else:
            bid_selected = min(bids)
        w = worker(id=id,cpuFreq=cpu_selected  ,ram=64,upBw=150,downBw=150,power=power_static,comm_range = CLOUDLET_COVERAGE,Worker_Type_=Worker_Type.static,bid=bid_selected)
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
    

