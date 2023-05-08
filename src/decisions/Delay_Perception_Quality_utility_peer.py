import numpy as np
from docplex.cp.model import CpoModel
from docplex.mp.model import Model

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters


def optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,next_delay_matrix,dec_percentage,first_offlading_done,sim):
    assignmnet_model = Model('Assignment')

    users_shape   = total_delay.shape[0]
    workers_shape = total_delay.shape[1]

    x = assignmnet_model.binary_var_matrix(users_shape,
                                           workers_shape,
                                           name="x")
    y = assignmnet_model.binary_var_matrix(workers_shape,
                                           workers_shape,
                                           name="y")
    
    z = assignmnet_model.binary_var_cube(users_shape,
                                           workers_shape,
                                           workers_shape,
                                           name="z")
    
    result      = np.full(shape=(users_shape  ,workers_shape),fill_value=-1)
    result_peer = np.full(shape=(workers_shape,workers_shape),fill_value=-1)
    result_z    = np.full(shape=(users_shape,workers_shape,workers_shape),fill_value=-1)

    selected_workers = np.full(shape=(users_shape),fill_value=-1)
    selected_workers = selected_workers.astype(int)
    selected_peers = np.full(shape=(workers_shape),fill_value=-1)
    selected_peers = selected_peers.astype(int)

    #--------service_at_one_node--------------#
    assignmnet_model.add_constraints((sum(x[a,i] for i in range(workers_shape)) <= 1
                                    for a in range(users_shape)),
                                    names = 'service_at_one_node')
    
    ####--------one_peer_no_loops--------------#
    assignmnet_model.add_constraints((sum(y[i,j] for j in range(workers_shape)) <= 2
                                    for i in range(workers_shape)),
                                    names = 'one_peer_no_loops')
    
    #--------perception_constraint-----------#
    for i,u in enumerate(users_out_of_range):
        for j,w in enumerate(workers):
                sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape)) 
                assignmnet_model.add_constraint((sum_of_users_at_worker) + (1-x[i,j])*2*2 >= 2)

    #--------y_constraint-----------#
    """
    y_01 --> at least one user at worker 0 
             at least one user at worker 1
    """
    for i,_ in enumerate(workers):
        for j,_ in enumerate(workers):
            sum_of_users_at_worker_i = sum(x[a,i] for a in range(users_shape)) 
            assignmnet_model.add_constraint(
                    (y[i,j] * sum_of_users_at_worker_i)  + (1-(y[i,j] ))*2  >=1 
                )
            sum_of_users_at_worker_j = sum(x[a,j] for a in range(users_shape)) 
            assignmnet_model.add_constraint(
                    (y[i,j] * sum_of_users_at_worker_j)  + (1-(y[i,j] ))*2  >=1 
                )


    ##-----deadline constraint-----------------#
    for i,_ in enumerate(workers):
                assignmnet_model.add_constraint(
                            
                                   sum( y[i,j] *  sum(x[a,j]*2e8 for a in range(users_shape))/converters.Ghz_cyclepersec(w.getcpuFreq()) for j,w in enumerate(workers))
                                  <= users_out_of_range[0].service.deadline/1000
                            ,
                            ctname = 'deadline'
                )
                
    #-----------z-constraint-----------------------#
    for a,_ in enumerate(users_out_of_range):
        for i,_ in enumerate(workers):
            for j,_ in enumerate(workers):
                assignmnet_model.add_constraint(z[a,i,j] <= y[i,j])
                assignmnet_model.add_constraint(z[a,i,j] <= x[a,i])
                assignmnet_model.add_constraint(z[a,i,j] >= y[i,j]+x[a,i]-1)

    obj_fn = sum(z[a,i,j] *
                        (
                            sum(x[b,i]*(users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape)) 
                            +
                            sum(x[b,j]*(users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b!=a)
                        )
                for j in range(workers_shape) for i in range(workers_shape)for a in range(users_shape))
                
    #obj_fn = sum(
    #            sum(
    #                [x[ia,j]*x[ib,j]*(users_out_of_range[ia].get_utility_user_user#(users_out_of_range[ib])) for ib in range(users_shape)]
    #            ) 
    #            for ia in range(users_shape) for j in range(workers_shape))





    #obj_fn = sum(z[a,i,j]*
    #                sum(
    #                    [x[a,j]*x[b,j]*(users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) +
    #                     x[a,k]*x[b,k]*(users_out_of_range[a].get_utility_user_user(users_out_of_range[b]))
    #                    for b in range(users_shape)]
    #                    ) 
    #                for a in range(users_shape) 
    #            for k in range(workers_shape) for j in range(workers_shape))

    assignmnet_model.set_objective('max',obj_fn)

    solution = assignmnet_model.solve()
    print(solution)
    #print(str(obj_fn))
    for a in range(users_shape):
        for i in range(workers_shape):
            result[a][i] = x[(a,i)].solution_value
    for i in range(workers_shape):
        for j in range(workers_shape):
            result_peer[i][j] = y[(i,j)].solution_value 
    for a in range(users_shape):
        for i in range(workers_shape):
            for j in range(workers_shape):
                result_z[a][i][j] = z[(a,i,j)].solution_value 

    for a in range(users_shape):
        try:
            selected_workers[a] = np.where(result[a]==1)[0][0]
        except: #if not found #TODO we can find a better condition
            selected_workers[a] = -1

    for j in range(workers_shape):
        try:
            selected_peers[j] = np.where(result_peer[j]==1)[0][0]
        except: #if not found #TODO we can find a better condition
            selected_peers[j] = -1

    return selected_workers


def optimization_problem_old(users_out_of_range:list[user],workers:list[worker],total_delay,next_delay_matrix,dec_percentage,first_offlading_done,sim):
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
                sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape)) 
                vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)
    ##
                assignmnet_model.add_constraint((sum_of_users_at_worker) + (1-x[i,j])*2*2 >= 2)
