from assets import delays, congestion_packet_success
from assets.helpers import converters

from entities.user import user
from entities.worker import worker
from src.logger import logger
from entities.type import SystemModel


"""
    1- get transmitters_within_interferance_range
    2- get prob. of droping --> add new param for dropping as simple as this
"""
def users_send_data(users:list[user],workers:list[worker],log:logger,sim,hybrid_action_multi=False,no_offloading=False):
    for u in users:
        if u.worker_associated != -1:
            users_within_interferance , workers_within_interferance = congestion_packet_success.congestion(u,users,workers,sim)
            w = workers[u.worker_associated]
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            total_data_delay = 0
            total_data_delay += prop_delay + trans_delay+ cpu_delay
            freq_message_sending = int(1000/total_data_delay)
            for message in range(freq_message_sending):
                
            
                
                total_users_at_worker = len(w.vehicle_list)
                if sim.System_Model == SystemModel.MULTI_LEVEL_OFFLOADING or hybrid_action_multi:
                    for workers_associated in w.worker_second_offloading_list:
                        total_users_at_worker += len(workers_associated.vehicle_list)
                    cpu_delay_second = delays.computation_delay_second_offloading(w)
                    total_data_delay += cpu_delay_second
                    workers_within_interferance += congestion_packet_success.congestion_second_offloading(u,w.worker_second_offloading_list,sim)


                

                packet_success_prob = congestion_packet_success.packet_success_prob(
                                        users_within_interferance, u.service.message_size,
                                        converters.Mbps_bps(25) , 200/1000)

                
                u.add_delay(total_data_delay)
                u.add_users_at_worker(total_users_at_worker)
                u.add_transmitters_interferance(users_within_interferance + workers_within_interferance)
                u.add_packet_success_prob(packet_success_prob)
                exceed_deadline = False
                if total_data_delay > u.service.deadline:
                    exceed_deadline = True
                    u.add_exceed_deadline()

                #log.sending_data_per_user_per_second(#per message
                #    user=u,
                #    workers=workers,
                #    selected_worker=u.worker_associated,
                #    distance = dist,
                #    total_prop_delay = u.service.freq *prop_delay,
                #    total_trans_delay = u.service.freq *trans_delay,
                #    total_cpu_delay = u.service.freq *cpu_delay,
                #    total_data_delay = total_data_delay,
                #    exceed_deadline = exceed_deadline,
                #    packet_success_prob = 
                #            str(users_within_interferance) +" # " + str(u.service.message_size)+" # " +
                #            str(converters.Mbps_bps(25)) +" # " + str(200/1000) + " = " + str(packet_success_prob)#is dropped or not ?
                #)
                log.add_num_of_messages(freq_message_sending)


def users_send_data_no_offloading(users:list[user],workers:list[worker],log:logger):
        for u in users:
                u.add_delay(0)
                log.sending_data_per_user_per_second(
                        user=u,
                        workers=workers,
                        selected_worker=-1,
                        distance = 0,
                        total_prop_delay = 0,
                        total_trans_delay = 0,
                        total_cpu_delay = 0,
                        total_data_delay = 0,
                        exceed_deadline = 0
                        #is dropped or not ?
                    )


def users_send_data_third_step(u:user,w:worker,first_offloading_cpu_delay,second_offloading_cpu_delay,log:logger):
    dist = delays.dist_between_2_devices(u,w)
    total_delay = first_offloading_cpu_delay + second_offloading_cpu_delay
    u.add_delay(total_delay)
    total_users_at_worker = len(w.vehicle_list)
    for workers_associated in w.worker_second_offloading_list:
        total_users_at_worker += len(workers_associated.vehicle_list)
    u.add_users_at_worker(total_users_at_worker)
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

"""
def workers_send_data(workers:list[worker],selected_workers:dict,sim):
    #surrounding workers to worker
    #TODO need to be somewhere else 
    #reset before reassiging
    for w in workers:
        w.worker_second_offloading_list = []

    for w in list(set(selected_workers.values())):
        worker_sink = workers[w]
        for surrounding_worker in workers:
            if delays.dist_between_2_devices(worker_sink,surrounding_worker) <= sim.comm_range_moving and\
                    surrounding_worker != worker_sink:
                    worker_sink.worker_second_offloading_list.append(surrounding_worker)
"""


def workers_send_data(users:list[user],workers:list[worker],selected_workers:dict,sim,no_offloading=False):
    #surrounding workers to users
    #TODO need to be somewhere else 
    #reset before reassiging
    for w in workers:
        w.worker_second_offloading_list = []

    #for u in selected_workers.keys():#TODO needs to be all users
    for u in users:#to get all users (even those not invloved in optimization)
        if u.worker_associated != -1:
            worker_sink = workers[u.worker_associated]
            for surrounding_worker in workers:
                if delays.dist_between_2_devices(worker_sink,surrounding_worker) <= sim.comm_range_moving and\
                    worker_sink != surrounding_worker and\
                    surrounding_worker not in worker_sink.worker_second_offloading_list:
                        worker_sink.worker_second_offloading_list.append(surrounding_worker)
            u.worker_sink_surrounding_workers_count.append(len(worker_sink.worker_second_offloading_list) + 1)

def workers_send_data_optimized(users:list[user],workers:list[worker],selected_workers:dict,workers_near_workers:list,sim,no_offloading=False):
    #surrounding workers to users
    #TODO need to be somewhere else 
    #reset before reassiging
    for w in workers:
        w.worker_second_offloading_list = []

    #for u in selected_workers.keys():#TODO needs to be all users
    for u in users:#to get all users (even those not invloved in optimization)
        if u.worker_associated != -1:
            worker_sink = workers[u.worker_associated]
            #temp_surrouding = []
            #for surrounding_worker in workers:
            #    if delays.dist_between_2_devices(worker_sink,surrounding_worker) <= sim.comm_range_moving and\
            #        worker_sink != surrounding_worker and\
            #        surrounding_worker not in temp_surrouding:
            #            temp_surrouding.append(surrounding_worker)

            for item in workers_near_workers[u.worker_associated]:
                w = workers[item]
                worker_sink.worker_second_offloading_list.append(w)
            u.worker_sink_surrounding_workers_count.append(len(worker_sink.worker_second_offloading_list) + 1)



def workers_send_data_no_offloading(users:list[user],workers:list[worker],selected_workers:dict,sim,no_offloading=False):
    #surrounding workers to users
    #TODO need to be somewhere else 
    #reset before reassiging
    for w in workers:
        w.worker_second_offloading_list = []

    #for u in selected_workers.keys():#TODO needs to be all users
    for u in users:#to get all users (even those not invloved in optimization)
        if u.worker_associated_no_offloading != -1:
            worker_sink = workers[u.worker_associated_no_offloading]
            for surrounding_worker in workers:
                if delays.dist_between_2_devices(worker_sink,surrounding_worker) <= sim.comm_range_moving and\
                    worker_sink != surrounding_worker and\
                    surrounding_worker not in worker_sink.worker_second_offloading_list:
                        worker_sink.worker_second_offloading_list.append(surrounding_worker)
            u.worker_sink_surrounding_workers_count.append(len(worker_sink.worker_second_offloading_list) + 1)
