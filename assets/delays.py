import math
from math import sqrt
from entities.type import Worker_Type
from shapely.geometry import Polygon
import numpy as np

from entities.vehicle import vehicle
from entities.worker import worker
from assets import grid_system
from .helpers import converters,sorters

"""
Energy Efficient and Delay Aware Vehicular Edge Cloud (eq1 p.6)
https://ieeexplore-ieee-org.proxy.queensu.ca/stamp/stamp.jsp?tp=&arnumber=9203156

prop_delay = dist/c
c= 299,792,458 metres per second https://en.wikipedia.org/wiki/Speed_of_light

returns msec
"""
def propagation_delay(dist_meters):
    speed_of_light = 299792458 #m/s
    prop_delay = dist_meters/speed_of_light
    return converters.sec_msec(prop_delay)



"""
- Pre-Migration of Vehicle to Network Services Based on Priority in Mobile Edge Computing (eq1 p.3) 
    (size/BW)
- MobFogSim: Simulation of mobility and migration for fog computing 
    (upBw,downBw) inside simulator
    output message size assumed to be very small --> neglected
returns msec
"""
def transmission_delay(user,worker:worker):
    if worker.Worker_Type ==Worker_Type.static:
        trans_delay_1 = user.service.message_size/converters.Mbps_bps(user.upBW_LTE)
    elif worker.Worker_Type ==Worker_Type.Moving:
        trans_delay_1 = user.service.message_size/converters.Mbps_bps(user.upBW_DSRC)
    #trans_delay_2 = user.service.message_size/converters.Mbps_bps(worker.downBW)
    total_trans_delay = trans_delay_1 #+ trans_delay_2
    return converters.sec_msec(total_trans_delay)

def transmission_delay_second_offloading(w:worker):
    trans_delay_1 = w._message_size_fusion/converters.Mbps_bps(w.upBW)
    #trans_delay_2 = user.service.message_size/converters.Mbps_bps(worker.downBW)
    total_trans_delay = trans_delay_1 #+ trans_delay_2
    return converters.sec_msec(total_trans_delay)

"""
- Pre-Migration of Vehicle to Network Services Based on Priority in Mobile Edge Computing (eq2 p.3) 
    (comp_intensity *  message_size / cpu_freq)

returns msec
"""
def computation_delay(u,w:worker):
    # computation_intensity --> cycle/bit
    # cpu_delay = (user.service.computation_intensity * user.service.message_size) / converters.Ghz_cyclepersec(worker.cpuFreq)
    
    # computation_intensity --> cycle/sec
    cpu_delay = (u.service.computation_intensity) / converters.Ghz_cyclepersec(w.getcpuFreq())
    return converters.sec_msec(cpu_delay)

def computation_delay_second_offloading(worker_sink:worker):
    # computation_intensity --> cycle/bit
    # cpu_delay = (user.service.computation_intensity * user.service.message_size) / converters.Ghz_cyclepersec(worker.cpuFreq)
    
    # computation_intensity --> cycle/sec
    cpu_delay = (worker_sink._computation_intensity_fusion) / converters.Ghz_cyclepersec(worker_sink.getcpuFreq_second_offloading())
    return converters.sec_msec(cpu_delay)


"""
https://stackoverflow.com/questions/5228383/how-do-i-find-the-distance-between-two-points
"""
def dist_between_2_devices(dev1:vehicle,dev2:vehicle):
    #dist = sqrt( (x2 - x1)**2 + (y2 - y1)**2 )
    dist = sqrt( (dev2.x - dev1.x)**2 + (dev2.y - dev1.y)**2 )
    return dist

def dist_between_device_to_point(dev1:vehicle,point:tuple):
    #dist = sqrt( (x2 - x1)**2 + (y2 - y1)**2 )
    dist = sqrt( (point[0] - dev1.x)**2 + (point[1] - dev1.y)**2 )
    return dist

"""
https://stackoverflow.com/a/34374437
Rotate a point counterclockwise by a given angle around a given origin.

The angle should be given in radians.
"""
def rotate(origin, point, angle):
    ox, oy = origin
    px, py = point

    qx = ox + math.cos(angle) * (px - ox) - math.sin(angle) * (py - oy)
    qy = oy + math.sin(angle) * (px - ox) + math.cos(angle) * (py - oy)
    return qx, qy

