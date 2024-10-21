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
from assets import delays as delays_module

"""
If by "greedy bin-packing" you mean that we want to assign all possible users to as few workers as possible 
(i.e., filling up one worker fully before moving on to the next),
 this means the objective changes to a "first fit decreasing" (FFD) approach, 
 where we try to pack as many users as we can into the fewest workers.
"""
def first_fit_decreasing(users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids):
    # Create CPLEX model
    assignment_model = Model('GreedyBinPacking')

    users_shape = len(users_out_of_range)
    workers_shape = len(workers)

    # Binary decision variables
    x = assignment_model.binary_var_matrix(users_shape, workers_shape, name="x")
    y = {j: assignment_model.binary_var(name=f'y_{j}') for j in range(workers_shape)}

    # Result storage
    result = np.full(shape=(users_shape, workers_shape), fill_value=-1)
    selected_workers = np.full(shape=(users_shape), fill_value=-1)

    # -------- Service Constraint (Each user can be assigned to one worker) -------- #
    assignment_model.add_constraints(
        (sum(x[i, j] for j in range(workers_shape)) <= 1 for i in range(users_shape)),
        names='service_at_one_node'
    )
    
    # -------- Deadline Constraint (Transmission + CPU delay must be <= deadline) -------- #
    for j, w in enumerate(workers):
        assignment_model.add_constraint(
            sum(next_delay_matrix[i, j] * x[i, j] for i in range(users_shape)) <= users_out_of_range[0].service.deadline,
            ctname=f'deadline_{j}'
        )
    
    #--------perception_constraint-----------#
    for i, u in enumerate(users_out_of_range):
        for j, w in enumerate(workers):
            sum_of_users_at_worker = sum(x[i_prime, j] for i_prime in range(users_shape)) 
            # Add constraint to ensure if x[i, j] == 0, then sum_of_users_at_worker >= 2
            assignment_model.add_constraint(sum_of_users_at_worker + (1 - x[i, j]) * 2 * 2 >= 2)
    
    # -------- Ensure worker is used if any user is assigned -------- #
    for j in range(workers_shape):
        for i in range(users_shape):
            assignment_model.add_constraint(x[i, j] <= y[j])
    
    # -------- Objective: Minimize the number of workers used -------- #    
    # Maximize total users assigned
    obj_max_users = sum(x[i, j] for i in range(users_shape) for j in range(workers_shape))

    # Minimize total workers used
    obj_min_workers = sum(y[j] for j in range(workers_shape))

    # Combine objectives: a weighted sum can be used
    alpha = 1  # weight for user assignment
    beta = -1  # weight for worker minimization (negative since we want to minimize)

    assignment_model.set_objective('max', alpha * obj_max_users + beta * obj_min_workers)


    # Solve the model
    solution = assignment_model.solve()
    print(solution)
    
    for i in range(users_shape):
        for j in range(workers_shape):
            result[i][j] = x[i, j].solution_value
    
    # Assign selected workers
    for i in range(users_shape):
        try:
            selected_workers[i] = np.where(result[i] == 1)[0][0]
        except:
            selected_workers[i] = -1  # If no assignment is found, mark as -1

    return selected_workers, solution.objective_value


def optimization_problem(users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids):

    users_shape = len(users_out_of_range)
    workers_shape = len(workers)
    
    result = np.full(shape=(users_shape, workers_shape), fill_value=-1)
    result_peer = np.full(shape=(workers_shape, workers_shape), fill_value=1)

    selected_workers = np.full(shape=(users_shape), fill_value=-1)
    selected_workers = selected_workers.astype(int)
    selected_peers = []


    selected_workers,_= first_fit_decreasing(users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids)
    # Create the user-worker assignment matrix
    result = create_user_worker_matrix(selected_workers)

    result_peer = action_amender(result, result_peer)
    
    # Initialize a dictionary to store the delay for each worker
    worker_delay = {w: 0 for w in workers}

    # Compute individual delay for each worker based on the assigned users (transmission + CPU delay)
    for w in workers:
        assigned_users = [u for i, u in enumerate(users_out_of_range) if selected_workers[i] == w.id]
        available_cpu = converters.Ghz_cyclepersec(w.cpuFreq)  # Available CPU for the worker

        for u in assigned_users:
            # Transmission delay
            user_worker_delay = delays_module.transmission_delay(u)

            # CPU processing delay (task computation time = computation_intensity / available_cpu)
            user_cpu_delay = (u.service.computation_intensity / available_cpu)*1000

            # Accumulate both transmission and CPU delays
            worker_delay[w] += (user_worker_delay + user_cpu_delay)

    result_peer = binpacking_worker_cooperation(workers, result_peer, worker_delay, agg_delay, users_out_of_range[0].service.deadline)

    for j in range(workers_shape):
        if np.where(result_peer[j] == 1)[0].size == 0:
            selected_peers.append(-1)
        else:
            selected_peers.append(list(np.where(result_peer[j] == 1)[0]))

    print("result", result)
    print("result_peer", result_peer)
    print("selected_peers", selected_peers)

    return selected_workers, selected_peers

