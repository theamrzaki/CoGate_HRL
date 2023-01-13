import numpy as np
from docplex.mp.model import Model

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays,grid_system
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters
from assets    import path_loss


def optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,dec_percentage,first_offlading_done,sim):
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
    
    for i,u in enumerate(users_out_of_range):
        for j,w in enumerate(workers):
                assignmnet_model.add_constraint((sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id])*x[i,j]
                                                + ((1-x[i,j]) *2*u.rssi_required)#saved
                                                >= x[i,j] * u.rssi_required)



    #--------perception_constraint-----------#
    #for i,u in enumerate(users_out_of_range):
    #    for j,w in enumerate(workers):
    #        #if round(total_delay[i,j],2)!=0:
    #            sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape))
    #            vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)
    #
    #            assignmnet_model.add_constraint((sum_of_users_at_worker + vehicle_list_not_in_optimization)
    #                                            + ((1-x[i,j]) *2*u.perception_required)
    #                                            >= u.perception_required)


    #--------RSSI-----------#
    #for i,u in enumerate(users_out_of_range):
    #    for j,w in enumerate(workers):
    #            assignmnet_model.add_constraint(x[i,j] * (sim.recieved_rssi[u.id][w.id]/sim.recieved_rssi_number_of_updates[u.id][w.id]) 
    #                                            >= u.rssi_required)
    #

    #--------delay more than x%-----------#
    #if first_offlading_done:
    #    for i,u in enumerate(users_out_of_range):
    #        for j,w in enumerate(workers):
    #            if round(total_delay[i,j],2)!=0:
    #                assignmnet_model.add_constraint(
    #                    (x[i,j] * dec_percentage[i,j])+ 
    #                    ((1-x[i,j]) *2*50)
    #                                >= 50)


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
    if False:#Constraints.deadline in sim.constraints:
        for i,u in enumerate(users_out_of_range):
            delay_for_user = 0
            for j,w in enumerate(workers):
                #if round(total_delay[i,j],2)!=0:
                sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape))
                #vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)

                assignmnet_model.add_constraint(
                            delays.transmission_delay(u,w)+
                            ( 
                                (users_out_of_range[i].service.computation_intensity * (sum_of_users_at_worker )
                                                    / 
                                (converters.Ghz_cyclepersec(workers[j].cpuFreq)))
                                *1000
                            ) - ((1-x[i,j]) *2*u.service.deadline)
                    <= u.service.deadline,
                     ctname = 'deadline'
                )



    obj_fn = sum(round(total_delay[i,j],2)*x[i,j] for i in range(users_shape) for j in range(workers_shape))
    #Cooperative_Perception = sum((x[i,j] ) * (sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id]) for i,u in enumerate(users_out_of_range) for j,w in enumerate(workers))
    path_loss_OBJ = sum((x[i,j] ) * (sim.recieved_rssi[u.id][w.id]/sim.recieved_rssi_number_of_updates[u.id][w.id]) for i,u in enumerate(users_out_of_range) for j,w in enumerate(workers))

    #Cooperative_Perception = sum(x[i,j] for i in range(users_shape) for j in range(workers_shape))
    #"""
    #    Cooperative_Perception = sum(np.count_nonzero(sum(x[i,j]*u.perception_view_matrix for i,u in enumerate(users_out_of_range))) for j,w in enumerate(workers))
    #"""
    #if first_offlading_done:
    #    Cooperative_Perception = sum(     x[i,j]*sorters.range_converter(w.perceptions_matrix) for i in range(users_shape)     for j,w in enumerate(workers))
    #else:
    #    Cooperative_Perception = sum(x[i,j] for i in range(users_shape) for j in range(workers_shape))

     

    priorities=[2,1]
    weights=[sim.weights["beta"],sim.weights["beta"]]
    assignmnet_model.set_multi_objective('max',[path_loss_OBJ,obj_fn],priorities,weights)
    #assignmnet_model.set_objective('max',path_loss_OBJ)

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



    for i in range(users_shape):
        try:
            selected_workers[i] = np.where(result[i]==1)[0][0]
        except: #if not found #TODO we can find a better condition
            selected_workers[i] = -1

    return selected_workers

def diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]
    dec_percentage = [ [0.0]*len(workers) for i in users]
    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay
        current_power = current_worker.get_energy_used()

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            next_power = w.get_energy_used()

            #--------total delay---------------#
            total_delay[i][j] = (current_delay - next_delay)# + 20*(current_power-next_power)
            #if current_worker.Worker_Type == Worker_Type.static and w.Worker_Type == Worker_Type.Moving:
            dec_percentage[i][j] = (total_delay[i][j] / current_delay) * 100
                #if dec_percentage < 70:
                #    total_delay[i][j]=-100
                #else:
                #    print(dec_percentage)

                #print(dec_percentage)
    return np.array(total_delay), np.array(dec_percentage)


def perception_views(users:list[user],workers:list[worker]):
    #perceptions_matrix = [ [None]*len(users) for i in workers]
    for j,w in enumerate(workers):
        perceptions_matrix_list = []
        for i,u in enumerate(w.vehicle_list):
            tri_global = u.triangular_sensor_range_tri
            try:
                perception_view_matrix = w.get_relative_perception_view(tri_global)
                perceptions_matrix_list.append(perception_view_matrix)
            except Exception as e:
                print(e)

        if len(perceptions_matrix_list)>0:
            w.perceptions_matrix = np.count_nonzero(sum(np.array(perceptions_matrix_list)))
    return 


def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    for u in users:
        if first_offlading_done:
            out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
            w = workers[u.worker_associated]
            if out_of_range:
                need_to_optimize = True
                users_out_of_range.append(u)

            elif sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id] <u.rssi_required:
                need_to_optimize = True
                users_out_of_range.append(u)

            elif sim.recieved_rssi[u.id][w.id]/sim.recieved_rssi_number_of_updates[u.id][w.id] <-1:
                need_to_optimize = True
                users_out_of_range.append(u)
        else:
            need_to_optimize = True
            users_out_of_range.append(u)

    if need_to_optimize :
        total_delay,dec_percentage = diff_delay(users_out_of_range,workers)
        #perceptions_matrix = perception_views(users_out_of_range,workers)
        selected_workers = optimization_problem(users_out_of_range,workers,total_delay,dec_percentage,first_offlading_done,sim)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
        
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated
    return selected_workers_dict
