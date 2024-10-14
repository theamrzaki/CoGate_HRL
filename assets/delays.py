import math
from math import sqrt
from entities.type import Worker_Type
from shapely.geometry import Polygon
import numpy as np
from matplotlib import pyplot as plt
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon

from entities.vehicle import vehicle
from entities.worker import worker
from assets import grid_system
from .helpers import converters,sorters,kalman_filter

"""
Energy Efficient and Delay Aware Vehicular Edge Cloud (eq1 p.6)
https://ieeexplore-ieee-org.proxy.queensu.ca/stamp/stamp.jsp?tp=&arnumber=9203156

prop_delay = dist/c
c= 299,792,458 metres per second https://en.wikipedia.org/wiki/Speed_of_light

returns msec
"""
def propagation_delay(dist_meters):
    #speed_of_light = 299792458 #m/s
    #prop_delay = dist_meters/speed_of_light
    #return converters.sec_msec(prop_delay)
    return 0 #ignored



"""
- Pre-Migration of Vehicle to Network Services Based on Priority in Mobile Edge Computing (eq1 p.3) 
    (size/BW)
- MobFogSim: Simulation of mobility and migration for fog computing 
    (upBw,downBw) inside simulator
    output message size assumed to be very small --> neglected
returns msec
"""

# Convert dBm to Watts
def dBm_to_W(dBm):
    return 10 ** ((dBm - 30) / 10)  # Convert dBm to W

# Convert dB to Linear
def dB_to_linear(dB):
    return 10 ** (dB / 10)  # Convert dB to linear scale

# Transmission function with adjustable bandwidth and channel gain
def transmission_delay(user):
    # Constants
    bandwidth = 5e6  # 5 MHz bandwidth
    data_size = 200 * 8 * 1024  # 200 kB in bits

    # Noise power in dBm
    noise_dBm = -114  # Noise power in dBm
    noise_power = dBm_to_W(noise_dBm)  # Convert to watts

    # Channel gain in dB
    channel_gain_dB = -5  # This value can be adjusted based on expected conditions
    trans_power_linear = user.trans_power_mW / 1000  # Convert mW to Watts
    channel_gain_linear = dB_to_linear(channel_gain_dB)  # Convert channel gain to linear

    effective_trans_power = trans_power_linear * channel_gain_linear  # Apply channel gain
    snr = effective_trans_power / noise_power  # Signal-to-noise ratio
    capacity = bandwidth * np.log2(1 + snr)  # Shannon's capacity formula (bps)
    trans_delay = (data_size * 8) / capacity  # Transmission delay in seconds
    return 0#converters.sec_msec(trans_delay)  # Return delay in ms and capacity in bps



def transmission_delay_cluster(message_size,upBW_DSRC,worker:worker):
    trans_delay_1 = message_size/converters.Mbps_bps(upBW_DSRC)
    total_trans_delay = trans_delay_1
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


def computation_delay_aggregation(computation_intensity,w:worker):
    # computation_intensity --> cycle/bit
    # cpu_delay = (user.service.computation_intensity * user.service.message_size) / converters.Ghz_cyclepersec(worker.cpuFreq)
    
    # computation_intensity --> cycle/sec
    cpu_delay = (computation_intensity) / converters.Ghz_cyclepersec(w.getcpuFreq())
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

def rotate_masks(u):
    dir_rad = u.dir_rad_anti

    left = np.array([[10,17],[2,10],[10,2]])/2
    right = np.array([[10,17],[17,10],[10,2]])/2

    p_1 = rotate([5,5],left[0],dir_rad)
    p_2 = rotate([5,5],left[1],dir_rad)
    p_3 = rotate([5,5],left[2],dir_rad)
    left_mask = np.array([p_1,p_2,p_3])

    p_1 = rotate([5,5],right[0],dir_rad)
    p_2 = rotate([5,5],right[1],dir_rad)
    p_3 = rotate([5,5],right[2],dir_rad)
    right_mask = np.array([p_1,p_2,p_3])

    u.left_mask   = left_mask
    u.right_mask  = right_mask

    #pointsA = grid_system.rasterize_triangle(u.left_mask)
    #array = np.zeros([20,20])
    #array[pointsA[:,1], pointsA[:,0]] = 1
    #plt.imshow(array, interpolation='none',origin='lower')
    #plt.show()
    return
    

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

#https://stackoverflow.com/a/58956483
def getAngle(a, b, c):
    ang = math.degrees(math.atan2(c[1]-b[1], c[0]-b[0]) - math.atan2(a[1]-b[1], a[0]-b[0]))
    return ang + 360 if ang < 0 else ang

