import queue
from re import I
import numpy as np
from collections import Counter

from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters



def _score_queue(workers_in_range_delay_perception_list:list,workers_in_range_delay_perception_dict:dict,queue:dict):
    i=len(workers_in_range_delay_perception_list)
    for v in workers_in_range_delay_perception_list:
        w = workers_in_range_delay_perception_dict[v] 
        if w in queue.keys():
            queue[w] += i
        else:
            queue[w] = i
        i=i-1
    return queue






def _chosen_workers_for_user(i:int,u:user,users_out_of_range:list[user],workers:list[worker],total_delay,sim,first_offlading_done,selected_workers_list):
    workers_in_range = {}
    workers_in_range_delay_perception = []
    workers_in_range_delay_perception_dict = {}

    for j,w in enumerate(workers):
        if delays.dist_between_2_devices(u,w) <= sim.comm_range_moving:
            new_workers = dict(Counter(selected_workers_list))
            new_workers_count = 0
            if w.id in new_workers.keys():
                new_workers_count = dict(Counter(selected_workers_list))[w.id]

            users_at_worker = new_workers_count + len(w.vehicle_list)+\
                    vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)

            workers_in_range[j]= w
            workers_in_range_delay_perception.append((total_delay[i,j],users_at_worker))
            workers_in_range_delay_perception_dict[(total_delay[i,j],users_at_worker)] = j
    return workers_in_range_delay_perception, workers_in_range_delay_perception_dict 

def _heuristic(users_out_of_range:list[user],workers:list[worker],total_delay,sim,first_offlading_done):
    """
        each user would only be assigned to only 1 worker
        because of the sequental nature of the loop
    """
    selected_workers_list = []
    queue = {}
    for i,u in enumerate(users_out_of_range):
        try:
            workers_in_range_delay_perception, workers_in_range_delay_perception_dict = _chosen_workers_for_user(i,u,users_out_of_range,workers,total_delay,sim,first_offlading_done,selected_workers_list)
            if len(workers_in_range_delay_perception) != 0:
                s = sorters.sort_multiple_params_desc(workers_in_range_delay_perception,2)
                _score_queue(s,workers_in_range_delay_perception_dict,queue)
                temp_sorted_list = []
                for a in range(len(workers_in_range_delay_perception)):
                    temp_sorted_list.append(workers_in_range_delay_perception_dict[s[a]])
                selected_workers_list.append(temp_sorted_list)
            else:
                selected_workers_list.append(-1)
        except Exception as e:
            pass
    scored_selected_workers_list = []
    for i in range(len(users_out_of_range)):
        try:
            if type(selected_workers_list[i]) == int:
                scored_selected_workers_list.append(selected_workers_list[i])
            else:
                result = sorters.sort_list_by_dict(selected_workers_list[i],queue)
                scored_selected_workers_list.append(result[0])
        except Exception as e:
            pass
    return scored_selected_workers_list

def _diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]

    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            
            #--------total delay---------------#
            total_delay[i][j] = current_delay - next_delay
    
    return np.array(total_delay)

def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    for u in users:
        if first_offlading_done:
            out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
            if out_of_range:
                need_to_optimize = True
                users_out_of_range.append(u)
        else:
            need_to_optimize = True
            users_out_of_range.append(u)

    if need_to_optimize :
        total_delay = _diff_delay(users_out_of_range,workers)
        selected_workers = _heuristic(users_out_of_range,workers,total_delay,sim,first_offlading_done)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
        
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated
    return selected_workers_dict


