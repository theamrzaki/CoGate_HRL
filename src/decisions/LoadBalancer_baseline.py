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
    
    
    result      = np.full(shape=(users_shape  ,workers_shape),fill_value=-1)
    result_peer = np.full(shape=(workers_shape,workers_shape),fill_value=-1)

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

    #-----------Load balancing-----------------------#
    avg_users = users_shape / workers_shape
    tolerance = 1  # Allow for some imbalance

    for i in range(workers_shape):
        assignmnet_model.add_constraint(
            sum(x[a, i] for a in range(users_shape)) <= avg_users + tolerance
        )

    avg_users_per_worker = users_shape / workers_shape
    imbalance_weight = 0.5  # Adjust this to control how strongly you prioritize load balance

    # Objective to maximize cooperation
    cooperation_obj_fn = sum(y[i, j] for i in range(workers_shape) for j in range(workers_shape))

    # Objective to ensure load balance
    #load_balance_obj_fn = sum((sum(x[a, i] for a in range(users_shape)) - avg_users_per_worker) #**2 for i in range(workers_shape))

    ## Combined objective function: maximize cooperation and minimize load imbalance
    #obj_fn = cooperation_obj_fn - imbalance_weight * load_balance_obj_fn

    # Set the objective function to maximize cooperation and balance the load
    assignmnet_model.set_objective('max', cooperation_obj_fn)

    solution = assignmnet_model.solve(log_output=True)#, lex_mipgaps=[0.1])


    for a in range(users_shape):
        for i in range(workers_shape):
            result[a][i] = x[(a,i)].solution_value
    for i in range(workers_shape):
        for j in range(workers_shape):
            result_peer[i][j] = y[(i,j)].solution_value 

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

# Load balancing function
def pen_load_balancing_index(offloading_decisions, nums_workers):
    worker_workloads = [0] * nums_workers
    for decision in offloading_decisions:
        if decision != nums_workers:  # Ignore "no offloading" case
            worker_workloads[decision] += 1
    
    # Calculate max and min workloads for load balancing
    max_workload = max(worker_workloads)
    min_workload = min(worker_workloads)
    
    # Return load balancing index
    return max_workload - min_workload

# Worker class for capacity calculation
class Worker:
    def __init__(self, worker_id, cpuFreq):
        self.worker_id = worker_id
        self.cpuFreq = cpuFreq  # CPU frequency in GHz
    
    def getCapacity(self, deadline):
        # Capacity calculation based on deadline and CPU frequency
        return (((deadline) * converters.Ghz_cyclepersec(self.cpuFreq)) / 3e8)

# Sample converters function for GHz to cycles per second
class converters:
    @staticmethod
    def Ghz_cyclepersec(cpuFreq):
        return cpuFreq * 1e9  # Convert GHz to cycles per second

# Function to offload users to workers (Phase 1) with capacity updates and cooperation constraints
def offload_users_to_workers(users, workers, deadlines):
    nums_workers = len(workers)
    offloading_decisions = []
    user_assignments = [[] for _ in range(nums_workers)]  # Track which users are assigned to which worker
    remaining_capacities = [worker.getCapacity(deadlines[0]) for worker in workers]  # Initialize remaining capacities
    
    for user_idx, deadline in enumerate(deadlines):
        best_worker = None
        best_capacity = float('-inf')

        # Choose worker based on current remaining capacity
        for worker_idx, worker in enumerate(workers):
            # Recalculate capacity based on current remaining capacity
            if remaining_capacities[worker_idx] > best_capacity:
                best_capacity = remaining_capacities[worker_idx]
                best_worker = worker_idx

        # Assign user to the best worker
        offloading_decisions.append(best_worker)
        user_assignments[best_worker].append(user_idx)

        # Update remaining capacity of the chosen worker
        remaining_capacities[best_worker] -= 1  # Adjust this based on your actual capacity consumption logic

    # Ensure at least 2 users offload to the same worker
    worker_user_counts = [len(assignment) for assignment in user_assignments]
    single_user_workers = [idx for idx, count in enumerate(worker_user_counts) if count == 1]

    # If all workers only have one user, force reassignment of one user to ensure cooperation
    if len(single_user_workers) == nums_workers:
        # Pick one user randomly to be reassigned
        reassign_user_idx = single_user_workers.pop()  # Get any worker with only one user
        for worker_idx in range(nums_workers):
            # Find a worker that can accept a reassigned user (i.e., already has a user)
            if len(user_assignments[worker_idx]) > 0:
                # Reassign this user to the found worker
                original_worker = offloading_decisions[reassign_user_idx]
                offloading_decisions[reassign_user_idx] = worker_idx
                user_assignments[original_worker].remove(reassign_user_idx)
                user_assignments[worker_idx].append(reassign_user_idx)
                break

    # Calculate load balancing index to ensure fairness
    load_balance_index = pen_load_balancing_index(offloading_decisions, nums_workers)
    
    return offloading_decisions, load_balance_index, user_assignments


# Function to calculate worker latency (example function)
def get_worker_latency(worker):
    # Define the latency calculation for a worker
    # (This can be based on network delay, processing speed, etc.)
    # For now, assume worker latency is inversely proportional to CPU frequency
    return 1 / worker.cpuFreq  # Example: higher frequency = lower latency

