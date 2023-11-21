from cgi import test
import numpy as np
import copy

from assets import delays
from assets.helpers import sorters
from entities.type import Worker_Type,SolveMethod

from entities.user import user
from entities.worker import worker
from src.logger import logger
from assets    import path_loss



def run_offloading_if_needed(users:list[user],workers:list[worker],selected_workers:dict,log:logger,no_offloading=False,users_with_no_worker_percentage=0):
    for u in selected_workers.keys():
        u.worker_associated_no_offloading = -1 #reset the worker assocaition when offloading
        if selected_workers[u] != -1:

            

            # first offloading 
            if u.worker_associated == -1:
                u.worker_associated = selected_workers[u]
                u.worker_associated_history.append((selected_workers[u],u.time_step))
                u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                workers[selected_workers[u]].add_vehicle(u)
                log.migration(u,selected_workers[u],workers[selected_workers[u]],"offloading")
            # migration occurs
            elif log.sim.migrate:
                if u in selected_workers.keys():#exceeded comm range
                    if u.worker_associated != selected_workers[u]: 
                        workers[u.worker_associated].remove_vehicle(u)
                        u.worker_associated = selected_workers[u]
                        u.worker_associated_history.append((selected_workers[u],u.time_step))
                        u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                        u.add_migration()
                        workers[selected_workers[u]].add_vehicle(u)
                        log.migration(u,selected_workers[u],workers[selected_workers[u]],"migration")
            # no migration occurs
            else:
                pass
            
        else:
            if no_offloading:
                """
                    when no offloading 
                    set 
                        -worker not found
                        -worker_associated =-1
                        but don't add exceed deadline 
                """
                try:
                    workers[u.worker_associated].remove_vehicle(u)
                except:
                    pass
                u.worker_associated = selected_workers[u]

                u.add_worker_not_found()
                log.worker_not_found(u)
            else:
                """
                    when exceeding system resources, 
                    and no worker can be found to satisfy
                    the user's constraints 
                    (optimization returns 0 for p_uw)
                """
                u.add_worker_not_found()
                ########u.add_exceed_deadline()
                if u.worker_associated != -1:
                    workers[u.worker_associated].remove_vehicle(u)
                u.worker_associated = -1
                log.worker_not_found(u)

    log.add_percentage_offloading_satisfaction(users_with_no_worker_percentage)


    for w in workers:
        w.vehicle_list_len_history.append(len(w.vehicle_list))




def log_used_workers(users:list[user],workers:list[worker],sim):
    #for u in users:
    #    if u.worker_associated != -1:
    #        w = workers[u.worker_associated]
    #        if w.Worker_Type == Worker_Type.static:
    #            sim.log.add_static_worker()
    #        elif w.Worker_Type == Worker_Type.Moving:
    #            sim.log.add_moving_worker()
    #        sim.log.add_worker_used()
    #        w.add_usage_secs()
    for w in workers:
        if len(w.vehicle_list) > 0:
            if w.Worker_Type == Worker_Type.static:
                sim.log.add_static_worker()
            elif w.Worker_Type == Worker_Type.Moving:
                sim.log.add_moving_worker()
            sim.log.add_worker_used()
            w.add_usage_secs()

            for u in w.vehicle_list:
                if path_loss.is_NLoS(u,w):
                    sim.log.add_NLoS_worker()
                else:
                    if path_loss.is_OLoS(u,w,users,workers):
                        sim.log.add_OLoS_worker()
                    else:
                        sim.log.add_LoS_worker()
        else:
            sim.log.add_worker_not_used()
            


def log_redundancy_with_perception_intensity(users:list[user],workers:list[worker],selected_peers,sim,no_offloading=False,ad_hoc=False):
    if not no_offloading:
        non_zero_percentage_all_DICT = {}
        for u in users:
            if u.worker_associated != -1 and u.start:
                w = workers[u.worker_associated]

                helper_vehicles = copy.deepcopy(w.vehicle_list)
                if selected_peers != None:
                    if selected_peers[u.worker_associated] != -1:
                        helper_vehicles = []
                        for peer_worker in selected_peers[u.worker_associated]:
                            helper_vehicles.extend(copy.deepcopy(workers[peer_worker].vehicle_list))
                if sim.simulation_sec == 10:
                    aaa=2
                if len(helper_vehicles)>0:
                    non_zero_percentage_all = u.add_relative_perception_view(helper_vehicles,sim.perception_range,sim=sim)
                    non_zero_percentage_all_DICT[u] = non_zero_percentage_all
                else:
                    non_zero_percentage_all = 0#take ego

                non_zero_percentage_without_ego = u.add_relative_perception_view([h for h in helper_vehicles if h.id != u.id],sim.perception_range,sim=sim)
                if non_zero_percentage_without_ego == 0:
                    u.add_perception_failed()
                else:
                    u.add_perception_succed()

                just_ego_vehicles = []
                for h in helper_vehicles:
                    if h.id == u.id:
                        just_ego_vehicles.append(h)
                if len(just_ego_vehicles)>0:
                    non_zero_percentage_ego = u.add_relative_perception_view(just_ego_vehicles,sim.perception_range,False,sim=sim)
                    diff_non_zero_percentage = non_zero_percentage_all - non_zero_percentage_ego
                    if len(helper_vehicles)==0:
                        non_zero_percentage_all=non_zero_percentage_ego
                else:#no new helper vehicles
                    diff_non_zero_percentage = 0

                if u.true_mask == u.current_mask:
                    sim.association_quality[u.id] = non_zero_percentage_all
                else:
                    sim.association_quality[u.id] = non_zero_percentage_ego
                
                ##if u.current_mask != 0:
                ##    if sim.association_quality[u.id] ==0:
                ##        u.add_perception_failed()
                ##    else:
                ##        u.add_perception_succed()

            else:
                if u.start:
                    helper_vehicles = [u]
                    non_zero_percentage = u.add_relative_perception_view(helper_vehicles,sim.perception_range,sim=sim)
                    sim.association_quality[u.id] = non_zero_percentage
        #np.savetxt("test/association_quality_" +str(sim.simulation_sec)+".txt" , sim.association_quality)
        if sim.simulation_sec == 10:
            aaa=2
    elif no_offloading:
        for u in users:
            if u.start == False:
                continue
            u.add_relative_perception_view([u],sim.perception_range,sim=sim)


    return
        
