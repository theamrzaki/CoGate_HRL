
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
def computation_delay(u:user,w:worker):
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