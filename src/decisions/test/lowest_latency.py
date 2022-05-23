from assets import delays
from entities.user import user
from entities.worker import worker
from assets.helpers import sorters
from src.decisions import filters

def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    selected_workers = {}
    users_out_of_range = [] 
    for u in users:
        if first_offlading_done:
            out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
            if out_of_range:
                users_out_of_range.append(u)
        else:
            users_out_of_range.append(u)

    for u in users_out_of_range:
        total_delay_list = []
        
        for i,w in enumerate(workers):
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            total_delay = prop_delay + trans_delay+ cpu_delay
            total_delay_list.append(total_delay)
        _ , selected_w = sorters.get_min(total_delay_list)
        selected_w_checked = selected_w
        if first_offlading_done:
            selected_w_checked = filters.check_direction(u,workers[selected_w],selected_w)
            selected_w_checked = filters.check_relative_vel(u,workers[selected_w],selected_w_checked,sim.vel_thr)
            #selected_w_checked = filters.check_delay_thr(total_delay_list[u.worker_associated],total_delay_list[selected_w_checked],u.worker_associated,selected_w_checked,sim.delay_thr)
            selected_w_checked = filters.check_comm_range(u,workers[selected_w],u.worker_associated,selected_w_checked,sim)

        selected_workers[u] = selected_w_checked
    return selected_workers
