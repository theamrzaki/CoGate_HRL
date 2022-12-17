from cgi import test
import numpy as np
import copy

from assets import delays
from assets.helpers import sorters
from entities.type import Worker_Type,SolveMethod

from entities.user import user
from entities.worker import worker
from src.logger import logger



def run_first_step_offloading(users:list[user],workers:list[worker],selected_workers:dict,log:logger):
    for u in selected_workers.keys():
        if selected_workers[u] != -1:
            # first offloading 
            if u.worker_associated == -1:
                u.worker_associated = selected_workers[u]
                u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                workers[selected_workers[u]].add_vehicle(u)
            # migration occurs
            elif log.sim.migrate:
                if u in selected_workers.keys():#exceeded comm range
                    if u.worker_associated != selected_workers[u]: 
                        workers[u.worker_associated].remove_vehicle(u)
                        u.worker_associated = selected_workers[u]
                        u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                        workers[selected_workers[u]].add_vehicle(u)
            # no migration occurs
            else:
                pass
            
        else:
            u.worker_associated = -1




def run_migration_if_needed(users:list[user],workers:list[worker],selected_workers:dict,log:logger,no_offloading=False):
    for u in selected_workers.keys():
        u.worker_associated_no_offloading = -1 #reset the worker assocaition when offloading
        if selected_workers[u] != -1:
            # first offloading 
            if u.worker_associated == -1:
                u.worker_associated = selected_workers[u]
                u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                workers[selected_workers[u]].add_vehicle(u)
                log.migration(u,selected_workers[u],workers[selected_workers[u]],"offloading")
            # migration occurs
            elif log.sim.migrate:
                if u in selected_workers.keys():#exceeded comm range
                    if u.worker_associated != selected_workers[u]: 
                        workers[u.worker_associated].remove_vehicle(u)
                        u.worker_associated = selected_workers[u]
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
                u.worker_associated = -1
                log.worker_not_found(u)

def run_migration_if_needed_no_offloading(users:list[user],workers:list[worker],selected_workers:dict,log:logger):
    for u in users:
        if u.worker_associated != -1:
            workers[u.worker_associated].remove_vehicle(u)

        u.worker_associated = -1 #reset worker association when no offloading
        u.add_worker_not_found()
        log.worker_not_found(u)
        if u in selected_workers.keys():
            u.worker_associated_no_offloading = selected_workers[u]
            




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
        else:
            sim.log.add_worker_not_used()
            


