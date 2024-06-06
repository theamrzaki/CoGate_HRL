import numpy as np
from docplex.cp.model import CpoModel
from docplex.mp.model import Model
import time

def calculate_aggregation_delay(total_aggregated_users, cpu_requirements, cpu_capacity, scale_factor):
    # Convert CPU capacity from GHz to cycles per second
    cpu_capacity_cycles = cpu_capacity * 1e9  # GHz to cycles per second

    # Calculate aggregation delay based on total aggregated users, CPU requirements, CPU capacity, and scale factor
    aggregation_delay = ((cpu_requirements * scale_factor)/ cpu_capacity_cycles) * total_aggregated_users 

    return aggregation_delay

def optimization_problem(users_out_of_range,workers,utility,next_delay_matrix):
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



    #--------y_constraint-----------#
    """
    y_01 --> at least one user at worker 0 
             at least one user at worker 1
    """
    assignmnet_model.add_constraints(sum(x[a, i] for a in range(users_shape)) >= z[a, i, j] for a in range(users_shape) for i in range(workers_shape) for j in range(workers_shape))
    assignmnet_model.add_constraints(sum(x[a, j] for a in range(users_shape)) >= z[a, i, j] for a in range(users_shape) for i in range(workers_shape) for j in range(workers_shape))

    ##-----deadline constraint-----------------#
    #for j,w in enumerate(workers):
    #        assignmnet_model.add_constraint(
    #                    sum((next_delay_matrix[i,j])*x[i,j] for i,u in enumerate(users_out_of_range))  <= 0.5
    #                    ,
    #                    ctname = 'deadline'
    #        )
       
    #for j,w in enumerate(workers):
    #    assignmnet_model.add_constraint(
    #        sum(next_delay_matrix[a,i]*z[a,i,i] + aggregation_delay[i][j]*z[a,i,j] for i,u in enumerate(workers) for a in range(users_shape))  <= 0.5
    #        ,
    #        ctname = 'deadline'
    #    )
    # Calculate the total number of aggregated users for each worker pair
    total_aggregated_users = [[sum(z[a, i, j] for a in range(users_shape)) for j in range(workers_shape)] for i in range(workers_shape)]

    # Example usage:
    cpu_requirements = 4e8  # CPU requirements of each user in cycles
    cpu_capacities = [2.0, 5.0, 5.5,2.0]  # Example CPU capacities for each worker in GHz
    scale_factor = 1  # Example scale factor

    # Calculate aggregation delays for each worker pair
    aggregation_delays = [[calculate_aggregation_delay(total_aggregated_users[i][j], cpu_requirements, cpu_capacities[i], scale_factor) for j in range(workers_shape)] for i in range(workers_shape)]

    # Add constraints using pre-calculated aggregation delays
    #for a in range(users_shape):
    #    for j in range(workers_shape):
    #        total_next_delay = sum(next_delay_matrix[a, i] * z[a, i, i] for i in range(workers_shape))
    #        # Adjust the constraint based on the pre-calculated aggregation delay
    #        assignmnet_model.add_constraint(total_next_delay + aggregation_delays[j][j] <= 0.3, ctname='deadline')
    #    # Add constraints using pre-calculated aggregation delays
    deadline = 0.5  # Example deadline

    for a in range(users_shape):
        max_worker_delay = assignmnet_model.continuous_var(name="max_worker_delay_{}".format(a))

        # Ensure max_worker_delay is at least the max of next_delay_matrix for assigned workers
        for i in range(workers_shape):
            assignmnet_model.add_constraint(max_worker_delay >=  sum(next_delay_matrix[a, i] *z[a, i, j] for j in range(workers_shape)))

        # Ensure max_worker_delay does not exceed the deadline, adjusted for aggregation delays
        for i in range(workers_shape):
            for j in range(workers_shape):
                assignmnet_model.add_constraint(max_worker_delay + aggregation_delays[i][j] <= deadline, ctname='deadline_{}_{}'.format(a, i, j))

    #-----------z-constraint-----------------------#
    for a,_ in enumerate(users_out_of_range):
        for i,_ in enumerate(workers):
            for j,_ in enumerate(workers):
                assignmnet_model.add_constraint(z[a,i,j] <= y[i,j] * x[a,i])
                assignmnet_model.add_constraint(z[a,i,j] >= y[i,j]+x[a,i]-1)

    obj_fn = 0
    #for a in range(users_shape):
    #    for i in range(workers):
    #        sum_for_i = sum(z[a,i,i]*x[b,i]*round(utility[a][b]) for b in range(users_shape) if b!=a ) 
    #        sum_for_j = sum(z[a,i,j]*x[b,j]*round(utility[a][b]) for b in range(users_shape) if b!=a   for j in range(workers) if i!=j) 
    #        obj_fn +=  sum_for_i + sum_for_j
    obj_fn = sum(
        sum(z[a, i, i] * x[b, i] * (utility[a][b]) for b in range(users_shape) if b != a)
        + sum(z[a, i, j] * x[b, j] * (utility[a][b]) for b in range(users_shape) if b != a for j in range(workers_shape) if i != j)
        for a in range(users_shape) for i in range(workers_shape)
    )

    assignmnet_model.set_objective('max',obj_fn)

    solution = assignmnet_model.solve(log_output=True)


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



# Parameters
u = 10 # Number of users
w = 4   # Number of workers

# Sample utility function q
utility = np.random.rand(u,u)
next_delay_matrix = np.random.rand(u,w)* (0.3 - 0.1) + 0.1


# Initialize variables
users_out_of_range = [-1]*u
workers = [-1]*w
start_time = time.time()
selected_workers,selected_peers = optimization_problem(users_out_of_range,workers,utility,next_delay_matrix)
end_time = time.time()