def rotate_masks_vertical(u):
    dir_rad = u.dir_rad

    triangleA = np.array([[5,10],[10,18],[15,10]])
    triangleB = np.array([[5,10],[15,10],[10,2]])
    
    p_1 = rotate([10,10],triangleA[1],dir_rad)
    p_2 = rotate([10,10],triangleA[1],dir_rad)
    p_3 = rotate([10,10],triangleA[2],dir_rad)
    triangleA_mask = np.array([p_1,p_2,p_3])

    p_1 = rotate([10,10],triangleB[1],dir_rad)
    p_2 = rotate([10,10],triangleB[1],dir_rad)
    p_3 = rotate([10,10],triangleB[2],dir_rad)
    triangleB_mask = np.array([p_1,p_2,p_3])

    u.mask_rombus_A  = triangleA_mask
    u.mask_rombus_B  = triangleB_mask
    

def rotate_masks_horizontal(u):
    dir_rad = u.dir_rad

    triangleA = np.array([[2,10],[10,15],[18,10]])
    triangleB = np.array([[2,10],[18,10],[10,5]])

    p_1 = rotate([10,10],triangleA[1],dir_rad)
    p_2 = rotate([10,10],triangleA[1],dir_rad)
    p_3 = rotate([10,10],triangleA[2],dir_rad)
    triangleA_mask = np.array([p_1,p_2,p_3])

    p_1 = rotate([10,10],triangleB[1],dir_rad)
    p_2 = rotate([10,10],triangleB[1],dir_rad)
    p_3 = rotate([10,10],triangleB[2],dir_rad)
    triangleB_mask = np.array([p_1,p_2,p_3])

    u.mask_rombus_A  = triangleA_mask
    u.mask_rombus_B  = triangleB_mask
    

"""
for triangle calcualtions
    https://www.omnicalculator.com/math/right-triangle-side-angle
    https://evnoiagroup.com/three-sensor-types-drive-autonomous-vehicles/#:~:text=Forward%2DFacing%20Camera%20Systems,determine%20the%20distance%20from%20them.

for intersections
    https://rosettacode.org/wiki/Determine_if_two_triangles_overlap#Python

for area intersections
    https://gis.stackexchange.com/questions/251812/returning-percentage-of-area-of-polygon-intersecting-another-polygon-using-shape
    
for car dimentions
    https://www.smartmotorist.com/average-car-length#:~:text=The%20dimension%20is%20as%20follows,and%20width%201.7%2D1.9%20meters.
"""
def cars_within_sensor(users):
    
    #first get all triangle ranges
    for u in users:
        p_orign  = [u.x,u.y]
        #----hyp=35----angle=45degrees
        p_middle  = [p_orign[0] , p_orign[1] + u.car_perception_range]
        p_left    = [p_orign[0] -u.car_perception_range , p_orign[1] + u.car_perception_range]
        p_right   = [p_orign[0] +u.car_perception_range , p_orign[1] + u.car_perception_range]

        p_left = rotate(p_orign,p_left,u.dir_rad)
        p_right = rotate(p_orign,p_right,u.dir_rad)

        u.triangular_sensor_range_tri = np.array([p_orign,p_left,p_right])
        u.triangular_sensor_range =  Polygon([p_orign , p_left , p_right])
        
        if u.perception_mask == "vertical":
            rotate_masks_vertical(u)
        if u.perception_mask == "horizontal":
            rotate_masks_horizontal(u)
        #u.perception_view_matrix = grid_system.get_perception_views(u)

        #lenght=5m , width=1.8
        """
            a-----b
            |     |
            |  .  |
            |     |
            c-----d
        """
        p_a = (p_orign[0] -0.9, p_orign[1] + 2.5)
        p_b = (p_orign[0] +0.9, p_orign[1] + 2.5)
        p_c = (p_orign[0] -0.9, p_orign[1] - 2.5)
        p_d = (p_orign[0] +0.9, p_orign[1] - 2.5)

        p_a = rotate(p_orign,p_a,u.dir_rad)
        p_b = rotate(p_orign,p_b,u.dir_rad)
        p_c = rotate(p_orign,p_c,u.dir_rad)
        p_d = rotate(p_orign,p_d,u.dir_rad)
        u.rectangualr_car_size    =  Polygon([p_a , p_b ,p_d, p_c])
        u.rectangualr_car_size_sympy = (p_a , p_b ,p_d, p_c)

        #empty the sensor rnage
        u.area_intersection = {}
        u.users_in_sensor_range = []
        u.users_in_sensor_range_objs = []
        u.users_in_sensor_range_with_location = []

    #get triangular intersections between them
    for u in users:
        for u_check_if_seen_by_sensor in users:
            if u != u_check_if_seen_by_sensor:
                intersect = u.triangular_sensor_range.intersects(u_check_if_seen_by_sensor.rectangualr_car_size)
                if intersect:
                    area = (u_check_if_seen_by_sensor.rectangualr_car_size.intersection(u.triangular_sensor_range).area/u_check_if_seen_by_sensor.rectangualr_car_size.area)*100
                    u.area_intersection[u_check_if_seen_by_sensor.id] = area
                    u.users_in_sensor_range.append(u_check_if_seen_by_sensor.id)
                    u.users_in_sensor_range_objs.append(u_check_if_seen_by_sensor)
                    u.users_in_sensor_range_with_location.append(
                                                                    (u_check_if_seen_by_sensor.id,
                                                                    (u_check_if_seen_by_sensor.x,u_check_if_seen_by_sensor.y))
                                                                )

    return

