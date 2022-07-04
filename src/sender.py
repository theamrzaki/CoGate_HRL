from assets import delays

from entities.user import user
from entities.worker import worker
from src.logger import logger

def users_send_data(users:list[user],workers:list[worker],log:logger):
    for u in users:
        if u.worker_associated != -1:
            w = workers[u.worker_associated]
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            total_data_delay = 0
            for message in range(u.service.freq):
                total_data_delay += prop_delay + trans_delay+ cpu_delay
            
                u.add_delay(total_data_delay)
                u.add_users_at_worker(len(w.vehicle_list))
                exceed_deadline = False
                if total_data_delay > u.service.deadline:
                    exceed_deadline = True
                    u.add_exceed_deadline()

                log.sending_data_per_user_per_second(
                    user=u,
                    workers=workers,
                    selected_worker=u.worker_associated,
                    distance = dist,
                    total_prop_delay = u.service.freq *prop_delay,
                    total_trans_delay = u.service.freq *trans_delay,
                    total_cpu_delay = u.service.freq *cpu_delay,
                    total_data_delay = total_data_delay,
                    exceed_deadline = exceed_deadline
                )


def users_send_data_third_step(u:user,w:worker,first_offloading_cpu_delay,second_offloading_cpu_delay,log:logger):
    dist = delays.dist_between_2_devices(u,w)
    total_delay = first_offloading_cpu_delay + second_offloading_cpu_delay
    u.add_delay(total_delay)
    u.add_users_at_worker(len(w.vehicle_list))
    exceed_deadline = False
    if total_delay > u.service.deadline:
        exceed_deadline = True
        u.add_exceed_deadline()

    log.sending_data_per_user_per_second(
        user=u,
        workers=[w],
        selected_worker=0,
        distance = dist,
        total_prop_delay = first_offloading_cpu_delay,
        total_trans_delay = second_offloading_cpu_delay,
        total_cpu_delay = total_delay,
        total_data_delay = total_delay,
        exceed_deadline = exceed_deadline
    )


def workers_send_data(workers:list[worker],workers_collectors:list[int],log:logger):
    workers_collectors_objs = {}
    for i,w in enumerate(workers):
        if w.id in workers_collectors:
            workers_collectors_objs[i] = w

    #TODO need to be somewhere else 
    #reset before reassiging
    for w in workers:
        w.worker_second_offloading_list = []

    for i,w in enumerate(workers):
        if i in workers_collectors_objs.keys():#TODO --> check the coindition again
            workers_collectors_objs[i].worker_second_offloading_list.append(w)