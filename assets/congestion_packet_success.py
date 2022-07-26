import math

from assets import delays

from entities.user import user
from entities.vehicle import vehicle
from entities.worker import worker


def congestion(ego:user,users:list[user],workers:list[worker],sim):
    users_within_interferance = 0
    workers_within_interferance = 0
    
    users_used = []
    for u in users:
        if u.worker_associated!=-1:
            users_used.append(u)
    for tr in users_used:
        dist = delays.dist_between_2_devices(ego,tr)
        if dist < sim.interferance_range:
            users_within_interferance += 1

    workers_used = []
    for w in workers:
        if len(w.vehicle_list) > 0:
            workers_used.append(w)
    for tr in workers_used:
        dist = delays.dist_between_2_devices(ego,tr)
        if dist < sim.interferance_range:
            workers_within_interferance += 1

    return users_within_interferance , workers_within_interferance


def congestion_second_offloading(ego:user,workers:list[worker],sim):
    workers_within_interferance = 0
    workers_used = []
    for w in workers:
        if len(w.vehicle_list) > 0:
            workers_used.append(w)

    for tr in workers_used:
        dist = delays.dist_between_2_devices(ego,tr)
        if dist < sim.interferance_range:
            workers_within_interferance += 1

    return workers_within_interferance



"""
Cooperative Perception with Deep Reinforcement Learning for Connected Vehicles
[2020 IEEE Intelligent Vehicles Symposium (IV)]
"""
def packet_success_prob(transmitters_one_tier, size_one_tier,\
                     transmitters_multi_tier, size_multi_tier,\
                     data_rate, trans_interval):
    numerator = (transmitters_one_tier*size_one_tier)   +  (transmitters_multi_tier*size_multi_tier)
    denominator = data_rate*trans_interval
    packet_success_prob = math.exp(-(numerator/denominator))
    return packet_success_prob