def binpacking_worker_cooperation(workers, result_peer, worker_delay, agg_delay, service_deadline):
    """
    Implements bin-packing inspired approach for worker cooperation based on delay constraints.
    
    Args:
    workers (list): List of workers.
    result_peer (np.array): The worker-worker cooperation matrix.
    worker_delay (dict): Delay for each worker.
    agg_delay (list): Precomputed aggregate delay for worker cooperation.
    service_deadline (float): The effective deadline for user service.
    
    Returns:
    np.array: Updated result_peer matrix with valid cooperation links.
    """
    workers_shape = len(workers)
    
    # Iterate over each worker to try and form cooperative sets
    for j in range(workers_shape):
        coop_set = [j]  # Start with worker j in its own set
        total_delay = worker_delay[workers[j]]
        
        # Try adding workers to the cooperation set as long as the total delay remains feasible
        for k in range(workers_shape):
            if j != k and result_peer[j, k] == 1:
                potential_delay = total_delay + agg_delay[k]
                
                if potential_delay <= service_deadline:
                    coop_set.append(k)
                    total_delay = potential_delay
                else:
                    result_peer[j, k] = 0  # Cancel cooperation if delay exceeds deadline
                    result_peer[k, j] = 0
        
        # Ensure transitivity: If worker j cooperates with workers k and m, ensure k and m also cooperate
        for w1 in coop_set:
            for w2 in coop_set:
                if w1 != w2:
                    result_peer[w1, w2] = 1
                    result_peer[w2, w1] = 1
    result_peer = ensure_transitivity(result_peer)

    return result_peer
def ensure_transitivity(result_peer):
    workers_shape = result_peer.shape[0]
    
    for i in range(workers_shape):
        for j in range(workers_shape):
            if result_peer[i, j] == 1:
                # If worker i cooperates with worker j, check all other workers
                for k in range(workers_shape):
                    if result_peer[j, k] == 1:  # If worker j cooperates with worker k
                        result_peer[i, k] = 1  # Ensure worker i also cooperates with worker k
                        result_peer[k, i] = 1  # Ensure symmetry

    return result_peer


def create_user_worker_matrix(selected_workers, num_columns=6):
    """
    Create a one-hot encoded matrix for user-worker assignments.
    
    Parameters:
    - selected_workers: List of worker IDs assigned to each user. A value of -1 indicates no assignment.
    - num_columns: Number of workers (default is 6).
    
    Returns:
    - user_worker_matrix: A 2D NumPy array with shape (num_users, num_columns).
    """
    # Number of users is the length of the selected_workers list
    num_users = len(selected_workers)
    
    # Initialize the matrix with zeros
    user_worker_matrix = np.zeros((num_users, num_columns), dtype=int)

    # Populate the matrix based on the selected_workers list
    for user_index, worker_id in enumerate(selected_workers):
        if worker_id == -1:
            # If the worker_id is -1, keep the row all zeros (already initialized)
            continue
        elif 0 <= worker_id < num_columns:
            # Set the corresponding index to 1
            user_worker_matrix[user_index, worker_id] = 1

    return user_worker_matrix



def action_amender(x, y):
    """
    Amend the action matrix y according to the rules:
    1. If x uses any worker (x[i][j] == 1 for any i), then y[j][j] = 1.
    2. If y[w][k] == 1 and no users utilize both worker w and worker k, set y[w][k] = 0.
    
    Args:
    x (torch.Tensor): A binary tensor of shape (10, 4) representing user-worker assignments.
    y (torch.Tensor): A binary tensor of shape (4, 4) representing worker-worker cooperation.

    Returns:
    torch.Tensor: Amended action matrix y of the same shape.
    """
    worker_shape = 6#x.shape[1]
    y = np.array(y).reshape(worker_shape, worker_shape)
    # Rule 1: Amend y[j][j] if any user uses worker j
    for worker in range(worker_shape):
        if x[:, worker].any():
            y[worker, worker] = 1
        else:
            y[worker, worker] = 0
    
    # Rule 2: Remove empty cooperation
    for w in range(worker_shape):
        for k in range(worker_shape):
            if w != k and y[w, k] == 1 and not (x[:, w].any() and x[:, k].any()):
                y[w, k] = 0
    
    # Rule 3: Ensure symmetry
    for w in range(worker_shape):
        for k in range(worker_shape):
            if y[w, k] == 1:
                y[k, w] = 1
    return y#.flatten()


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