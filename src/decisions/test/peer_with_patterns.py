from math import floor
import numpy as np
from docplex.cp.model import CpoModel
from docplex.mp.model import Model

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters


def optimization_problem__(users_out_of_range:list[user],workers:list[worker],total_delay,next_delay_matrix,dec_percentage,first_offlading_done,sim,peer_limit=1):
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
    selected_peers = []

    #--------service_at_one_node--------------#
    assignmnet_model.add_constraints((sum(x[a,i] for i in range(workers_shape)) <= 1
                                    for a in range(users_shape)),
                                    names = 'service_at_one_node')
    
    ####--------one_peer_no_loops--------------#
    #assignmnet_model.add_constraints((sum(y[i,j] for j in range(workers_shape)) <= peer_limit
    #                                for i in range(workers_shape)),
    #                                names = 'one_peer_no_loops')
    
    #--------current-worker-utilized-->y=1------#
    """
    when current worker utilized --> yii = 0

    yii sum_at_i(x) = sum_at_i(x)
    for all workers
    """
    for i,_ in enumerate(workers):
        sum_of_users_at_worker_i = sum(x[a,i] for a in range(users_shape)) 
        assignmnet_model.add_constraint(
                (y[i,i] * sum_of_users_at_worker_i)  >=sum_of_users_at_worker_i
            )



    #--------no-loops------#
    ##y[0,1] = 1 or y[1,0] = 1 both
    #for i,_ in enumerate(workers):
    #     for j,_ in enumerate(workers):
    #        if i!=j:
    #            assignmnet_model.add_constraint(
    #                y[i,j]     == y[j,i]
    #            )


    #--------y_constraint-----------#
    """
    y_01 --> at least one user at worker 0 
             at least one user at worker 1
    """
    for i,_ in enumerate(workers):
        for j,_ in enumerate(workers):
            #users found at source
            sum_of_users_at_worker_i = sum(x[a,i] for a in range(users_shape)) 
            assignmnet_model.add_constraint(
                    (y[i,j] * sum_of_users_at_worker_i)  + (1-(y[i,j] ))*2  >=2
                )
            #users found at sink
            sum_of_users_at_worker_j = sum(x[a,j] for a in range(users_shape)) 
            assignmnet_model.add_constraint(
                    (y[i,j] * sum_of_users_at_worker_j)  + (1-(y[i,j] ))*2  >=2 
                )


    ##-----deadline constraint-----------------#                
    #for j,w in enumerate(workers):
    #        assignmnet_model.add_constraint(
    #                    sum((next_delay_matrix[i,j])*x[i,j] for i,u in enumerate(users_out_of_range))  <= users_out_of_range[0].service.deadline
    #                    ,
    #                    ctname = 'deadline'
    #        )
    for j,w in enumerate(workers):
        assignmnet_model.add_constraint(
                        sum(round(next_delay_matrix[i,j])*x[i,j] for i,u in enumerate(users_out_of_range))  <= users_out_of_range[0].service.deadline
                        ,
                        ctname = 'deadline'
            )
                #assignmnet_model.add_constraint(
                #                           sum_of_users_at_worker_j 
                #                <= users_out_of_range[0].service.deadline
                #            ,
                #            ctname = 'deadline'
                #)
    #-----------z-constraint-----------------------#
    for a,_ in enumerate(users_out_of_range):
        for i,_ in enumerate(workers):
            for j,_ in enumerate(workers):
                assignmnet_model.add_constraint(z[a,i,j] <= y[i,j])
                assignmnet_model.add_constraint(z[a,i,j] <= x[a,i])
                assignmnet_model.add_constraint(z[a,i,j] >= y[i,j]+x[a,i]-1)

    obj_fn = 0
    for a in range(users_shape):
        for i,_ in enumerate(workers):
            sum_for_i = sum(z[a,i,i]*x[b,i]*round(users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b!=a ) 
            sum_for_j = sum(z[a,i,j]*x[b,j]*round(users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b!=a   for j,_ in enumerate(workers) if i!=j) 
            obj_fn +=  sum_for_i + sum_for_j
    #obj_fn += 500 * sum(y[i,j] for i in range(workers_shape) for j in range(workers_shape))
    
    #smaller the better --> 
    """
        Latency-Aware Task Peer Ofﬂoading on Overloaded
        Server in Multi-Access Edge Computing System
        Interconnected by Metro Optical Networks
            Eq-34
    """
    load_balancing_index = 0 
    for i,_ in enumerate(workers):
        total_workload = sum(
                                sum(x[a,ww] for a in range(users_shape)) 
                            for ww in range(workers_shape))
        sum_of_users_at_worker_i = sum(x[a,i] for a in range(users_shape)) 
        load_balancing_index +=  (sum_of_users_at_worker_i - total_workload/(workers_shape+1))**2
    load_balancing_index = load_balancing_index/(workers_shape+1)


    obj_fn -=  10 * load_balancing_index
    
    assignmnet_model.set_objective('max',obj_fn)

    ####assignmnet_model.set_time_limit(10)
    output = assignmnet_model.export_as_lp_string()
    f = open("demofile2.txt", "w")
    f.write(output)
    f.close()

    import pickle 
    utility_matrix = []
    for a,_ in enumerate(users_out_of_range):
        inner_list = []
        for b,_ in enumerate(users_out_of_range):
            inner_list.append( users_out_of_range[a].get_utility_user_user(users_out_of_range[b]) )
        utility_matrix.append(inner_list )    
    
    #print("input_"+str(sim.simulation_sec)+".pkl")
    #with open("input_"+str(sim.simulation_sec)+".pkl","wb") as fp:
    #    pickle.dump({
    #                    "users_len":len(users_out_of_range),
    #                    "workers_len":len(workers),
    #                    "utility_matrix":utility_matrix,
    #                    "next_delay_matrix":next_delay_matrix,
    #                    "deadline":users_out_of_range[0].service.deadline,
    #                    "selected_workers":None,
    #                    "selected_peers":None,
    #                    "solution_cplex":None
    #                }, fp, protocol=pickle.HIGHEST_PROTOCOL)
    solution = assignmnet_model.solve()
    ##print(solution)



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
        if np.where(result_peer[j]==1)[0].size == 0:
            selected_peers.append(-1)
        else:
            selected_peers.append(list(np.where(result_peer[j]==1)[0]))
    print(selected_peers)


    return selected_workers,selected_peers


def optimization_problem(users_out_of_range,workers,next_delay_matrix,agg_delay,cpu_capacities,bids):
    assignmnet_model = Model('Assignment')

    users_shape   = len(users_out_of_range)
    workers_shape = len(workers)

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
    
    ###z_p = assignmnet_model.binary_var_list(12, name="z_p")
    # Assuming patterns is a list of 12 matrices, each matrix being workers_shape x workers_shape
    patterns = [
        np.array([[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]),  # Zero pattern
        np.array([[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]),  # Combo: ('w1', 'w2')
        np.array([[1, 0, 1, 0], [0, 0, 0, 0], [1, 0, 1, 0], [0, 0, 0, 0]]),  # Combo: ('w1', 'w3')
        np.array([[1, 0, 0, 1], [0, 0, 0, 0], [0, 0, 0, 0], [1, 0, 0, 1]]),  # Combo: ('w1', 'w4')
        np.array([[0, 0, 0, 0], [0, 1, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0]]),  # Combo: ('w2', 'w3')
        np.array([[0, 0, 0, 0], [0, 1, 0, 1], [0, 0, 0, 0], [0, 1, 0, 1]]),  # Combo: ('w2', 'w4')
        np.array([[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 1, 1], [0, 0, 1, 1]]),  # Combo: ('w3', 'w4')
        np.array([[1, 1, 1, 0], [1, 1, 1, 0], [1, 1, 1, 0], [0, 0, 0, 0]]),  # Combo: ('w1', 'w2', 'w3')
        np.array([[1, 1, 0, 1], [1, 1, 0, 1], [0, 0, 0, 0], [1, 1, 0, 1]]),  # Combo: ('w1', 'w2', 'w4')
        np.array([[1, 0, 1, 1], [0, 0, 0, 0], [1, 0, 1, 1], [1, 0, 1, 1]]),  # Combo: ('w1', 'w3', 'w4')
        np.array([[0, 0, 0, 0], [0, 1, 1, 1], [0, 1, 1, 1], [0, 1, 1, 1]]),  # Combo: ('w2', 'w3', 'w4')
        np.array([[1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1]])   # Combo: ('w1', 'w2', 'w3', 'w4')
    ]

    # Constraint to ensure exactly one pattern is selected
    ###assignmnet_model.add_constraint(sum(z_p[p] for p in range(12)) == 1)


    result      = np.full(shape=(users_shape  ,workers_shape),fill_value=-1)
    result_peer = np.full(shape=(workers_shape,workers_shape),fill_value=-1)
    result_z    = np.full(shape=(users_shape,workers_shape,workers_shape),fill_value=-1)

    selected_workers = np.full(shape=(users_shape),fill_value=-1)
    selected_workers = selected_workers.astype(int)
    selected_peers = []

    #--------service_at_one_node--------------#
    #assignmnet_model.add_constraints((sum(x[a,i] for i in range(workers_shape)) <= 1
    #                                for a in range(users_shape)),
    #                                names = 'service_at_one_node')
    for a in range(users_shape):
        assignmnet_model.add_constraint(sum(x[a,i] for i in range(workers_shape)) <= 1)

    #--------current-worker-utilized-->y=1------#
    """
    when current worker utilized --> yii = 0

    yii sum_at_i(x) = sum_at_i(x)
    for all workers
    """
    for i, u in enumerate(users_out_of_range):
        for j, w in enumerate(workers):
            sum_of_users_at_worker = sum(x[i_prime, j] for i_prime in range(users_shape)) 
            # Add constraint to ensure if x[i, j] == 0, then sum_of_users_at_worker >= 2
            assignmnet_model.add_constraint(sum_of_users_at_worker + (1 - x[i, j]) * 2 * 2 >= 2)
    #for i, u in enumerate(users_out_of_range):
    #    for j, w in enumerate(workers):
    #        sum_of_users_at_worker = sum(x[i_prime, j] for i_prime in range(users_shape)) 
    #        # Add constraint to ensure if x[i, j] == 0, then sum_of_users_at_worker >= 2
    #        assignmnet_model.add_constraint(sum_of_users_at_worker + (1 - x[i, j]) * 2 * 2 >= 2)


    #--------y_constraint-----------#
    """
    y_01 --> at least one user at worker 0 
             at least one user at worker 1
    """
    #assignmnet_model.add_constraints(sum(x[a, i] for a in range(users_shape)) >= y[i, i] for i in range(workers_shape))
    for i in range(workers_shape):
        assignmnet_model.add_constraint(y[i, i] == (sum(x[a, i] for a in range(users_shape)) >= 1))
    #assignmnet_model.add_constraints(sum(x[a, j] for a in range(users_shape)) >= y[i, j] for i in range(workers_shape) for j in range(workers_shape))

    ##-----deadline constraint-----------------#
    # Calculate the total number of aggregated users for each worker pair
    deadline = 500
    for j, w in enumerate(workers):
        assignmnet_model.add_constraint(
            sum(round(next_delay_matrix[i, j],2) * x[i, j] for i in range(len(users_out_of_range))) +
            sum(y[j,k] * agg_delay[j] for k in range(len(workers)) if j!=k ) <= users_out_of_range[0].service.deadline,
            ctname=f'deadline_{j}'
        )
          


    # Symmetry constraint: y[i, j] == y[j, i] for all i, j
    for i in range(len(workers)):
        for j in range(len(workers)):
            if i != j:
                assignmnet_model.add_constraint(y[i, j] == y[j, i])

    # Transitivity constraint
    for i in range(len(workers)):
        for j in range(len(workers)):
            for k in range(len(workers)):
                        assignmnet_model.add_constraint(y[i, j] + y[j, k] <= 1 + y[i, k])

    # Constraints to match y matrix with the selected pattern
    #for i in range(workers_shape):
    #    for j in range(workers_shape):
    #        assignmnet_model.add_constraint(
    #            y[i, j] == sum(z_p[p] * patterns[p][i, j] for p in range(12))
    #        )
            

    #-----------z-constraint-----------------------#
    for a,_ in enumerate(users_out_of_range):
        for i,_ in enumerate(workers):
            for j,_ in enumerate(workers):
                assignmnet_model.add_constraint(z[a,i,j] <= y[i,j] * x[a,i])
                assignmnet_model.add_constraint(z[a,i,j] >= y[i,j]+x[a,i]-1)

    obj_fn = 0
    #for a in range(users_shape):
    #    for i in range(workers):
    #        sum_for_i = sum(z[a,i,i]*x[b,i]*round(users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b!=a ) 
    #        sum_for_j = sum(z[a,i,j]*x[b,j]*round(users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b!=a   for j in range(workers) if i!=j) 
    #        obj_fn +=  sum_for_i + sum_for_j
  #obj_fn = sum(
  #      sum(z[a, i, i] * x[b, i] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b != a)
  #    + sum(z[a, i, j] * x[b, j] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b != a for j in range(workers_shape) if i != j)
  #    for a in range(users_shape) for i in range(workers_shape)
  # ) -  (
  #              sum(z[a, i, i] * bids[i] for a in range(users_shape) for i in range(workers_shape))
  #            + sum(z[a, i, j] * bids[j] for a in range(users_shape) for i in range(workers_shape) for j in range(workers_shape) if i != j)
  # )
    
    """obj_fn = sum(
          sum(z[a, i, i] * x[b, i] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b != a)
        + sum(z[a, i, j] * x[b, j] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b != a for j in range(workers_shape) if i != j)
        for a in range(users_shape) for i in range(workers_shape)
     ) +  (
                  sum(y[i, j]  for i in range(workers_shape) for j in range(workers_shape) )
     )"""
    
    obj_fn = sum(
          sum(z[a, i, i] * x[b, i] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b != a)
        + sum(z[a, i, j] * x[b, j] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b != a for j in range(workers_shape) if i != j)
        for a in range(users_shape) for i in range(workers_shape)
     ) #- (
        #    sum(z[a, i, j] * bids[j] for a in range(users_shape) for i in range(workers_shape) for j in range(workers_shape) )
     #)
    
          # Create an instance of the ProgressListener
    assignmnet_model.set_objective('max',obj_fn)

    solution = assignmnet_model.solve(log_output=True)#, lex_mipgaps=[0.1])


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
        if np.where(result_peer[j]==1)[0].size == 0:
            selected_peers.append(-1)
        else:
            selected_peers.append(list(np.where(result_peer[j]==1)[0]))
    
    print("result",result)
    print("result_peer",result_peer)
    print("selected_peers",selected_peers)
    return selected_workers,selected_peers

from docplex.mp.model import Model
import numpy as np

def optimization_problem97898(users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids):
    # Create a model
    assignment_model = Model('Assignment')

    users_shape = len(users_out_of_range)
    workers_shape = len(workers)

    # Decision variables
    x = assignment_model.binary_var_matrix(users_shape, workers_shape, name="x")
    y = assignment_model.binary_var_matrix(workers_shape, workers_shape, name="y")
    z = assignment_model.binary_var_cube(users_shape, workers_shape, workers_shape, name="z")

    # Constraints

    # Ensure each user is assigned to exactly one worker
    assignment_model.add_constraints(sum(x[a, i] for i in range(workers_shape)) <= 1 for a in range(users_shape))

    # Symmetry constraint for y: y[i, j] == y[j, i]
    for i in range(workers_shape):
        for j in range(workers_shape):
            if i != j:
                assignment_model.add_constraint(y[i, j] == y[j, i])

    # Transitivity constraint for y
    for i in range(workers_shape):
        for j in range(workers_shape):
            for k in range(workers_shape):
                if i != j and i != k and j != k:
                    assignment_model.add_constraint(y[i, j] + y[i, k] <= y[j, k] + 1)
                    assignment_model.add_constraint(y[i, j] + y[j, k] <= y[i, k] + 1)
                    assignment_model.add_constraint(y[i, k] + y[j, k] <= y[i, j] + 1)

    # Deadline constraint
    deadline = 500
    for j in range(workers_shape):
        assignment_model.add_constraint(
            sum(round(next_delay_matrix[i, j], 2) * x[i, j] for i in range(users_shape)) +
            sum(y[j, k] * agg_delay[k] for k in range(workers_shape) if j != k) <= deadline,
            ctname=f'deadline_{j}'
        )

    # z constraints
    for a in range(users_shape):
        for i in range(workers_shape):
            for j in range(workers_shape):
                assignment_model.add_constraint(z[a, i, j] <= y[i, j] * x[a, i])
                assignment_model.add_constraint(z[a, i, j] >= y[i, j] + x[a, i] - 1)

    # Objective function
    print("normmall")
    obj_fn = sum(
        z[a, i, i] * x[b, i] * users_out_of_range[a].get_utility_user_user(users_out_of_range[b]) for a in range(users_shape) for i in range(workers_shape) for b in range(users_shape) if b != a
    ) + sum(
        z[a, i, j] * x[b, j] * users_out_of_range[a].get_utility_user_user(users_out_of_range[b]) for a in range(users_shape) for i in range(workers_shape) for j in range(workers_shape) if i != j for b in range(users_shape) if b != a
    )# - sum(
     #   y[i, j] * x[a, j] * bids[j] for a in range(users_shape) for i in range(workers_shape) for j in range(workers_shape)
    #)

    assignment_model.maximize(obj_fn)

    # Solve the model
    solution = assignment_model.solve(log_output=True)

    # Extract and print solution
    selected_workers = [-1] * users_shape
    selected_peers = []

    if solution:
        for a in range(users_shape):
            for i in range(workers_shape):
                if assignment_model.solution.get_value(x[a, i]) > 0.5:
                    selected_workers[a] = i
                    break

        for j in range(workers_shape):
            peers = []
            for k in range(workers_shape):
                if assignment_model.solution.get_value(y[j, k]) > 0.5:
                    peers.append(k)
            selected_peers.append(peers)

    print("Selected workers:", selected_workers)
    print("Selected peers:", selected_peers)

    return selected_workers, selected_peers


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


def agg_delay_compute(agg_latency, workers:list[worker]):
    agg_delay =  [0.0]*len(workers)
    for i,w1 in enumerate(workers):
        agg_delay[i] = delays.computation_delay_aggregation(agg_latency,w1)
    return agg_delay


def solve(users:list[user],workers:list[worker],first_offlading_done,sim,peer_limit):
    need_to_optimize = False
    selected_workers = []
    selected_peers = []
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
            #if u.state == "bottom" or u.state == "top":
                #out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
                #if out_of_range or sim.association_quality[u.id]<30:
            if u.current_mask != 0:
                #out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
                #if out_of_range or sim.association_quality[u.id]<30:
                    need_to_optimize = True
                    users_out_of_range.append(u)
    
            #for key_u in u.user_user_utility.keys():
            #    need_to_optimize = True
            #    if users[key_u] not in users_out_of_range:
            #        users_out_of_range.append(users[key_u])

    print("------>"+str(len(users_out_of_range)))
    if need_to_optimize :
        total_delay,next_delay_matrix,dec_percentage = diff_delay(users_out_of_range,workers)
        agg_delays = agg_delay_compute(sim.agg_latency,workers)
        cpu_capacities = [w.cpuFreq for w in workers]
        selected_workers,selected_peers = optimization_problem(users_out_of_range,workers,next_delay_matrix,agg_delays,cpu_capacities,sim.bids)
        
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
    return selected_workers_dict,selected_peers,users_with_no_worker_percentage
