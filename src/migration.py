import numpy as np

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
                log.migration(u,selected_workers[u],"offloading")
            # migration occurs
            elif log.sim.migrate:
                if u in selected_workers.keys():#exceeded comm range
                    if u.worker_associated != selected_workers[u]: 
                        workers[u.worker_associated].remove_vehicle(u)
                        u.worker_associated = selected_workers[u]
                        u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                        u.add_migration()
                        workers[selected_workers[u]].add_vehicle(u)
                        log.migration(u,selected_workers[u],"migration")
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
            


def log_adjacent_workers(users:list[user],workers:list[worker],sim):
    for u in users:
        if u.worker_associated != -1:
            adjacent_workers = 0
            adjacent_workers_perception_intensity = 0
            for surrounding_worker in workers:
                if delays.dist_between_2_devices(u,surrounding_worker) <= sim.comm_range_moving:
                    adjacent_workers+= 1
                    adjacent_workers_perception_intensity += len(surrounding_worker.vehicle_list)
            u.add_number_adjacent_workers(adjacent_workers)
            u.add_adjacent_workers_perception_intensity(adjacent_workers_perception_intensity)






def log_used_workers(users:list[user],workers:list[worker],sim):
    for u in users:
        if u.worker_associated != -1:
            w = workers[u.worker_associated]
            if w.Worker_Type == Worker_Type.static:
                sim.log.add_static_worker()
            elif w.Worker_Type == Worker_Type.Moving:
                sim.log.add_moving_worker()
            sim.log.add_worker_used()
            w.add_usage_secs()
            


def log_redundancy_with_perception_intensity(users:list[user],workers:list[worker],sim,no_offloading=False,ad_hoc=False):
    delays.cars_within_sensor(users)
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
                
                transmitters = w.vehicle_list
                transmitters.append(u)
                area_intersection ={}
                for detected_vehicles_ego_id in u.users_in_sensor_range:
                    for t in transmitters:
                        for d_id in t.users_in_sensor_range:
                            #if d_id == detected_vehicles_ego_id:
                                if d_id in area_intersection.keys():
                                    area_intersection[d_id] = max(t.area_intersection[d_id],area_intersection[d_id])
                                else:
                                    area_intersection[d_id] = t.area_intersection[d_id]
                          
                if len(area_intersection) > 0 :
                    u.add_detection_accuracy(sum(area_intersection.values())/len(area_intersection))
                else:
                    u.add_detection_accuracy(-1)

                u.add_unique_cars_sensed_by_ego(len(all_detcted_vehicles))
                u.add_largest_detected_dist(delays.largest_dist(u,all_detcted_vehicles))
                u.add_new_sensed_cars(w.new_sensed_cars)
                if len(area_intersection) > 0:
                    avg_detection_acc = (sum(area_intersection.values())/len(area_intersection))/100
                else:
                    avg_detection_acc = 1

                #if sim.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY:
                #    if sim.association_quality[u.id][w.id] == 1:
                #        sim.association_quality[u.id][w.id] = sorters.range_converter(w.new_sensed_cars*avg_detection_acc)
                #        sim.association_quality_number_of_updates[u.id][w.id] = 1
                #    else:
                #        sim.association_quality[u.id][w.id] += sorters.range_converter(w.new_sensed_cars*avg_detection_acc)
                #        sim.association_quality_number_of_updates[u.id][w.id] += 1
                #elif sim.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_IN1OBJ:
                if sim.association_quality[u.id][w.id] == 1:
                    sim.association_quality[u.id][w.id] = sorters.range_converter(w.new_sensed_cars)
                    sim.association_quality_number_of_updates[u.id][w.id] = 1
                else:
                    sim.association_quality[u.id][w.id] += sorters.range_converter(w.new_sensed_cars)
                    sim.association_quality_number_of_updates[u.id][w.id] += 1

            
            else:
                u.add_new_sensed_cars(-1)
        
    elif no_offloading:
        for u in users:
            #u.add_unique_cars_sensed(0)
            u.add_largest_detected_dist(delays.largest_dist(u,u.users_in_sensor_range_objs))
            u.add_unique_cars_sensed_by_ego(len(u.users_in_sensor_range))
            if len(set(u.users_in_sensor_range_objs)) > 0 :
                u.add_detection_accuracy(sum(u.area_intersection.values())/len(u.users_in_sensor_range_objs))
            else:
                u.add_detection_accuracy(-1)
            u.add_new_sensed_cars(-1)

    elif ad_hoc:
        already_transmitted_before = []
        for u in users:
            detected_vehicles = []
            transmitters = []
            for potential_user in users:
                if delays.dist_between_2_devices(u,potential_user) <= sim.comm_range_moving and potential_user not in already_transmitted_before and u!= potential_user:
                    detected_vehicles.extend(potential_user.users_in_sensor_range_objs)
                    transmitters.append(potential_user)
                    already_transmitted_before.append(potential_user)
            detected_vehicles.extend(u.users_in_sensor_range_objs)
            transmitters.append(u)
            detected_vehicles = set(detected_vehicles)
            u.add_largest_detected_dist(delays.largest_dist(u,detected_vehicles))
            u.add_unique_cars_sensed_by_ego(len(detected_vehicles))

            area_intersection ={}
            for detected_vehicles_ego_id in u.users_in_sensor_range:
                for t in transmitters:
                    for d_id in t.users_in_sensor_range:
                        #if d_id == detected_vehicles_ego_id:
                            if d_id in area_intersection.keys():
                                area_intersection[d_id] = max(t.area_intersection[d_id],area_intersection[d_id])
                            else:
                                area_intersection[d_id] = t.area_intersection[d_id]
                        
            if len(area_intersection) > 0 :
                u.add_detection_accuracy(sum(area_intersection.values())/len(area_intersection))
            else:
                u.add_detection_accuracy(-1)

            u.add_new_sensed_cars(-1)
    return
        
        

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