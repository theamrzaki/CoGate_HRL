from assets import delays

from entities.user import user
from entities.worker import worker
from src.logger import logger

def users_send_data(users:list[user],workers:list[worker],log:logger):
    for u in users:
        if u.worker_associated != -1:
            w = workers[u.worker_associated]
            dist = delays.dist_between_2_devices(u,w)
            dist_diff = delays.dist_diff(u,w)
            vel_diff = delays.vel_diff(u,w)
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
                    dist_diff = dist_diff,
                    vel_diff =vel_diff,
                    total_prop_delay = u.service.freq *prop_delay,
                    total_trans_delay = u.service.freq *trans_delay,
                    total_cpu_delay = u.service.freq *cpu_delay,
                    total_data_delay = total_data_delay,
                    exceed_deadline = exceed_deadline
                )