def log_redundancy_with_perception_intensity(users:list[user],workers:list[worker],sim,no_offloading=False,ad_hoc=False):
    if sim.simulation_sec % sim.quality_memory ==0:
        sim.init_association_quality() #reset all quality bec we only look 1step back
    if not no_offloading and not ad_hoc:
        for u in users:
            if u.worker_associated != -1:
                w = workers[u.worker_associated]
                if len(w.vehicle_list)>0:
                    w.unique_cars_sensed = delays.unique_cars_sensed(w.vehicle_list)
                    w.new_sensed_cars, new_sensed_cars_list    = delays.new_sensed_cars(u.users_in_sensor_range_objs,w.vehicle_list)
                all_detcted_vehicles = set(u.users_in_sensor_range_objs).union(new_sensed_cars_list)
                

                helper_vehicles = copy.deepcopy(w.vehicle_list)
                u.add_unique_cars_sensed_by_ego(len(all_detcted_vehicles))
                if len(helper_vehicles)>0:
                    non_zero_percentage_all = u.add_relative_perception_view(helper_vehicles)
                else:
                    non_zero_percentage_all = 0

                just_ego_vehicles = []
                for h in helper_vehicles:
                    if h.id == u.id:
                        just_ego_vehicles.append(h)
                if len(just_ego_vehicles)>0:
                    non_zero_percentage_ego = u.add_relative_perception_view(just_ego_vehicles,False)
                    diff_non_zero_percentage = non_zero_percentage_all - non_zero_percentage_ego
                else:#no new helper vehicles
                    diff_non_zero_percentage = 0

                #if diff_non_zero_percentage>0:
                #    print(diff_non_zero_percentage)
                u.add_largest_detected_dist(delays.avg_dist(u,helper_vehicles))
                
                
                new_sensed_cars = w.new_sensed_cars
                if w.new_sensed_cars == 0:
                    new_sensed_cars = 1
                if sim.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_AWARNESS:
                    cureent_aawareness_level_list = 1
                    if len(u.awareness_level_list) > 0:
                        if u.awareness_level_list[-1] != 0:
                            cureent_aawareness_level_list = u.awareness_level_list[-1]/100

                    
                    if sim.association_quality[u.id][w.id] == 1:
                        sim.association_quality[u.id][w.id] = sorters.range_converter(cureent_aawareness_level_list*new_sensed_cars)
                        sim.association_quality_number_of_updates[u.id][w.id] = 1
                    else:
                        sim.association_quality[u.id][w.id] += sorters.range_converter(cureent_aawareness_level_list*new_sensed_cars)
                        sim.association_quality_number_of_updates[u.id][w.id] += 1
                elif sim.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY or sim.Solve_Method == SolveMethod.DELAY_PERCEPTION or sim.Solve_Method == SolveMethod.DELAY_PERCEPTION_MTHG or sim.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_MTHG:
                    
                    if sim.association_quality[u.id][w.id] == 1:
                        sim.association_quality[u.id][w.id] = sorters.range_converter( diff_non_zero_percentage)
                        sim.association_quality_number_of_updates[u.id][w.id] = 1
                    else:
                        sim.association_quality[u.id][w.id] += sorters.range_converter(diff_non_zero_percentage)
                        sim.association_quality_number_of_updates[u.id][w.id] += 1
                u.add_new_sensed_cars(sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id])
            else:
                helper_vehicles = [u]
                non_zero_percentage = u.add_relative_perception_view(helper_vehicles)
                u.add_new_sensed_cars(-100)
        #np.savetxt("test/association_quality_" +str(sim.simulation_sec)+".txt" , sim.association_quality)

    elif no_offloading:
        for u in users:
            #u.add_unique_cars_sensed(0)
            u.add_largest_detected_dist(delays.avg_dist(u,u.users_in_sensor_range_objs))
            u.add_unique_cars_sensed_by_ego(len(u.users_in_sensor_range))
            u.add_relative_perception_view([u])

            u.add_new_sensed_cars(-100)

    elif ad_hoc:
        already_transmitted_before = []
        for u in users:
            helper_vehicles = []
            for potential_user in users:
                if delays.dist_between_2_devices(u,potential_user) <= sim.comm_range_moving and potential_user not in already_transmitted_before and u!= potential_user:
                    helper_vehicles.append(potential_user)
                    already_transmitted_before.append(potential_user)
            helper_vehicles.append(u)
            u.add_relative_perception_view(helper_vehicles)
            u.add_largest_detected_dist(delays.avg_dist(u,helper_vehicles))

            u.add_new_sensed_cars(-100)
    return
        
def log_redundancy_with_perception_intensity_ad_hoc(users:list[user],selected_users:list[worker],sim):
    test_ego = {}
    
    #flush all helper vehicles 
    for ego in users:
        ego.helper_vehicles = []

    for helper_vehicle,ego in selected_users.items():
        if ego!= -1:
            users[ego].helper_vehicles.append(helper_vehicle)
            if ego not in test_ego.keys():
                test_ego[ego] = []
            test_ego[ego].append(helper_vehicle.id)

    a=1
    for ego in users:
        ego.add_relative_perception_view(ego.helper_vehicles)
        ego.add_largest_detected_dist(delays.largest_dist(ego,ego.helper_vehicles))

        ego.add_new_sensed_cars(-100)

def log_redundancy_with_perception_intensity_multi_tier(users:list[user],workers:list[worker],sim):
    delays.cars_within_sensor(users)
    for u in users:
        w = workers[u.worker_associated]
        w.unique_cars_sensed = delays.unique_cars_sensed_multi_tier(w,w.worker_second_offloading_list)
        w.new_sensed_cars    = delays.new_sensed_cars_multi_tier(u.users_in_sensor_range,w,w.worker_second_offloading_list)
        u.add_unique_cars_sensed(w.unique_cars_sensed)
        u.add_unique_cars_sensed_by_ego(len(set(u.users_in_sensor_range)))
        u.add_new_sensed_cars(w.new_sensed_cars)
    return