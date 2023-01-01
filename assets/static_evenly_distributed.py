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
    
    #to work with the max (of 150 user with 150 worker)
    max_x,max_y = 684.4,684.64#map.get_max_x_max_y(users,workers)
    
    #points_2d = []
    #for u in users:
    #    for x,y in u.x_y:
    #        points_2d.append((x,y))
##
    #for w in workers:
    #    if w.Worker_Type == Worker_Type.Moving:
    #        for x,y in w.x_y:
    #            points_2d.append((x,y))
    #
    #alpha_shape = alphashape.alphashape(points_2d, 0.007)
    #saver_loader.save(points_2d,"points_2d_intersection_"+str(len(users))+"_users")
    #saver_loader.save(alpha_shape,"alpha_shape_intersection_"+str(len(users))+"_users")
    #
    alpha_shape = saver_loader.load("alpha_shape_intersection_"+str(100)+"_users")
    points_2d = saver_loader.load("points_2d_intersection_"+str(100)+"_users")

    coordX = 0
    coordY= 0
    new_workers = []

    id = len(workers)
    while coordX < max_x:
        coordY = 0
        while coordY < max_y:
            coordY += (2 * CLOUDLET_COVERAGE - (2 * CLOUDLET_COVERAGE / 3))
        
            if(alpha_shape.contains(Point(coordX,coordY))):
                w = worker(id=id,cpuFreq=cpuFreq_limit[rands[id]%len(cpuFreq_limit)]  ,ram=64,upBw=150,downBw=150,power=power_static,comm_range = CLOUDLET_COVERAGE,Worker_Type_=Worker_Type.static)
                w.update_x_y(coordX,coordY)
                new_workers.append(w)
                id+=1
        coordX += (2 * CLOUDLET_COVERAGE - (2 * CLOUDLET_COVERAGE / 3))
    
    #fig, ax = plt.subplots()
    #ax.scatter(*zip(*points_2d))
    #for w in new_workers:
    #    ax.scatter(w.x,w.y,color='red')
    #ax.add_patch(PolygonPatch(alpha_shape, alpha=0.2))
    #plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/workers_evenly_distributed.pdf')
    #plt.show()
    
    """
    points_2d = saver_loader.load("points_2d_intersection_"+str(100)+"_users")

    new_workers = []

    horizntal_coords = [(350,550),(400,550),(450,550),(550,550),(600,550),(650,550)]
    vertical_coords = [(500,650),(500,600),(500,500),(500,450),(500,400)]
    id = len(workers)
    for h in horizntal_coords:
        w = worker(id=id,cpuFreq=cpuFreq_limit[rands[id]%len(cpuFreq_limit)]  ,ram=64,upBw=150,downBw=150,power=power_static,comm_range = CLOUDLET_COVERAGE,Worker_Type_=Worker_Type.static)
        w.update_x_y(h[0],h[1])
        new_workers.append(w)
        id+=1

    for h in vertical_coords:
        w = worker(id=id,cpuFreq=cpuFreq_limit[rands[id]%len(cpuFreq_limit)]  ,ram=64,upBw=150,downBw=150,power=power_static,comm_range = CLOUDLET_COVERAGE,Worker_Type_=Worker_Type.static)
        w.update_x_y(h[0],h[1])
        new_workers.append(w)
        id+=1
    
    #fig, ax = plt.subplots()
    #ax.scatter(*zip(*points_2d))
    #for w in new_workers:
    #    ax.scatter(w.x,w.y,color='red')
    ##plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/workers_evenly_distributed.pdf')
    #plt.show()
    """
    return new_workers