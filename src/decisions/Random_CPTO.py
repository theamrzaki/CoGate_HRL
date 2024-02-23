import numpy as np
from docplex.mp.model import Model
import random

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays,grid_system
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters
from assets    import path_loss

def optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,dec_percentage,first_offlading_done,sim):
    users_shape   = total_delay.shape[0]
    selected_workers = np.full(shape=(users_shape),fill_value=-1)
    selected_workers = selected_workers.astype(int)
    workers_cap = {}
    for w in workers:
        available_cpu = converters.Ghz_cyclepersec(w.cpuFreq)
        workers_cap[w]  = int((users_out_of_range[0].service.deadline /1000* available_cpu) /users_out_of_range[0].service.computation_intensity)

    for i,u in enumerate(users_out_of_range):
        potential_workers = []
        for w in workers:
            #if delays.dist_between_2_devices(u,w) <= sim.comm_range_moving:
                potential_workers.append(w.id)
        if len(potential_workers)>0:
            potential_w_id = random.choice(potential_workers)
            potential_worker_obj = workers[potential_w_id]
            if workers_cap[potential_worker_obj]>0:
                workers_cap[potential_worker_obj] -= 1
                selected_workers[i] = potential_worker_obj.id
        else:
            selected_workers[i] = -1
    return selected_workers

def diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]
    dec_percentage = [ [0.0]*len(workers) for i in users]
    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay
        current_power = current_worker.get_energy_used()

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            next_power = w.get_energy_used()

            #--------total delay---------------#
            total_delay[i][j] = (current_delay - next_delay)# + 20*(current_power-next_power)
            #if current_worker.Worker_Type == Worker_Type.static and w.Worker_Type == Worker_Type.Moving:
            dec_percentage[i][j] = (total_delay[i][j] / current_delay) * 100
                #if dec_percentage < 70:
                #    total_delay[i][j]=-100
                #else:
                #    print(dec_percentage)

                #print(dec_percentage)
    return np.array(total_delay), np.array(dec_percentage)

def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    for u in users:
        if u.current_mask != 0:
            #need_to_optimize = True
            #users_out_of_range.append(u)
            #if sim.association_quality[u.id]<30:#/sim.#association_quality_number_of_updates[u.id][w.id] <28:
                need_to_optimize = True
                users_out_of_range.append(u)

    if need_to_optimize :
        total_delay,dec_percentage = diff_delay(users_out_of_range,workers)
        selected_workers = optimization_problem(users_out_of_range,workers,total_delay,dec_percentage,first_offlading_done,sim)
        
        for i,u in enumerate(users_out_of_range):
            
            if u.budget >0:
                pass
            else:
                selected_workers[i] = -1

            selected_workers_dict[u] = selected_workers[i]

            if selected_workers[i] != -1:
                u.budget -=1
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated
    return selected_workers_dict
