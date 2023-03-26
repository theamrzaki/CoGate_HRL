import numpy as np
from collections import Counter

from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters


def _chosen_workers_for_user(i:int,u:user,users_out_of_range:list[user],workers:list[worker],total_delay,sim,first_offlading_done,selected_workers_list):
    workers_in_range = {}
    workers_in_range_delay_perception = []
    workers_in_range_delay_perception_dict = {}

    for j,w in enumerate(workers):
        #if round(total_delay[i,j],2)!=0:
            if delays.dist_between_2_devices(u,w) <= sim.comm_range_moving:
                new_workers = dict(Counter(selected_workers_list))
                new_workers_count = 0
                if w.id in new_workers.keys():
                    new_workers_count = dict(Counter(selected_workers_list))[w.id]

                users_at_worker = new_workers_count + len(w.vehicle_list)+\
                        vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)

                #if delays.transmission_delay(u,w)+\
                #            ( 
                #                (u.service.computation_intensity * (users_at_worker)
                #                                    / 
                #                (converters.Ghz_cyclepersec(workers[j].cpuFreq)))
                #                *1000
                #            ) <= u.service.deadline:
                #    if first_offlading_done:
                #        if users_at_worker >= u.perception_required :
                #            pass
                #        else:
                #            continue
                #if first_offlading_done:
                #    if users_at_worker >= u.perception_required :
                #        pass
                #    else:
                #       continue
                #total_delay[i,j] = round(total_delay[i,j],-1)
                workers_in_range[j]= w
                quality = sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id]
                workers_in_range_delay_perception.append((total_delay[i,j] ,users_at_worker))
                workers_in_range_delay_perception_dict[(total_delay[i,j],users_at_worker)] = j
    return workers_in_range_delay_perception, workers_in_range_delay_perception_dict 

#def _heuristic(users_out_of_range:list[user],workers:list[worker],total_delay,sim,first_offlading_done):
#    """
#        each user would only be assigned to only 1 worker
#        because of the sequental nature of the loop
#    """
#    selected_workers_list = []
#    for i,u in enumerate(users_out_of_range):
#        workers_in_range_delay_perception, workers_in_range_delay_perception_dict = _chosen_workers_for_user(i,u,users_out_of_range,workers,total_delay,sim,first_offlading_done,selected_workers_list)
#        if len(workers_in_range_delay_perception) != 0:
#            s = sorters.sort_multiple_params_desc(workers_in_range_delay_perception,1)
#            selected_worker = workers_in_range_delay_perception_dict[s[0]]
#        else:
#            selected_worker = -1
#        selected_workers_list.append(selected_worker)
#
#    return selected_workers_list

def _heuristic(users_out_of_range:list[user],workers:list[worker],total_delay,sim,first_offlading_done):
    """
        each user would only be assigned to only 1 worker
        because of the sequental nature of the loop
    """
    users_potential_workers = {}
    users_potential_workers_details = {}
    all_potential_workers = []
    selected_workers_list = []
    for i,u in enumerate(users_out_of_range):
        potential_workers_details, potential_workers = _chosen_workers_for_user(i,u,users_out_of_range,workers,total_delay,sim,first_offlading_done,selected_workers_list)
        users_potential_workers[u] = potential_workers.values()

        users_potential_workers_details[u] = potential_workers_details
        all_potential_workers.extend(potential_workers.values())
    #coutn the perceptions globally
    perceptions_ints = sorters.count_repeations(all_potential_workers)

    if first_offlading_done:
        #insert the global perceptions for each user
        for i,u in enumerate(users_out_of_range):
            potential_workers_details, potential_workers = _chosen_workers_for_user(i,u,users_out_of_range,workers,total_delay,sim,first_offlading_done,selected_workers_list)
            potential_workers_details_modified  = []
            potential_workers_modified  = {}
            for k,v in potential_workers.items():
                quality = sim.association_quality[u.id][v]/sim.association_quality_number_of_updates[u.id][v]
                potential_workers_modified[(perceptions_ints[v],quality)] = v
                potential_workers_details_modified.append((perceptions_ints[v],quality))
            if len(potential_workers_details_modified) != 0:
                s = sorters.sort_multiple_params_desc(potential_workers_details_modified,1)
                if s[0][0] >= u.perception_required :
                    selected_worker = potential_workers_modified[s[0]]
                    perceptions_ints[selected_worker] += 1
                else:
                    selected_worker = -1
            else:
                selected_worker = -1
            selected_workers_list.append(selected_worker)
    else:
        for i,u in enumerate(users_out_of_range):
            workers_in_range_delay_perception, workers_in_range_delay_perception_dict = _chosen_workers_for_user(i,u,users_out_of_range,workers,total_delay,sim,first_offlading_done,selected_workers_list)
            if len(workers_in_range_delay_perception) != 0:
                s = sorters.sort_multiple_params_desc(workers_in_range_delay_perception,1)
                selected_worker = workers_in_range_delay_perception_dict[s[0]]
            else:
                selected_worker = -1
            selected_workers_list.append(selected_worker)

    return selected_workers_list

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


