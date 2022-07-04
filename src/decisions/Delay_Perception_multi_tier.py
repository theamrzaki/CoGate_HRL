import numpy as np
from docplex.mp.model import Model

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters
from src.sender import users_send_data_third_step


def first_optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,sim):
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
    
    #--------perception_constraint-----------#
    for i,u in enumerate(users_out_of_range):
        for j,w in enumerate(workers):
            if round(total_delay[i,j],2)!=0:
                sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape))
                vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)
    
                assignmnet_model.add_constraint((sum_of_users_at_worker + vehicle_list_not_in_optimization)
                                                + ((1-x[i,j]) *2*u.perception_required)
                                                >= u.perception_required)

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


    obj_fn = sum(round(total_delay[i,j],2)*x[i,j] for i in range(users_shape) for j in range(workers_shape))
    Cooperative_Perception = sum(x[i,j] for i in range(users_shape) for j in range(workers_shape))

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
    #print(solution)
    for i in range(users_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i,j)].solution_value
    
    for i in range(users_shape):
        try:
            selected_workers[i] = np.where(result[i]==1)[0][0]
        except: #if not found #TODO we can find a better condition
            selected_workers[i] = -1

    return selected_workers

def second_optimization_problem(workers:list[worker],total_delay,sim):
    assignmnet_model = Model('Assignment')
    perception_intensity = [len(w.vehicle_list)  for w in workers]
    workers_shape = len(workers)

    x = assignmnet_model.binary_var_matrix(workers_shape,
                                           workers_shape,
                                           name="x")

    result = np.full(shape=(workers_shape,workers_shape),fill_value=-1)
    selected_workers = np.full(shape=(workers_shape),fill_value=-1)
    selected_workers = selected_workers.astype(int)

    #--------service_at_one_node--------------#
    assignmnet_model.add_constraints((sum(x[i,j] for j in range(workers_shape)) <= 1
                                    for i in range(workers_shape)),
                                    names = 'send_to_one_node')
    
    
    #-----communication range constraint-------#
    if Constraints.range in sim.constraints:
        for i,w1 in enumerate(workers):
            for j,w2 in enumerate(workers):
                    assignmnet_model.add_constraint(x[i,j]*delays.dist_between_2_devices(w1,w2) <= sim.comm_range_moving )
    
    obj_fn   = sum(round(perception_intensity[j],2)*x[i,j] for i in range(workers_shape) for j in range(workers_shape))
    #delay_fn = sum(round(total_delay[i,j],2)*x[i,j] for i in range(workers_shape) for j in range(workers_shape))

    #priorities=[1,2]
    #weights=[1,-1]
    #assignmnet_model.set_multi_objective('max',[obj_fn,delay_fn],priorities,weights)
    assignmnet_model.set_objective('max',obj_fn)

  
    solution = assignmnet_model.solve()
    for i in range(workers_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i,j)].solution_value
    
    for i in range(workers_shape):
        try:
            selected_workers[i] = np.where(result[i]==1)[0][0]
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


def diff_delay_worker(users:list[worker],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]

    for i,u in enumerate(users):
        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay_second_offloading(w)
            cpu_delay = delays.computation_delay_second_offloading(w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            
            #--------total delay---------------#
            total_delay[i][j] = next_delay
    
    return np.array(total_delay)


def solve_first_offloading(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    for u in users:
        if first_offlading_done:
            out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
            if out_of_range:
                need_to_optimize = True
                users_out_of_range.append(u)
        else:
            need_to_optimize = True
            users_out_of_range.append(u)

    if need_to_optimize :
        total_delay = diff_delay(users_out_of_range,workers)
        selected_workers = first_optimization_problem(users_out_of_range,workers,total_delay,sim)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
        
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated
    return selected_workers_dict

def solve_second_offloading(workers:list[worker],sim):
    selected_workers = []
    total_delay = diff_delay_worker(workers,workers)
    selected_workers = second_optimization_problem(workers,total_delay,sim)
    return selected_workers

def solve_third_choose_worker(users:list[user],workers:list[worker],workers_collectors:list[int],sim):
    selected_workers = {}
    for u in users:
        selected_workers[u] = -1

    workers_collectors_objs = []
    for w in workers:
        if w.id in workers_collectors:
            workers_collectors_objs.append(w)
    
    #TODO needs to be called from controller
    for u in users:
        for w in workers_collectors_objs:
            workers_collecters_selected_dict = {}
            if delays.dist_between_2_devices(u,w) <= sim.comm_range_moving:
                if len(w.vehicle_list) > 0 :
                    selected_workers[u] = w.id  
                    workers_collecters_selected_dict[w] = len(w.vehicle_list)

        if len(list(workers_collecters_selected_dict.keys()))>0:
            #select sink worker in vicinity with the biggest perception intensity
            worker_to_associate_to = sorters.sort_dict_by_value(workers_collecters_selected_dict)[0][0]
            first_offloading_cpu_delay  = delays.computation_delay(worker_to_associate_to.vehicle_list[0],worker_to_associate_to) #all curent users same sercie
            second_offloading_cpu_delay = 0#delays.computation_delay_second_offloading(w)
            users_send_data_third_step(u,w,first_offloading_cpu_delay,second_offloading_cpu_delay,sim.log)
            

    return selected_workers
