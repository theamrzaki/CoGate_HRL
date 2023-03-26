import numpy as np
from docplex.mp.model import Model

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters


def optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,first_offlading_done,sim):
    assignmnet_model = Model('Assignment')

    users_shape   = total_delay.shape[0]
    workers_shape = total_delay.shape[1]

    x = assignmnet_model.binary_var_matrix(users_shape,
                                           workers_shape,
                                           name="x")

    result = np.full(shape=(users_shape,workers_shape),fill_value=-1)
    selected_workers = np.full(shape=(users_shape),fill_value=-1)
    selected_workers = selected_workers.astype(int)

    #--------service_at_one_node--------------#
    assignmnet_model.add_constraints((sum(x[i,j] for j in range(workers_shape)) <= 1
                                    for i in range(users_shape)),
                                    names = 'service_at_one_node')
    """
    #--------perception_constraint-----------#
    for i,u in enumerate(users_out_of_range):
        for j,w in enumerate(workers):
            if round(total_delay[i,j],2)!=0:
                sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape))
                vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)
    
                assignmnet_model.add_constraint((sum_of_users_at_worker + vehicle_list_not_in_optimization)
                                                + ((1-x[i,j]) *2*u.perception_required)
                                                >= u.perception_required)
    """

    
    #--------association_quality_constraint-----------#
    if first_offlading_done:
        for i,u in enumerate(users_out_of_range):
            for j,w in enumerate(workers):
                if round(total_delay[i,j],2)!=0:
                    avg_of_assocaition = (sim.association_quality[u.id][w.id])/sim.association_quality_number_of_updates[u.id][w.id]
                    #assignmnet_model.add_constraint(x[i,j] * avg_of_assocaition
                    #                                >= int(2/sim.association_quality_number_of_updates[u.id][w.id]))#min of sorters
                    limit = (u.quality_limit)/sim.association_quality_number_of_updates[u.id][w.id]
                    assignmnet_model.add_constraint((x[i,j] * avg_of_assocaition)
                                                + ((1-x[i,j]) *2*limit)
                                                >= limit)
    



    #--------U(LTE) limit--------------------#
    #T = 1000#ms
    #if Constraints.LTE_Limit in sim.constraints:
    #    sum_of_tasks_size_in_the_system_per_sec = 0
    #    for i,u in enumerate(users_out_of_range):
    #        for j,w in enumerate(workers):
    #            worker_type = 0
    #            if w.Worker_Type == Worker_Type.static:
    #                worker_type = 1
    #            else:
    #                worker_type =0
    #
    #            #number_of_tasks_per_user = (T / (total_delay[i,j]))
    #            sum_of_tasks_size_in_the_system_per_sec += x[i,j] * worker_type * u.service.message_size*(T / (total_delay[i,j]))
    #
    #    assignmnet_model.add_constraint((sum_of_tasks_size_in_the_system_per_sec)
    #                                        <= 10*1024*1024*8) #24Mb/sec

    #--------direction constraint--------------#
    #if Constraints.dir_vel in sim.constraints:
    #    for i,u in enumerate(users_out_of_range):
    #        for j,w in enumerate(workers):
    #            if w.Worker_Type == Worker_Type.Moving:
    #                if round(total_delay[i,j],2)!=0:
    #                    assignmnet_model.add_constraint(x[i,j]*(u.dir.value - w.dir.value) == 0 )
    
    
    #--------relative velocity constraint--------------#
    #if Constraints.dir_vel in sim.constraints:
    #    for i,u in enumerate(users_out_of_range):
    #        for j,w in enumerate(workers):
    #            if w.Worker_Type == Worker_Type.Moving:
    #                if round(total_delay[i,j],2)!=0:
    #                    assignmnet_model.add_constraint(x[i,j]*(abs(u.speed - w.speed)) <= sim.vel_thr )
    

    #-----communication range constraint-------#
    if Constraints.range in sim.constraints:
        for i,u in enumerate(users_out_of_range):
            for j,w in enumerate(workers):
                    assignmnet_model.add_constraint(x[i,j]*delays.dist_between_2_devices(u,w) <= sim.comm_range_moving )
    
    #-----deadline constraint-----------------#
    #TODO --> 
    #         then sum all for users
    #         then multiply by p_uw
    #if Constraints.deadline in sim.constraints:
    #    for i,u in enumerate(users_out_of_range):
    #        delay_for_user = 0
    #        for j,w in enumerate(workers):
    #            if round(total_delay[i,j],2)!=0:
    #                sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape))
    #                vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)