import numpy as np

    
def cars_within_sensor(users,sim):
    
    #first get all triangle ranges
    for u in users:
        if u.start == False:
            continue
        p_orign  = [u.x,u.y]
        #----hyp=35----angle=60degrees FOV 120
        tan = math.tan(60* math.pi / 180)
        #p_middle  = [p_orign[0] , p_orign[1] + u.car_perception_range]
        p_left    = [p_orign[0] -(u.car_perception_range) , p_orign[1] + (u.car_perception_range)]
        p_right   = [p_orign[0] +(u.car_perception_range) , p_orign[1] + (u.car_perception_range)]
        
        p_left = rotate(p_orign,p_left,u.dir_rad_anti)
        p_right = rotate(p_orign,p_right,u.dir_rad_anti)
        
        u.triangular_sensor_range_tri = np.array([p_orign,p_left,p_right])
        u.triangular_sensor_range =  Polygon([p_orign , p_left , p_right])
        
        #u.perception_view_matrix = grid_system.get_perception_views(u)

        #lenght=5m , width=1.8
        """
            a--y--b
            |     |
            |  .  |
            |     |
            c-----d
        """
        p_a = (p_orign[0] -0.9, p_orign[1] + 2.5)
        p_b = (p_orign[0] +0.9, p_orign[1] + 2.5)
        p_c = (p_orign[0] -0.9, p_orign[1] - 2.5)
        p_d = (p_orign[0] +0.9, p_orign[1] - 2.5)
        p_y = (p_orign[0]     , p_orign[1] + 1)

        p_a = rotate(p_orign,p_a,u.dir_rad_anti)
        p_b = rotate(p_orign,p_b,u.dir_rad_anti)
        p_c = rotate(p_orign,p_c,u.dir_rad_anti)
        p_d = rotate(p_orign,p_d,u.dir_rad_anti)
        p_y = rotate(p_orign,p_y,u.dir_rad_anti)
        u.rectangualr_car_size    =  Polygon([p_a , p_b ,p_d, p_c])
        u.rectangualr_car_size_sympy = (p_a , p_b ,p_d, p_c)
       
        #--rotate left and right mask--
        rotate_masks(u)

        if len(u.x_visted) > 5:
            
            #import matplotlib.pyplot as plt
            #pointsA = grid_system.rasterize_triangle(u.triangular_sensor_range_tri)
            #array = np.zeros([20,20])
            #array[pointsA[:,1], pointsA[:,0]] = 1
            #plt.imshow(array, interpolation='none')
            #plt.show()
            #u.left_mask 
            #u.right_mask

            #--predict next point (1sec)--
            previous_5_points_x = u.x_visted
            previous_5_points_y = u.y_visted
            kf = kalman_filter.KalmanFilter_old()
            for x,y in zip(previous_5_points_x,previous_5_points_y):
                predicted = kf.predict(x, y)
            #kf = kalman_filter.KalmanFilter()
            #KalmanFilter(dt, u_x, u_y, std_acc, x_std_meas, y_std_meas)
            #kf = kalman_filter.KalmanFilter(1, 1, 1, 1, 0.1,0.1)
            #for x,y in zip(previous_5_points_x,previous_5_points_y):
            #    predicted = kf.predict()[0][0]
            #    predicted = np.squeeze(np.asarray(predicted))
            #    (x1, y1) = kf.update((x, y))
            true_value = None
            try:
                true_value = (u.x_list[u.time_step],u.y_list[u.time_step])
            except:
                pass
            
            
            angle_degrees = round(getAngle(p_orign,p_y,predicted),-1)
            if angle_degrees == 360 or angle_degrees == 350:
                angle_degrees=0
            elif angle_degrees == 0 or angle_degrees == 10:
                angle_degrees=360
            original_degree = math.degrees(u.dir_rad_anti)
            
            #https://math.stackexchange.com/a/1366960
            angle_diff = (angle_degrees-original_degree)
            if angle_diff>-90 or angle_diff<= 90:
                angle_diff = angle_diff
            elif angle_diff>90:
                angle_diff = angle_diff-360
            elif angle_diff<=-90:
                angle_diff = angle_diff+360
            
            if angle_diff==0 or abs(int(angle_diff)) == 180 or abs(int(angle_diff)) == 90 or abs(int(angle_diff)) == 270 or abs(int(angle_diff)) == 360  :
                u.straight_list.append(predicted)
                u.current_mask = 0 
            else:
                if angle_diff>0: #left
                    u.current_mask = "left"
                    u.left_list.append(predicted)
                else: #right
                    u.current_mask = "right"
                    u.right_list.append(predicted)
                
            
            if true_value != None:
                angle_degrees = round(getAngle(p_orign,p_y,true_value),-1)
                if angle_degrees == 360 or angle_degrees == 350:
                    angle_degrees=0
                elif angle_degrees == 0 or angle_degrees == 10:
                    angle_degrees=360
                original_degree = math.degrees(u.dir_rad_anti)
                
                #https://math.stackexchange.com/a/1366960
                angle_diff = (angle_degrees-original_degree)
                if angle_diff>-90 or angle_diff<= 90:
                    angle_diff = angle_diff
                elif angle_diff>90:
                    angle_diff = angle_diff-360
                elif angle_diff<=-90:
                    angle_diff = angle_diff+360
                
                if angle_diff==0 or abs(int(angle_diff)) == 180 or abs(int(angle_diff)) == 90 or abs(int(angle_diff)) == 270 or abs(int(angle_diff)) == 360  :
                    u.true_mask = 0 
                else:
                    if angle_diff>0: #left
                        u.true_mask = "left"
                    else: #right
                        u.true_mask = "right"

                if u.true_mask == u.current_mask:
                    u.predicted_true += 1
                else:
                    u.predicted_wrong += 1
    
    for u in users:
        u.add_relative_perception_view([],sim.perception_range,sim=sim,add=False,calc_utility=True)

    return



    
