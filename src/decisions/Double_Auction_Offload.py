import numpy as np
from docplex.mp.model import Model
from typing import List

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters,budget


def calculate_satisfaction_ratios(users: List['user'], workers: List['worker'], x,evaluation=False):
    """Calculate utilities with per-user normalized shared interest and cost"""
    max_possible_cost = max(workers[j].bid for j in range(len(workers))) # Max if all users pay max price
    max_worker_bid = max(w.bid for w in workers) if workers else 1
    max_user_payment = max(u.pay for u in users) *len(users)*max_worker_bid
    user_details = {}
    user_satisfaction = 0.0
    for i, u in enumerate(users):
        # Max possible shared interest for this user
        max_shared_interest_i = sum(
            u.get_utility_user_user(users[k])
            for k in range(len(users)) if i != k
        )
        
        # Actual shared interest
        shared_interest_i = sum(
            x[i, j] * x[k, j] * u.get_utility_user_user(users[k])
            for j in range(len(workers))
            for k in range(len(users)) if i != k
        )
        NSI_i = shared_interest_i / max_shared_interest_i if max_shared_interest_i > 0 else 0

        # Normalized cost term (0-1 range)
        #cost = sum(x[i, j] * workers[j].bid for j in range(len(workers)))
        payment = sum(x[i, j] * u.pay * workers[j].bid for j in range(len(workers)))
        norm_paymen = payment/max_user_payment
        #norm_cost = cost / max_possible_cost 
        user_details[i] = {"NSI":NSI_i,"cost":norm_paymen,"user_sat":(NSI_i - norm_paymen)}
        # Per-user satisfaction
        user_satisfaction += NSI_i - norm_paymen
    if evaluation:
        num_users_offloaded = sum(
            any(x[i, j] == 1 for j in range(len(workers)))
            for i in range(len(users))
        )
        ### as i am more intersted in serving all users
        positive_sat = 0
        for ud in user_details.values():
            if ud["user_sat"]>0:
                positive_sat+=1
        user_satisfaction= positive_sat/ num_users_offloaded if num_users_offloaded>0 else 0

    # Linear worker satisfaction calculation
    worker_satisfaction = 0.0
    worker_satisfaction_list = []
    

    if evaluation:
        num_users_offloaded = sum(
            any(x[i, j] == 1 for j in range(len(workers)))
            for i in range(len(users))
        )
        max_user_payment = max(u.pay for u in users) *num_users_offloaded*max_worker_bid
    for j, w in enumerate(workers):
        # Linear terms only
        payment = sum(x[i, j] * users[i].pay * w.bid for i in range(len(users)))
        cost = sum(x[i, j] * w.bid for i in range(len(users)))
        
        # Linear satisfaction metric (payment - cost) normalized by max possible
        worker_sat_j = (payment - cost) / (max_user_payment - max_worker_bid)
        
        worker_satisfaction += worker_sat_j
        worker_satisfaction_list.append(worker_sat_j)
    
    # Normalize by number of workers if needed
    #if len(workers) > 0:
    if evaluation:
        worker_satisfaction = sorters.get_avg_with_no_zero(worker_satisfaction_list)
    #worker_satisfaction= worker_satisfaction/ worker_with_max_bid
    return user_satisfaction, worker_satisfaction,worker_satisfaction_list