# Function to maximize worker cooperation while minimizing cluster latency
def worker_cooperation(workers, user_assignments, deadline):
    clusters = []
    used_workers = set()  # Track workers that are already part of a cluster
    cooperation_delay = 0.1e8  # The base delay for cooperation

    for i in range(len(workers)):
        if i not in used_workers:
            current_cluster = []
            current_worker_users = user_assignments[i]

            # Only include non-empty workers
            if current_worker_users:
                current_cluster.append(i)
                used_workers.add(i)

                # Initialize cluster latency as the latency of the first worker
                current_cluster_latency = get_worker_latency(workers[i])

                # Try to add more workers to this cluster while respecting the latency constraint
                for j in range(i + 1, len(workers)):
                    if j not in used_workers and user_assignments[j]:  # Skip empty workers
                        worker_latency = get_worker_latency(workers[j])
                        
                        # Calculate the new cluster delay based on the size of the cluster
                        cluster_size = len(current_cluster) + 1
                        # Select the cluster head (worker with the largest CPU)
                        cluster_head_idx = max(current_cluster, key=lambda w: workers[w].cpuFreq)
                        cluster_head_cpu = workers[cluster_head_idx].cpuFreq

                        # Divide the cooperation delay by the cluster head's CPU capacity
                        cluster_delay = cooperation_delay * (cluster_size) / converters.Ghz_cyclepersec(cluster_head_cpu)

                        # Check if adding this worker respects the deadline
                        new_cluster_latency = max(current_cluster_latency, worker_latency)
                        if new_cluster_latency + cluster_delay <= deadline:
                            current_cluster.append(j)
                            used_workers.add(j)
                            current_cluster_latency = new_cluster_latency

            # If no peers were added, include the current worker alone
            if not current_cluster:
                current_cluster.append(i)

            # Add this cluster to the list of clusters, repeating it for each worker in the cluster
            for worker_id in current_cluster:
                clusters.append(current_cluster)

    return clusters



# Main function to combine both modules
def offloading_and_cooperation_pipeline(users, workers, deadlines, max_allowed_latency):
    # Phase 1: Offload users to workers
    offloading_decisions, load_balance_index, user_assignments = offload_users_to_workers(
        users=users,
        workers=workers,
        deadlines=deadlines
    )

    print("Offloading Decisions:", offloading_decisions)
    print("Load Balancing Index:", load_balance_index)
    print("User Assignments to Workers:", user_assignments)

    # Phase 2: Worker cooperation considering latency constraint
    final_clusters = worker_cooperation(
        workers=workers,
        user_assignments=user_assignments,
        deadline=deadlines[0]  # Latency constraint for clusters
    )

    print("Final Worker Clusters:", final_clusters)
    return offloading_decisions, final_clusters

def agg_delay_compute(agg_latency, workers:list[worker]):
    agg_delay =  [0.0]*len(workers)
    for i,w1 in enumerate(workers):
        agg_delay[i] = delays.computation_delay_aggregation(agg_latency,w1)
    return agg_delay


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


def solve(users:list[user],workers:list[worker],sim):
    need_to_optimize = False
    selected_workers = []
    selected_peers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    selected_workers_dist_dict = {}
    users_with_no_worker_percentage = -1
    for u in users:
        if u.current_mask != 0:
                need_to_optimize = True
                users_out_of_range.append(u)

    print("------>"+str(len(users_out_of_range)))
    if need_to_optimize :
        #agg_delays = agg_delay_compute(sim.agg_latency,workers)
        #cpu_capacities = [w.cpuFreq for w in workers]
#
        ## Execute the combined pipeline
        ## Define workers and their CPU frequencies (in GHz)
        #workers = [Worker(w.id, w.cpuFreq) for w in workers]
#
        ## User task deadlines (in seconds)
        #deadlines = [u.service.deadline/1000 for u in users_out_of_range]
#
        ## Maximum allowed latency (as a constraint for clusters)
        #max_allowed_latency = deadlines[0]  # Adjust as per system requirement
        #selected_workers, selected_peers = offloading_and_cooperation_pipeline(
        #    users=len(deadlines),
        #    workers=workers,
        #    deadlines=deadlines,
        #    max_allowed_latency=max_allowed_latency
        #)
        total_delay,next_delay_matrix,dec_percentage = diff_delay(users_out_of_range,workers)
        agg_delays = agg_delay_compute(sim.agg_latency,workers)
        cpu_capacities = [w.cpuFreq for w in workers]
        selected_workers,selected_peers = optimization_problem(users_out_of_range,workers,next_delay_matrix,agg_delays,cpu_capacities,sim.bids)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
        for u in users:
             if u not in users_out_of_range:
                  selected_workers_dict[u] = -1
                  selected_workers_dist_dict[u] = -1
        

        #len(users_out_of_range) = len(list(selected_workers))
        users_with_no_worker_percentage = (list(selected_workers).count(-1) / len(list(selected_workers))) *100

    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = -1 #u.worker_associated


    workers_to_users = {}
    for k,v in selected_workers_dict.items():
        if v not in workers_to_users.keys():
            workers_to_users[v] = []
        workers_to_users[v].append(k)

    return selected_workers_dict,selected_peers,users_with_no_worker_percentage


# Example Implementation
if __name__ == "__main__":
    # Define workers and their CPU frequencies (in GHz)
    workers = [Worker(0, 2), Worker(1, 2), Worker(2, 3), Worker(3, 3)]

    # User task deadlines (in seconds)
    deadlines = [0.4 for _ in range(20)]

    # Maximum allowed latency (as a constraint for clusters)
    max_allowed_latency = 0.4  # Adjust as per system requirement

    # Execute the combined pipeline
    offloading_decisions, final_clusters = offloading_and_cooperation_pipeline(
        users=len(deadlines),
        workers=workers,
        deadlines=deadlines,
        max_allowed_latency=max_allowed_latency
    )