def workers_recatngle_size(workers):
    for w in workers:
        p_orign  = [w.x,w.y]
        #----hyp=35----angle=45degrees
        p_middle  = [p_orign[0] , p_orign[1] + w.car_perception_range]
        p_left    = [p_orign[0] -w.car_perception_range , p_orign[1] + w.car_perception_range]
        p_right   = [p_orign[0] +w.car_perception_range , p_orign[1] + w.car_perception_range]

        p_left = rotate(p_orign,p_left,w.dir_rad)
        p_right = rotate(p_orign,p_right,w.dir_rad)

        #lenght=12m , width=2.5
        """
            a-----b
            |     |
            |  .  |
            |     |
            c-----d
        """
        p_a = (p_orign[0] -1.25, p_orign[1] + 6)
        p_b = (p_orign[0] +1.25, p_orign[1] + 6)
        p_c = (p_orign[0] -1.25, p_orign[1] - 6)
        p_d = (p_orign[0] +1.25, p_orign[1] - 6)

        p_a = rotate(p_orign,p_a,w.dir_rad)
        p_b = rotate(p_orign,p_b,w.dir_rad)
        p_c = rotate(p_orign,p_c,w.dir_rad)
        p_d = rotate(p_orign,p_d,w.dir_rad)
        w.rectangualr_car_size    =  Polygon([p_a , p_b ,p_d, p_c])
        w.rectangualr_car_size_sympy = (p_a , p_b ,p_d, p_c)



def unique_cars_sensed(users_in_worker):
    cars_sensed = [u.users_in_sensor_range for u in users_in_worker]
    cars_sensed = sorters.flatten(cars_sensed)
    cars_sensed_with_repeations_counted = sorters.count_repeations(cars_sensed)

    return len(cars_sensed_with_repeations_counted)


def unique_cars_sensed_multi_tier(associated_worker,second_offloaded_workers:list[worker]):
    #first append all workers (primary associate worker) with the 2nd offloaded workers
    primary_secondary_workers = [associated_worker]
    primary_secondary_workers.extend(second_offloaded_workers)

    cars_sensed = []
    for w in primary_secondary_workers:
        cars_sensed.extend([u.users_in_sensor_range for u in w.vehicle_list])

    cars_sensed = sorters.flatten(cars_sensed)
    cars_sensed_with_repeations_counted = sorters.count_repeations(cars_sensed)

    return len(cars_sensed_with_repeations_counted)





def new_sensed_cars(sensed_by_ego,users_in_worker):
    cars_sensed = [u.users_in_sensor_range_objs for u in users_in_worker]
    cars_sensed = sorters.flatten(cars_sensed)
    new_sensed_cars = set(cars_sensed) - set(sensed_by_ego)    
    #old_cars_sensed_again = set(cars_sensed).intersection(set(sensed_by_ego) ) 
    return len(new_sensed_cars), new_sensed_cars

def avg_dist(ego,detected_vehicles):
    distances = []
    for d in detected_vehicles:
        distances.append(dist_between_2_devices(ego,d))
    if len(distances) > 0:
        max_ = sorters.get_avg(distances)
    else:
        max_ = -1
    return max_

def new_sensed_cars_multi_tier(sensed_by_ego,associated_worker,second_offloaded_workers:list[worker]):
    #first append all workers (primary associate worker) with the 2nd offloaded workers
    primary_secondary_workers = [associated_worker]
    primary_secondary_workers.extend(second_offloaded_workers)

    cars_sensed = []
    for w in primary_secondary_workers:
        cars_sensed.extend([u.users_in_sensor_range for u in w.vehicle_list])

    cars_sensed = sorters.flatten(cars_sensed)
    new_sensed_cars = set(cars_sensed) - set(sensed_by_ego)    
    old_cars_sensed_again = set(cars_sensed).intersection(set(sensed_by_ego) ) 
    return len(new_sensed_cars)