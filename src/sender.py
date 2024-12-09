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
def users_send_data(users,workers,selected_peers,log,sim,hybrid_action_multi=False,no_offloading=False):
    #total_price = []

    for u in users:
        if u.worker_associated != -1:
            agg_delay = 0
            if selected_peers is None:
                w = workers[u.worker_associated]
                dist = delays.dist_between_2_devices(u,w)
                prop_delay = 0#delays.propagation_delay(dist)
                trans_delay = delays.transmission_delay(u)
                cpu_delay = delays.computation_delay(u,w)
                total_data_delay = 0
                total_data_delay += prop_delay + trans_delay+ cpu_delay
            else:
                selected_peer_element = selected_peers[u.worker_associated]
                delay_list = {}
                cpu_list = {}
                trans_list = {}
                for w in selected_peer_element:
                    w = workers[w]
                    dist = delays.dist_between_2_devices(u,w)
                    prop_delay = 0#delays.propagation_delay(dist)
                    trans_delay = delays.transmission_delay(u)
                    cpu_delay = delays.computation_delay(u,w)
                    total_data_delay = 0
                    total_data_delay += prop_delay + trans_delay+ cpu_delay
                    delay_list[w] = total_data_delay
                    cpu_list[w] = cpu_delay
                    trans_list[w] = trans_delay
                cpu_delay= max(cpu_list.values())
                trans_delay= max(trans_list.values())
                total_data_delay = max(delay_list.values())

                cluster_size = len(selected_peer_element)
                if cluster_size>1:
                    #choose the least delay (most computational capable worker or the least congested as the cluster head)
                    #agg_delay = cluster_size * delays.computation_delay_aggregation( u.service.computation_intensity*0.007  , min(delay_list, key=delay_list.get)) #https://stackoverflow.com/a/280156
                    cluster_head = max(cpu_list, key=cpu_list.get)
                    agg_delay = delays.computation_delay_aggregation(cluster_size * sim.agg_latency  , cluster_head) #https://stackoverflow.com/a/280156
                    if(workers[u.worker_associated]!= cluster_head):
                        u.add_worker_cost(cluster_head.bid,sim.simulation_sec)
                        #total_price.append("cooperate:" + str(cluster_head.bid))
                else:
                    agg_delay = 0
                if cluster_size <= 0:
                    a=1
                u.add_cluster_size(cluster_size)
            if agg_delay >100:
                print("#######   high agg delay   ########", agg_delay)
            freq_message_sending = 1###int(1000/total_data_delay)
            if freq_message_sending == 0:
                freq_message_sending = 1

            for message in range(freq_message_sending):
                
            
                
                total_users_at_worker = len(w.vehicle_list)

                exceed_deadline = False
                if total_data_delay > u.service.deadline:
                    print("total_data_delay exceed:",total_data_delay)
                    exceed_deadline = True
                    u.add_exceed_deadline()
                else:
                    u.add_within_deadline()
                u.add_cpu_delay(cpu_delay)
                u.add_trans_delay(trans_delay)
                u.add_delay(total_data_delay+agg_delay)
                u.add_delay_with_agg(total_data_delay,agg_delay)
                u.add_agg_delay(agg_delay)
                ##if total_users_at_worker<2:
                ##    print()
                u.add_users_at_worker(total_users_at_worker)
                u.add_worker_cost(workers[u.worker_associated].bid,sim.simulation_sec)
                #total_price+= workers[u.worker_associated].bid
                #total_price.append("normal:" + str(workers[u.worker_associated].bid))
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

    #with open("prices.txt","a+") as p:
    #    for a in total_price:
    #        p.write(str(a)+"\n")