#
    ##-----deadline constraint-----------------#
    #for j,w in enumerate(workers):
    #            vehicle_list_not_in_optimization, delay_dict = vehicle_in_worker.vehicle_list_not_in_optimization_with_delay(workers,users_out_of_range,w.vehicle_list)
    #            if users_out_of_range[0].service.deadline- delay_dict[w] <0:
    #                delay_dict[w] = users_out_of_range[0].service.deadline
    #            assignmnet_model.add_constraint(
    #                        sum(round(next_delay_matrix[i,j],2)*x[i,j] for i,u in enumerate(users_out_of_range))  <= users_out_of_range[0].service.deadline- delay_dict[w]
    #                        ,
    #                        ctname = 'deadline'
    #            )
    #for j,w in enumerate(workers):
    #            assignmnet_model.add_constraint(
    #                        sum(round(next_delay_matrix[i,j],2)*x[i,j] for i,u in enumerate(users_out_of_range))  <= users_out_of_range[0].service.deadline
    #                        ,
    #                        ctname = 'deadline'
    #            )
    
    #-----communication range constraint-------#
    #if Constraints.range in sim.constraints:
    #    for i,u in enumerate(users_out_of_range):
    #        for j,w in enumerate(workers):
    #                assignmnet_model.add_constraint(x[i,j]*delays.dist_between_2_devices(u,w) <= sim.comm_range_moving )
    """
    for j,w in enumerate(workers):
        for ia,u in enumerate(users_out_of_range):
            for ib,u in enumerate(users_out_of_range):
                    assignmnet_model.add_constraint(
                        x[ia,j]*x[ib,j]*users_out_of_range[ia].get_utility_user_user(users_out_of_range[ib]) >= 10*x[ia,j]*x[ib,j] )
    
    for j,w in enumerate(workers):
        for ia,u in enumerate(users_out_of_range):
            assignmnet_model.add_constraint( (sum([x[ia,j]*x[ib,j]*(users_out_of_range[ia].get_utility_user_user(users_out_of_range[ib])) for ib in range(ia,users_shape)])) >= 60*x[ia,j])
    """
    #Cooperative_Perception = sum(x[i,j] for i in range(users_shape) for j in range(workers_shape))

    #for ia in range(users_shape):
    #     for ib in range(ia,users_shape):
    #         print(users_out_of_range[ia].get_utility_user_user(users_out_of_range[ib]))

    #obj_fn = sum(sum([x[ia,j]*x[ib,j]*(users_out_of_range[ia].get_utility_user_user(users_out_of_range[ib]))* (max(total_delay[ia][j] , total_delay[ib][j])) for ib in range(ia,users_shape)]) for ia in range(users_shape) for j in range(workers_shape))

    obj_fn = sum(sum([x[ia,j]*x[ib,j]*(users_out_of_range[ia].get_utility_user_user(users_out_of_range[ib])) for ib in range(users_shape)]) for ia in range(users_shape) for j in range(workers_shape))

    assignmnet_model.set_objective('max',obj_fn)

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


def diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]
    next_delay_matrix = [ [0.0]*len(workers) for i in users]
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
            next_delay_matrix[i][j] = next_delay

            #--------total delay---------------#
            total_delay[i][j] = ((current_delay - next_delay)/current_delay)# + 20*(current_power-next_power)
            #if current_worker.Worker_Type == Worker_Type.static and w.Worker_Type == Worker_Type.Moving:
            dec_percentage[i][j] = (total_delay[i][j] / current_delay) * 100
                #if dec_percentage < 70:
                #    total_delay[i][j]=-100
                #else:
                #    print(dec_percentage)

                #print(dec_percentage)
    return np.array(total_delay), np.array(next_delay_matrix),np.array(dec_percentage)

def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    selected_workers_dist_dict = {}
    for u in users:
        #if first_offlading_done:
        #    if u.current_mask != 0:
        #        need_to_optimize = True
        #        users_out_of_range.append(u)
#
        #    w = workers[u.worker_associated]
        #    if sorters.range_converter(sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id]) <-1:
        #        need_to_optimize = True
        #        users_out_of_range.append(u)
        #else:
        #    need_to_optimize = True
        #    users_out_of_range.append(u)
            if u.current_mask != 0:
                #out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
                #if out_of_range or sim.association_quality[u.id]<30:
                    need_to_optimize = True
                    users_out_of_range.append(u)
    
    if need_to_optimize :
        total_delay,next_delay_matrix,dec_percentage = diff_delay(users_out_of_range,workers)
        selected_workers = optimization_problem(users_out_of_range,workers,total_delay,next_delay_matrix,dec_percentage,first_offlading_done,sim)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
            if selected_workers[i] != -1:
                selected_workers_dist_dict[u] = delays.dist_between_2_devices(u,workers[selected_workers[i]]) 
            else:
                selected_workers_dist_dict[u] = -1
        for u in users:
             if u not in users_out_of_range:
                  selected_workers_dict[u] = -1
                  selected_workers_dist_dict[u] = -1
        #import matplotlib.pyplot as plt
        #import matplotlib.cm as cm
        #colors = cm.rainbow(np.linspace(0, 1, len(workers)+1))
        #fig, ax = plt.subplots()
        #for i,w in enumerate(workers):
        #    ax.scatter(w.x,w.y,color=colors[i],marker='x', alpha=0.5)
        #for u in users_out_of_range:
        #    ax.scatter(u.x,u.y,color=colors[selected_workers_dict[u]])
        #for w in workers:
        #    ax.annotate(w.id, (w.x,w.y))
        #plt.show()
            #https://stackoverflow.com/questions/67825598/docplexexception-expression-xx-cannot-be-used-as-divider-of-xxxnf
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = -1 #u.worker_associated


    workers_to_users = {}
    for k,v in selected_workers_dict.items():
        if v not in workers_to_users.keys():
            workers_to_users[v] = []
        workers_to_users[v].append(k)

    #for k,v in workers_to_users.items():
    #    print(len(workers_to_users[v]))
    return selected_workers_dict
