from assets import delays
from entities.user import user
from entities.worker import worker
from assets.helpers import sorters
from ._filters import check_direction_velocity

def lowest_latency(users:list[user],workers:list[worker]):
    selected_workers = [] 
    for u in users:
        total_delay_list = []
        
        for i,w in enumerate(workers):
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            total_delay = prop_delay + trans_delay+ cpu_delay
            total_delay_list.append(total_delay)
        _ , selected_w = sorters.get_min(total_delay_list)
        selected_w_checked = check_direction_velocity(u,workers[selected_w],selected_w)
        selected_workers.append(selected_w_checked)
    return selected_workers