def cars_within_sensor_2(users,sim):
    
    #first get all triangle ranges
    for u in users:
        if u.start == False:
            continue
        p_orign  = [u.x,u.y]
        #----hyp=35----angle=60degrees FOV 120
        tan = math.tan(60* math.pi / 180)
        #p_middle  = [p_orign[0] , p_orign[1] + u.car_perception_range]
        p_left    = [p_orign[0] -(u.car_perception_range) , p_orign[1] + (u.car_perception_range)]
        p_right   = [p_orign[0] +(u.car_perception_range) , p_orign[1] + (u.car_perception_range)]
        
        p_left = rotate(p_orign,p_left,u.dir_rad_anti)
        p_right = rotate(p_orign,p_right,u.dir_rad_anti)
        
        u.triangular_sensor_range_tri = np.array([p_orign,p_left,p_right])
        u.triangular_sensor_range =  Polygon([p_orign , p_left , p_right])
        
        #u.perception_view_matrix = grid_system.get_perception_views(u)

        #lenght=5m , width=1.8
        """
            a--y--b
            |     |
            |  .  |
            |     |
            c-----d
        """
        p_a = (p_orign[0] -0.9, p_orign[1] + 2.5)
        p_b = (p_orign[0] +0.9, p_orign[1] + 2.5)
        p_c = (p_orign[0] -0.9, p_orign[1] - 2.5)
        p_d = (p_orign[0] +0.9, p_orign[1] - 2.5)
        p_y = (p_orign[0]     , p_orign[1] + 1)

        p_a = rotate(p_orign,p_a,u.dir_rad_anti)
        p_b = rotate(p_orign,p_b,u.dir_rad_anti)
        p_c = rotate(p_orign,p_c,u.dir_rad_anti)
        p_d = rotate(p_orign,p_d,u.dir_rad_anti)
        p_y = rotate(p_orign,p_y,u.dir_rad_anti)
        u.rectangualr_car_size    =  Polygon([p_a , p_b ,p_d, p_c])
        u.rectangualr_car_size_sympy = (p_a , p_b ,p_d, p_c)
       
        #--rotate left and right mask--
        rotate_masks(u)

        state = _check_state(u)
        u.state = state
        if u.state == "bottom":
            u.current_mask = "right"
        elif u.state == "top":
            u.current_mask = "left"
        elif u.state == "right":
            u.current_mask = "right"
        elif u.state == "left":
            u.current_mask = "left"
        else:
            u.current_mask = 0

    for u in users:
        u.add_relative_perception_view([],sim.perception_range,sim=sim,add=False,calc_utility=True)
    return




def _check_state(u):
    #https://stackoverflow.com/a/36400130

    top=\
       [(490,536),
        (500,500),
        (500,500),
        (490,500),
        (490,536)]
    bottom=\
       [(500,500),
        (509,500),
        (509,465),
        (500,465),
        (500,500)]

    right=\
       [(500,509),
        (538,509),
        (509,500),
        (500,500),
        (500,509)]


    #right_simple_scenario=\
    #   [(497,562),
    #    (544,561),
    #    (544,552),
    #    (497,553),
    #    (497,562)]
    
    left =\
       [(454,500),
        (500,500),
        (500,490),
        (454,490),
        (454,500)]
    #top = []
    #bottom = [(500,477), (500,504), (513,504), (513,477), (500,477)]
    #right  = [(513,514), (513,487), (544,488), (544,515), (513,514)]
    #left  = [(487,514), (513,487), (544,488), (544,515), (513,514)]
    point = Point(u.x,u.y)
    polygon_top = Polygon(top)
    polygon_bottom = Polygon(bottom)
    polygon_right  = Polygon(right)
    polygon_left  = Polygon(left)
    if polygon_top.contains(point):
        return "top"
    elif polygon_bottom.contains(point):
        return "bottom"
    elif polygon_right.contains(point):
        return "right"
    elif polygon_left.contains(point):
        return "left"
    else:
        return ""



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

def unique_cars_sensed_multi_tier(associated_worker,second_offloaded_workers):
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

def new_sensed_cars_multi_tier(sensed_by_ego,associated_worker,second_offloaded_workers):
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