#
    #                assignmnet_model.add_constraint(
    #                            delays.transmission_delay(u,w)+
    #                            ( 
    #                                (users_out_of_range[i].service.computation_intensity * (sum_of_users_at_worker + vehicle_list_not_in_optimization)
    #                                                    / 
    #                                (converters.Ghz_cyclepersec(workers[j].cpuFreq)))
    #                                *1000
    #                            ) - ((1-x[i,j]) *2*u.service.deadline)
    #                    <= u.service.deadline,
    #                     ctname = 'deadline'
    #                )
    #


    obj_fn = sum(round(total_delay[i,j],2)*x[i,j]*int(sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id]) for i,u in enumerate(users_out_of_range) for j,w in enumerate(workers))
    Cooperative_Perception = sum(x[i,j]*int(sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id]) for i,u in enumerate(users_out_of_range) for j,w in enumerate(workers))




    priorities=[1,2]
    weights=[sim.weights["alpha"],sim.weights["beta"]]
    assignmnet_model.set_multi_objective('max',[obj_fn,Cooperative_Perception],priorities,weights)
    #assignmnet_model.set_objective('max',obj_fn)

    #if first_offlading_done:
    #    #assignmnet_model.print_information()
    #    output = assignmnet_model.export_as_lp_string()
    #    f = open("demofile2.txt", "w")
    #    f.write(output)
    #    f.close()

    
    solution = assignmnet_model.solve()
    #if solution == None:
    #    output = assignmnet_model.export_as_lp_string()
    #    f = open("sims_output/"+str(sim.simulation_sec)+".txt", "w")
    #    f.write(output)
    #    f.close()
    #print(solution)
    for i in range(users_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i,j)].solution_value
    
    if Constraints.LTE_Limit in sim.constraints:
        sum_of_tasks_size_in_the_system_per_sec = 0
        for i,u in enumerate(users_out_of_range):
            for j,w in enumerate(workers):
                worker_type = 0
                if w.Worker_Type == Worker_Type.static:
                    worker_type = 1
                else:
                    worker_type =0

                number_of_tasks_per_user = (T / (total_delay[i,j]))
                current_sum = x[i,j].solution_value * u.service.message_size*(T / (total_delay[i,j]))
                sum_of_tasks_size_in_the_system_per_sec += current_sum
                if current_sum!= 0:
                    if w.Worker_Type == Worker_Type.static:
                        a = 1
                    else:
                        a = 0
        a=1



    for i,u in enumerate(users_out_of_range):
        try:
            selected_workers[i] = np.where(result[i]==1)[0][0]
            #if first_offlading_done:
            #    worker_id = selected_workers[i]
            #    avg_of_assocaition = (sim.association_quality[u.id][worker_id])/sim.association_quality_number_of_updates[u.id][worker_id]
            #    limit = 3 / sim.association_quality_number_of_updates[u.id][worker_id]
            #    if avg_of_assocaition >= limit:
            #        pass
            #    else:
            #        selected_workers[i] = -1
        except: #if not found #TODO we can find a better condition
            selected_workers[i] = -1

    return selected_workers

def diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]

    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            
            #--------total delay---------------#
            total_delay[i][j] = current_delay - next_delay
    
    return np.array(total_delay)


def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    for u in users:
        if first_offlading_done:
            out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
            no_new_detected_vehciles = False
            if sim.association_quality[u.id][workers[u.worker_associated].id] == -5:
                no_new_detected_vehciles = True
            if out_of_range or no_new_detected_vehciles:
                need_to_optimize = True
                users_out_of_range.append(u)
        else:
            need_to_optimize = True
            users_out_of_range.append(u)

    if need_to_optimize :
        total_delay = diff_delay(users_out_of_range,workers)
        selected_workers = optimization_problem(users_out_of_range,workers,total_delay,first_offlading_done,sim)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
        
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated
    return selected_workers_dict
