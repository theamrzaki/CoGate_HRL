from entities.user import user
from assets import delays

def vehicle_list_not_in_optimization(users_out_of_range:list[user],vehicle_list:list[int]):
    return_list = []
    users_out_of_range_ids = [u.id for u in users_out_of_range]
    for v in vehicle_list:
        if v.id not in users_out_of_range_ids:
            return_list.append(v)
    return len(return_list)



def vehicle_list_not_in_optimization_with_delay(workers,users_out_of_range:list[user],vehicle_list:list[int]):
    return_list = []
    delay_dict = {}
    for w in workers:
        delay_dict[w] = 0
    users_out_of_range_ids = [u.id for u in users_out_of_range]
    for v in vehicle_list:
        if v.id not in users_out_of_range_ids:

            current_worker = workers[v.worker_associated]
            dist = delays.dist_between_2_devices(v,current_worker)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(v,current_worker)
            cpu_delay = delays.computation_delay(v,current_worker)
            current_delay = prop_delay + trans_delay+ cpu_delay
            delay_dict[current_worker] += current_delay
            return_list.append(v)
    return len(return_list) , delay_dict
