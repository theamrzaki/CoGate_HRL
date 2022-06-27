
from math import sqrt

from entities.vehicle import vehicle
from entities.worker import worker
from entities.user import user

from .helpers import converters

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
def transmission_delay(user:user,worker:worker):
    trans_delay_1 = user.service.message_size/converters.Mbps_bps(user.upBW)
    #trans_delay_2 = user.service.message_size/converters.Mbps_bps(worker.downBW)
    total_trans_delay = trans_delay_1 #+ trans_delay_2
    return converters.sec_msec(total_trans_delay)


"""
- Pre-Migration of Vehicle to Network Services Based on Priority in Mobile Edge Computing (eq2 p.3) 
    (comp_intensity *  message_size / cpu_freq)

returns msec
"""
def computation_delay(u:user,w:worker):
    # computation_intensity --> cycle/bit
    # cpu_delay = (user.service.computation_intensity * user.service.message_size) / converters.Ghz_cyclepersec(worker.cpuFreq)
    
    # computation_intensity --> cycle/sec
    cpu_delay = (u.service.computation_intensity) / converters.Ghz_cyclepersec(w.getcpuFreq())
    return converters.sec_msec(cpu_delay)


"""
https://stackoverflow.com/questions/5228383/how-do-i-find-the-distance-between-two-points
"""
def dist_between_2_devices(dev1:vehicle,dev2:vehicle):
    #dist = sqrt( (x2 - x1)**2 + (y2 - y1)**2 )
    dist = sqrt( (dev2.x - dev1.x)**2 + (dev2.y - dev1.y)**2 )
    return dist


"""
Redundancy Mitigation in Cooperative Perception for Connected and Automated Vehicles
(adobted in ETSI)
    dist 4m since the last time
    vel has changed by more than 0.5m/s 
"""
def dist_diff(dev1:vehicle,dev2:vehicle):
    dist_prev = sqrt( (dev2.x_prev - dev1.x_prev)**2 + (dev2.y_prev - dev1.y_prev)**2 )
    dist_now = sqrt( (dev2.x - dev1.x)**2 + (dev2.y - dev1.y)**2 )
    dist_diff = dist_now - dist_prev
    return dist_diff


def vel_diff(dev1:vehicle,dev2:vehicle):
    vel_diff_prev = dev2.speed_prev- dev1.speed_prev
    vel_diff_now = dev2.speed- dev1.speed
    vel_diff = vel_diff_now - vel_diff_prev
    return vel_diff