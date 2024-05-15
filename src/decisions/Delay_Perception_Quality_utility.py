import numpy as np
from docplex.mp.model import Model

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters,budget


def optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,next_delay_matrix,dec_percentage,first_offlading_done,sim):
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
    # Assuming users_out_of_range is a list of user indices and workers is a list of worker indices
    for i, u in enumerate(users_out_of_range):
        for j, w in enumerate(workers):
            sum_of_users_at_worker = sum(x[i_prime, j] for i_prime in range(users_shape)) 
            # Add constraint to ensure if x[i, j] == 0, then sum_of_users_at_worker >= 2
            assignmnet_model.add_constraint(sum_of_users_at_worker + (1 - x[i, j]) * 2 * 2 >= 2)
    
    #for i, u in enumerate(users_out_of_range):
    #    for j, w in enumerate(workers):
    #        # Add constraint to ensure if x[i, j] == 0, then sum_of_users_at_worker >= 2
    #        assignmnet_model.add_constraint(x[i,j] * (u.budget-1)>=0)
   
    
    """"""
    #y = {j: assignmnet_model.binary_var(name=f'y_{j}') for j,_ in enumerate(workers)}

    #for j,_ in enumerate(workers):
    #    sum_of_users_at_worker = assignmnet_model.sum(x[i, j] for i in range(users_shape))
        # Constraint to ensure each worker has at least 2 users assigned if y[j] = 1
    #    assignmnet_model.add_constraint(sum_of_users_at_worker >= 2 * y[j])
        # Constraint to set x[i, j] to 0 for all i if y[j] = 0
        #for i in range(users_shape):
        #    assignmnet_model.add_constraint(x[i, j] <= y[j])

    #for i in range(users_shape):
    #    for j,_ in enumerate(workers):
    #        assignmnet_model.add_constraint(x[i, j] <= y[j])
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
    for j,w in enumerate(workers):
                assignmnet_model.add_constraint(
                            sum(round(next_delay_matrix[i,j],2)*x[i,j] for i,u in enumerate(users_out_of_range))  <= users_out_of_range[0].service.deadline
                            ,
                            ctname = 'deadline'
                )
                
    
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

    #obj_fn = sum(sum([x[ia,j]*x[ib,j]*(users_out_of_range[ia].get_utility_user_user(users_out_of_range[ib])-(round(next_delay_matrix[ia,j],2)/10)) for ib in range(users_shape)]) for ia in range(users_shape) for j in range(workers_shape))
    obj_fn = sum(sum([x[ia,j]*x[ib,j]*(users_out_of_range[ia].get_utility_user_user(users_out_of_range[ib])) for ib in range(users_shape)]) for ia in range(users_shape) for j in range(workers_shape))

    assignmnet_model.set_objective('max',obj_fn)

    solution = assignmnet_model.solve()
    print(solution)
    for i in range(users_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i,j)].solution_value
    
    for i in range(users_shape):
        try:
            selected_workers[i] = np.where(result[i]==1)[0][0]
        except: #if not found #TODO we can find a better condition
            selected_workers[i] = -1

    ###import pickle 
    ###utility_matrix = []
    ###for a,_ in enumerate(users_out_of_range):
    ###    inner_list = []
    ###    for b,_ in enumerate(users_out_of_range):
    ###        inner_list.append( users_out_of_range[a].get_utility_user_user(users_out_of_range[b]) )
    ###    utility_matrix.append(inner_list )
###
    ###with open("input_"+str(sim.simulation_sec)+".pkl","wb") as fp:
    ###    pickle.dump({
    ###                    "users_len":len(users_out_of_range),
    ###                    "workers_len":len(workers),
    ###                    "utility_matrix":utility_matrix,
    ###                    "next_delay_matrix":next_delay_matrix,
    ###                    "deadline":users_out_of_range[0].service.deadline,
    ###                    "selected_workers":selected_workers,
    ###                    "solution_cplex":solution
    ###                }, fp, protocol=pickle.HIGHEST_PROTOCOL)
    return selected_workers,solution.objective_value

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
    users_with_no_worker_percentage = -1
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
                    u.required_offloading +=1
                    if sim.limit_50percent:
                        if u.budget <= u.init_budget/2:
                            pass
                        else:
                            users_out_of_range.append(u)
                            need_to_optimize = True
                    elif sim.limit_10percent:
                        if u.budget <= u.init_budget*0.75:
                            pass
                        else:
                            users_out_of_range.append(u)
                            need_to_optimize = True
                    elif sim.random_scheule_budget:
                        drop_probability = budget.calculate_drop_probability(u.budget)
                        if budget.drop_decision(drop_probability):
                            pass
                        else:
                            users_out_of_range.append(u)
                            need_to_optimize = True
                    else:
                        users_out_of_range.append(u)
                        need_to_optimize = True

    #if len(users_out_of_range) > 0:
    #    import matplotlib.pyplot as plt
    #    import matplotlib.cm as cm
    #    colors = cm.rainbow(np.linspace(0, 1, len(workers)+1))
    #    fig, ax = plt.subplots()
    #    plt.rcParams.update({'font.size': 22})
    #    for u in users_out_of_range:
    #        ax.scatter(u.x,u.y,color="red")
    #    for u in users:
    #        if u not in users_out_of_range:
    #            ax.scatter(u.x,u.y,color="blue")
#
    #    coord = [[487,505] ,[487,532] ,[500,532] ,[500,505], [487,505]]
    #    coord.append(coord[0]) #repeat the first point to create a 'closed loop'
    #    xs, ys = zip(*coord) #create lists of x and y values
    #    plt.plot(xs,ys,color="green") 
#
    #    coord = [[500,477], [500,504], [513,504], [513,477], [500,477] ]
    #    coord.append(coord[0]) #repeat the first point to create a 'closed loop'
    #    xs, ys = zip(*coord) #create lists of x and y values
    #    plt.plot(xs,ys,color="orange") 
    #    plt.show()

    obj_value = -1
    if need_to_optimize :
        print("len_users: " + str(len(users_out_of_range)))
        total_delay,next_delay_matrix,dec_percentage = diff_delay(users_out_of_range,workers)
        selected_workers,obj_value = optimization_problem(users_out_of_range,workers,total_delay,next_delay_matrix,dec_percentage,first_offlading_done,sim)
        
        for i,u in enumerate(users_out_of_range):
            



            if u.budget >0:
                pass
            else:
                selected_workers[i] = -1
            selected_workers_dict[u] = selected_workers[i]
            if selected_workers[i] != -1:
                selected_workers_dist_dict[u] = delays.dist_between_2_devices(u,workers[selected_workers[i]]) 
                u.budget -=1
            else:
                selected_workers_dist_dict[u] = -1
        for u in users:
             if u not in users_out_of_range:
                  selected_workers_dict[u] = -1
                  selected_workers_dist_dict[u] = -1
        
        #len(users_out_of_range) = len(list(selected_workers))
        users_with_no_worker_percentage = (list(selected_workers).count(-1) / len(list(selected_workers))) *100
        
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
        print(selected_workers)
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
    return selected_workers_dict,None, users_with_no_worker_percentage,obj_value