def calculate_satisfaction_ratios_opti(users: List['user'], workers: List['worker'], x,evaluation=False):
    """Calculate utilities with per-user normalized shared interest and cost"""
    max_possible_cost = max(workers[j].bid for j in range(len(workers))) # Max if all users pay max price
    max_worker_bid = max(w.bid for w in workers) if workers else 1
    max_user_payment = max(u.pay for u in users) *len(users)*max_worker_bid
    user_details = {}
    user_satisfaction = 0.0
    for i, u in enumerate(users):
        # Max possible shared interest for this user
        max_shared_interest_i = sum(
            u.get_utility_user_user(users[k])
            for k in range(len(users)) if i != k
        )
        
        # Actual shared interest
        shared_interest_i = sum(
            x[i, j] * x[k, j] * u.get_utility_user_user(users[k])
            for j in range(len(workers))
            for k in range(len(users)) if i != k
        )
        NSI_i = shared_interest_i #/ max_shared_interest_i if max_shared_interest_i > 0 else 0

        # Normalized cost term (0-1 range)
        #cost = sum(x[i, j] * workers[j].bid for j in range(len(workers)))
        payment = sum(x[i, j] * u.pay * workers[j].bid for j in range(len(workers)))
        norm_paymen = payment/max_user_payment
        #norm_cost = cost / max_possible_cost 
        user_details[i] = {"NSI":NSI_i,"cost":norm_paymen,"user_sat":(NSI_i - norm_paymen)}
        # Per-user satisfaction
        user_satisfaction += NSI_i ####- norm_paymen

    # Linear worker satisfaction calculation
    worker_satisfaction = 0.0
    worker_satisfaction_list = []
    
    for j, w in enumerate(workers):
        # Linear terms only
        payment = sum(x[i, j] * users[i].pay * w.bid for i in range(len(users)))
        cost = sum(x[i, j] * w.bid for i in range(len(users)))
        
        # Linear satisfaction metric (payment - cost) normalized by max possible
        worker_sat_j = (- cost) #/ (max_worker_bid)
        
        worker_satisfaction += worker_sat_j
        worker_satisfaction_list.append(worker_sat_j)
    
    # Normalize by number of workers if needed
    #if len(workers) > 0:
    if evaluation:
        worker_satisfaction = sorters.get_avg_with_no_zero(worker_satisfaction_list)
    #worker_satisfaction= worker_satisfaction/ worker_with_max_bid
    return user_satisfaction, worker_satisfaction,worker_satisfaction_list



def optimization_problem(users_out_of_range, workers, total_delay, next_delay_matrix, dec_percentage, sim):
    assignmnet_model = Model('DoubleAuctionAssignment')

    users_shape = total_delay.shape[0]
    workers_shape = total_delay.shape[1]

    x = assignmnet_model.binary_var_matrix(users_shape, workers_shape, name="x")

    result = np.full(shape=(users_shape, workers_shape), fill_value=-1)
    selected_workers = np.full(shape=(users_shape), fill_value=-1)
    selected_workers = selected_workers.astype(int)

    # Constraints: Service at one node
    assignmnet_model.add_constraints(
        (assignmnet_model.sum(x[i, j] for j in range(workers_shape)) <= 1 for i in range(users_shape)),
        names='service_at_one_node')

    # Constraints: Perception constraint
    for i, user in enumerate(users_out_of_range):
        for j, worker in enumerate(workers):
            sum_of_users_at_worker = assignmnet_model.sum(x[i_prime, j] for i_prime in range(users_shape))
            assignmnet_model.add_constraint(sum_of_users_at_worker + (1 - x[i, j]) * 4 >= 2)

    # Constraints: Deadline
    for j, worker in enumerate(workers):
        assignmnet_model.add_constraint(
            assignmnet_model.sum(next_delay_matrix[i, j] * x[i, j] for i, user in enumerate(users_out_of_range)) <= users_out_of_range[0].service.deadline,
            ctname='deadline')
    # Objective: Maximize combined satisfactions
    user_sat,worker_sat, worker_sat_list = calculate_satisfaction_ratios_opti(users_out_of_range, workers, x)
    #for j in range(len(workers)):
    #    assignmnet_model.add_constraint(worker_sat_list[j] >= 0)

    assignmnet_model.set_objective('max', user_sat +worker_sat )

    solution = assignmnet_model.solve()
    
    print(solution)
    for i in range(users_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i, j)].solution_value

    user_sat, worker_sat, _ = calculate_satisfaction_ratios(users_out_of_range, workers, result,evaluation=True)

    for i in range(users_shape):
        try:
            selected_workers[i] = np.where(result[i] == 1)[0][0]
        except:  # if not found
            selected_workers[i] = -1

    return selected_workers, solution.objective_value, user_sat, worker_sat,result

def diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]
    next_delay_matrix = [ [0.0]*len(workers) for i in users]
    dec_percentage = [ [0.0]*len(workers) for i in users]
    for i,u in enumerate(users):
        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            trans_delay = delays.transmission_delay(u)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = trans_delay+ cpu_delay
            next_delay_matrix[i][j] = next_delay
    return np.array(total_delay), np.array(next_delay_matrix),np.array(dec_percentage)

def solve(users:list[user],workers:list[worker],sim):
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
        selected_workers,obj_value, user_sat, worker_sat,result = optimization_problem(users_out_of_range,workers,total_delay,next_delay_matrix,dec_percentage,sim)
        
        for i,u in enumerate(users_out_of_range):
            



            #if u.budget >0:
            #    pass
            #else:
            #    selected_workers[i] = -1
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
    return selected_workers_dict,None, users_with_no_worker_percentage, user_sat, worker_sat, result
