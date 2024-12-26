import numpy as np
from entities.user import user
from entities.worker import worker
from assets import delays as delays_module

from tqdm import tqdm
import random, numpy as np, torch
from collections import Counter
import time
from assets.helpers import converters,vehicle_in_worker,sorters

nn = torch.nn
F = torch.nn.functional
optim = torch.optim

global num_workers_global 
num_workers_global = 4

global with_bids 
with_bids = True

def set_all_seeds(seed):
  random.seed(seed)
  # os.environ('PYTHONHASHSEED') = str(seed)
  np.random.seed(seed)
  torch.manual_seed(seed)
  torch.cuda.manual_seed(seed)
  torch.backends.cudnn.deterministic = True


def if_0(utility,episode_count):
    #if episode_count>50:
    return utility
    #else:
    #   return 0
   #else:
   # if utility == 0 :
   #     return 10
   # else:
   #     return 1





def _append_action_tlow_state(agents_utilites,capabilities,trans_power):
  num_agents_global = 20
  states_appended = []
  all_combinations_dict = {
     (1,2,1,2):100,
     (2,3,2,3):200,
     (3,4,3,4):300,
     (4,5,4,5):400,
     (5,6,5,6):500
  }
  for i,s in enumerate(agents_utilites):
    s = [round(ss,-1) for ss in s[:num_agents_global]]
    state = np.append(s,[c*100 for c in capabilities ])
    #state = np.append(state,trans_power[i])
    #state = np.append(s,all_combinations_dict[tuple(capabilities)])
    states_appended.append(state)

  return np.array(states_appended)


def compute_worker_potential(U, actions,cpu,bids):
    X = np.zeros((20, num_workers_global), dtype=int)
    for a in range(20):
      worker_idx = actions[a]
      if worker_idx != num_workers_global:
          X[a, worker_idx] = 1
    n_users, n_workers = X.shape
    P = np.zeros((n_workers, n_workers))  # Worker cooperation potential matrix

    # Identify users assigned to each worker
    worker_users = {i: np.where(X[:, i] > 0)[0] for i in range(n_workers)}

    # Compute cooperation potential
    for i in range(n_workers):
        for j in range(i, n_workers):  # Upper triangle (symmetry)
            users_i = worker_users[i]
            users_j = worker_users[j]

            # Compute potential as the sum of utilities between users in workers i and j
            total_utility = 0
            for a in users_i:
                for c in users_j:
                    total_utility += U[a, c]

            # Assign the potential (symmetric)
            P[i, j] = round(total_utility,-2)
            P[j, i] = round(total_utility,-2)

    ####untruthful_workers = []
    ####for i, bid in enumerate(bids):
    ####    max_expected = 0.2 * cpu[i]
    ####    if bid > max_expected:
    ####        untruthful_workers.append(i)  # Store the index of the worker with a wrong bid
    ####        bids[i] = -110000
####
    ####for i in range(n_workers):
    ####    for j in range(i, n_workers):  # Upper triangle (symmetry)
    ####        if i in untruthful_workers or j in untruthful_workers:
    ####            P[i,j] = 0
    ####            P[j,i] = 0
    return P,bids


def _append_horizontal_state(agents_utilites,capabilities,actions,delays,bids=[],sim=None):
  single_state = []
  P , bids = compute_worker_potential(agents_utilites, actions,capabilities,bids)
  single_state.extend([1 if a != 0 else 0 for a in P.flatten()])
  single_state.extend([c*100 for c in capabilities ])
  if with_bids:
    current_max = max(bids)
    current_min = min(bids)
    #bids = [30 if x == current_max else x for x in bids]
    # Replace the minimum value
    #bids = [10 if x == current_min else x for x in bids]
    single_state.extend([b*100 for b in bids ])
    return np.array(single_state).reshape(1,num_workers_global*num_workers_global+num_workers_global+num_workers_global)
  else:
    return np.array(single_state).reshape(1,num_workers_global*num_workers_global+num_workers_global)

def _append_horizontal_state_old(agents_utilites,capabilities,actions,delays,bids=[1,1,4,4],sim=None):
  single_state = []
  num_agents_global = 20
  #all_combinations_dict = {
  #   (1,2,1,2):100,
  #   (2,3,2,3):200,
  #   (3,4,3,4):300,
  #   (4,5,4,5):400,
  #   (5,6,5,6):500
  #}
  for i,s in enumerate(agents_utilites):
    s = [round(ss) for ss in s[:num_agents_global]]
    single_state.extend(s)

  #single_state.extend([c*100 for c in capabilities ])
  single_state.extend([a*100 for a in actions ])
  #single_state.extend([d*100 for d in delays ])


  #return np.array(single_state).reshape(1,((4+1*num_agents_global)))
  #if global_model_name == ""
  if sim.model_name == "13October1410-20agents-6workers-WithLoad100-WithBid0.7-23000-50batch-2000kreplay-0.4-1e-4Top__1e-3bottom":
    with_bids = True
  else:
    with_bids = False
  if with_bids:
    bids = [x for _, x in sorted(zip(capabilities, bids),reverse = False)]
    single_state.extend([b*100 for b in bids ])
    return np.array(single_state).reshape(1,(((num_agents_global)*num_agents_global)+num_workers_global+1*num_agents_global+1*num_workers_global + num_workers_global))
  else:
    return np.array(single_state).reshape(1,(((num_agents_global)*num_agents_global)+1*num_agents_global))


from itertools import combinations
from more_itertools import set_partitions
workers_names = ["w"+str(i+1) for i in range(num_workers_global)]
combinations_list= list(set_partitions(workers_names))

def generate_cooperation_matrix(combo):
    # List of workers
    workers = ["w"+str(i+1) for i in range(num_workers_global)]

    # Dictionary to map worker to index
    worker_index = {worker: i for i, worker in enumerate(workers)}
        # Generate the 4x4 matrix for each combination
    # Initialize a 4x4 matrix with zeros
    matrix = np.zeros((num_workers_global, num_workers_global), dtype=int)
    if combo == 0:
      return matrix
    # Fill in the diagonal for the workers in the combo
    for worker in combo:
        index = worker_index[worker]
        matrix[index, index] = 1
        # Mark cooperation with other workers in the combo
        for other_worker in combo:
            if other_worker != worker:
                other_index = worker_index[other_worker]
                matrix[index, other_index] = 1

    return matrix


def partition_to_y_matrix(workers, partition):
    """
    Convert a partition of workers into a cooperation (y) matrix.
    
    Args:
    - workers (list): List of worker names, e.g., ["w1", "w2", "w3", ...].
    - partition (list): List of clusters, e.g., [["w1", "w2"], ["w3"], ["w4", "w5"]].
    
    Returns:
    - y_matrix (np.ndarray): Cooperation matrix.
    """
    # Number of workers
    n = len(workers)
    # Initialize an n x n matrix with zeros
    y_matrix = np.zeros((n, n), dtype=int)
    
    # Create a mapping from worker name to index
    worker_to_index = {worker: idx for idx, worker in enumerate(workers)}
    
    # Iterate through clusters in the partition
    for cluster in partition:
        # Get the indices of all workers in the current cluster
        indices = [worker_to_index[worker] for worker in cluster]
        # Set y[i][j] = 1 for all pairs in this cluster
        for i in indices:
            for j in indices:
                y_matrix[i][j] = 1
                
    return y_matrix















def add_single_utilization(x, y):
    """
    Amend the action matrix y according to the rules:
    1. If x uses any worker (x[i][j] == 1 for any i), then y[j][j] = 1.
    
    Args:
    x (torch.Tensor): A binary tensor of shape (10, 4) representing user-worker assignments.
    y (torch.Tensor): A binary tensor of shape (4, 4) representing worker-worker cooperation.

    Returns:
    torch.Tensor: Amended action matrix y of the same shape.
    """
    worker_shape = num_workers_global#x.shape[1]
    y = y.reshape(worker_shape, worker_shape)
    # Rule 1: Amend y[j][j] if any user uses worker j
    for worker in range(worker_shape):
        if x[:, worker].any():
            y[worker, worker] = 1
        else:
            y[worker, worker] = 0
    
    return y

def amend_actions_qual(actions, capabilities, quality, deadline=0.4):
    iteration = 0
    num_users = len(actions)
    
    while iteration < 10:
        iteration += 1
        
        # Get delays for all workers based on current actions
        delays = _get_delays(actions, capabilities)
        
        # Identify workers whose delay exceeds the deadline
        workers_to_amend = [i for i, d in enumerate(delays) if d > deadline]

        worker_user = [[] for _ in range(num_workers_global + 1)]
        for user_id, worker_id in enumerate(actions):
            worker_user[worker_id].append(user_id)
        
        users_to_reassign = []
        for worker_id, users in enumerate(worker_user):
            load = len(users)
            if worker_id != num_workers_global:
                max_users = max_num_of_users(capabilities[worker_id])
                if load > max_users:
                    num_users_to_reassign = load - int(max_users)
                    users_to_reassign.extend(users[-num_users_to_reassign:])
        
        if len(users_to_reassign) == 0:
            # No users to reassign, so break the loop if no workers exceed delay limit
            break

        # Helper function to find least used worker by balancing load and quality
        def find_least_used_worker():
            min_load = float('inf')
            least_used_workers = []
            for worker_id, users in enumerate(worker_user):
                if worker_id != num_workers_global:
                    load = len(users)
                    if (load >= 2 and load < min_load) or load == 0:
                        min_load = load
                        least_used_workers.append(worker_id)
            # Sort workers by load and capability, but also consider quality
            least_used_workers = sorted(
                least_used_workers, key=lambda w: (capabilities[w], len(worker_user[w])), reverse=True)
            return least_used_workers

        # Reassign users based on quality and delay criteria
        for user_id in users_to_reassign:
            least_used_worker = find_least_used_worker()[0]
            old_worker = actions[user_id]
            actions[user_id] = least_used_worker
            worker_user[old_worker].remove(user_id)
            worker_user[least_used_worker].append(user_id)
        
        # Recalculate delays after amendments
        delays = _get_delays(actions, capabilities)
        if all(d <= deadline for d in delays):
            # If all delays are within the deadline, exit the loop
            print("Correct")
            break

    # If no further improvements, remove users with least quality contribution
    if not all(d <= deadline for d in delays):
        print("Removing least quality users...")
        users_to_remove = []

        # For each worker, compute the total quality of user pairs and remove least contributing users
        for worker_id, users in enumerate(worker_user):
            if len(users) > 1:  # Only consider workers with more than 1 user
                total_quality = np.sum(quality[np.ix_(users, users)])
                user_quality = []
                for user in users:
                    # Calculate the contribution of each user to the total quality
                    individual_quality = np.sum(quality[user, users])
                    user_quality.append((user, individual_quality))
                
                # Sort users by their quality contribution and remove the lowest contributor
                user_quality.sort(key=lambda x: x[1])
                users_to_remove.append(user_quality[0][0])  # Remove the least contributor
        
        # Remove least quality users from the actions
        for user_id in users_to_remove:
            old_worker = actions[user_id]
            actions[user_id] = num_workers_global  # Assign to the 'unassigned' worker
            worker_user[old_worker].remove(user_id)
        
        # Recalculate delays after removing users
        delays = _get_delays(actions, capabilities)
    
    print("Final delays after amending:", delays)
    return actions

def amend_actions_old(actions, capabilities, deadline=0.4):
    iteration = 0
    
    while iteration<10:
        iteration += 1
        
        delays = _get_delays(actions, capabilities)
                
        # Identify positions where the worker's delay exceeds the deadline
        workers_to_amend = [i for i, d in enumerate(delays) if d > deadline]

        worker_user = [[] for _ in range(num_workers_global+1)]
        for user_id,worker_id in enumerate(actions):
            worker_user[worker_id].append(user_id)

        users_to_reassign = []
        for worker_id,num_users in enumerate(worker_user):
            load = len(num_users)
            if worker_id!=num_workers_global:
                max_users = max_num_of_users(capabilities[worker_id])
                if (load>max_users):
                    num_users_to_reassign = load - int(max_users)
                    users_to_reassign.extend(num_users[-num_users_to_reassign:])

        if len(users_to_reassign) == 0:
            # If no positions need amending, break the loop
            break
        
        def find_least_used_worker():
            min_load = float('inf')
            least_used_workers = []
            for worker_id, num_users in enumerate(worker_user):
                if worker_id != num_workers_global:
                    load = len(num_users)
                    if (load >= 2 and load < min_load) or load == 0:
                        min_load = load
                        least_used_workers.append(worker_id)
            least_used_workers = [x for _, x in sorted(zip(capabilities, least_used_workers),reverse=True)]
            return least_used_workers

        
        # Reassign users
        for user_id in users_to_reassign:
            least_used_worker = find_least_used_worker()[0]
            old_worker = actions[user_id]
            actions[user_id] = least_used_worker
            worker_user[old_worker].remove(user_id)
            worker_user[least_used_worker].append(user_id)
        
        # Recalculate delays after amendments
        delays = _get_delays(actions, capabilities)
        if all(d <= deadline for d in delays):
            # If all delays are within the deadline, exit the loop
            print("Correct")
            break
        
    print("delays after amending:",delays)
    return actions


def reassign_users(actions, worker_from, worker_to, move_users):
    """
    Reassign a number of users from one worker to another in the actions list.
    
    Args:
    - actions: The user-to-worker assignment list.
    - worker_from: The worker to move users from.
    - worker_to: The worker to move users to.
    - move_users: The number of users to reassign.
    
    Returns:
    - Amended actions with reassigned users.
    """
    actions = [int(a) for a in actions]
    amended_actions = actions.copy()
    move_users = int(move_users)
    # Find indices of users assigned to worker_from
    user_indices = [int(i) for i, a in enumerate(amended_actions) if a == worker_from]
    
    # Reassign the specified number of users to worker_to
    for i in range(min(move_users, len(user_indices))):
        amended_actions[user_indices[i]] = worker_to
    
    return amended_actions

def greedy_amend(actions, current_loads, worker_capabilities):
    """
    Greedily amend the actions by redistributing users from overloaded workers
    to underloaded ones, excluding non-offloading users.
    
    Args:
    - actions: The user-to-worker assignment list.
    - current_loads: Current number of users assigned to each worker.
    - worker_capabilities: Maximum capacity of each worker.
    
    Returns:
    - Amended actions with better load distribution.
    """
    amended_actions = actions.copy()

    # Calculate overloads and underloads
    overloaded = [(i, current_loads[i] - worker_capabilities[i]) for i in range(len(worker_capabilities)) if current_loads[i] > worker_capabilities[i]]
    underloaded = [(i, worker_capabilities[i] - current_loads[i]) for i in range(len(worker_capabilities)) if current_loads[i] < worker_capabilities[i]]

    # Sort workers by overload and underload
    overloaded = sorted(overloaded, key=lambda x: -x[1])  # Descending by overload
    underloaded = sorted(underloaded, key=lambda x: -x[1])  # Descending by available capacity

    # Greedily reassign users
    while overloaded and underloaded:
        # Select the most overloaded and underloaded workers
        worker_from, excess = overloaded[0]
        worker_to, available_space = underloaded[0]

        # Move as many users as possible from overloaded to underloaded worker
        move_users = min(excess, available_space)
        amended_actions = reassign_users(amended_actions, worker_from, worker_to, move_users)

        # Update loads
        current_loads[worker_from] -= move_users
        current_loads[worker_to] += move_users

        # Update and re-sort the overloaded and underloaded workers
        overloaded = [(i, current_loads[i] - worker_capabilities[i]) for i in range(len(worker_capabilities)) if current_loads[i] > worker_capabilities[i]]
        underloaded = [(i, worker_capabilities[i] - current_loads[i]) for i in range(len(worker_capabilities)) if current_loads[i] < worker_capabilities[i]]
        overloaded = sorted(overloaded, key=lambda x: -x[1])
        underloaded = sorted(underloaded, key=lambda x: -x[1])

    return amended_actions


def remove_exceeding_users_old(actions, capabilities, deadline):
    """
    Remove users from workers whose delays exceed a specified deadline.
    
    Args:
    - actions: The user-to-worker assignment list.
    - capabilities: The capacities of each worker.
    - deadline: The maximum acceptable delay.
    
    Returns:
    - Amended actions with users removed from overloaded workers.
    """
    usage_list = Counter(actions)
    for worker in range(len(capabilities)):
        delay = _computation_delay(usage_list[worker], capabilities[worker])
        
        # While the delay exceeds the deadline, remove users
        while delay > deadline and usage_list[worker] > 0:
            # Remove one user from this worker
            actions[actions.index(worker)] = 6  # Set to 6 to indicate no offloading
            usage_list[worker] -= 1  # Decrease the count of users for this worker
            delay = _computation_delay(usage_list[worker], capabilities[worker])  # Recalculate delay

    return actions

def _transmission_delay(num_users, transmission_latency):
    # Calculate transmission delay based on number of users and specific transmission characteristics
    # This is a placeholder; replace with your actual calculation
    return transmission_latency[num_users]  # Assuming transmission_latency is an array indexed by user count


def remove_exceeding_users(actions, capabilities, deadline, transmission_latency):
    """
    Remove users from workers whose total latency exceeds a specified deadline.
    
    Args:
    - actions: The user-to-worker assignment list (where each index corresponds to a user).
    - capabilities: The capacities of each worker.
    - deadline: The maximum acceptable delay.
    - transmission_latency: An array of transmission latencies for the number of users.
    
    Returns:
    - Amended actions with users removed from overloaded workers.
    """
    # Create a mapping of workers to their assigned users
    usage_list = Counter(actions)  # Count how many users are assigned to each worker

    # Iterate over users
    for user in range(len(actions)):
        worker = actions[user]  # Find which worker the user is assigned to
        if worker == 6:
            break
        # Get the number of users assigned to this worker
        num_users = usage_list[worker]  
        
        # Calculate both computation and transmission delays
        cpu_delay = _computation_delay(num_users, capabilities[worker])
        trans_delay = _transmission_delay(num_users, transmission_latency)/1000
        
        # Total delay is the sum of CPU and transmission delays
        total_delay = cpu_delay + trans_delay
        
        # If the total delay exceeds the deadline, remove the user
        if total_delay > deadline:
            actions[user] = 6  # Set to 6 to indicate no offloading
            usage_list[worker] -= 1  # Decrease the count of users for this worker
            
            # Recalculate delays for this worker after removing a user
            num_users = usage_list[worker]  # Update the number of users
            cpu_delay = _computation_delay(num_users, capabilities[worker])
            trans_delay = _transmission_delay(num_users, transmission_latency)
            total_delay = cpu_delay + trans_delay  # Update total delay
            
            # If necessary, keep removing users until within the deadline
            while total_delay > deadline and usage_list[worker] > 0:
                actions[user] = 6  # Set to 6 to indicate no offloading
                usage_list[worker] -= 1  # Decrease the count of users for this worker
                
                # Recalculate delays
                num_users = usage_list[worker]
                cpu_delay = _computation_delay(num_users, capabilities[worker])
                trans_delay = _transmission_delay(num_users, transmission_latency)
                total_delay = cpu_delay + trans_delay  # Update total delay

    return actions


def action_empty_full(actions,users_empty,users_full_wrong,delays,capabilities):
    for u in users_full_wrong:
        actions[u]=4 
    delays = _get_delays(actions,capabilities)
    for u in users_empty:
        sorted_delays = sorted(enumerate(delays), key=lambda x: x[1], reverse=True)
        for i, delay in sorted_delays:
            if delay < 0.4-0.15:
                actions[u] = i
                break
        delays = _get_delays(actions,capabilities)
        sorted_delays = sorted(enumerate(delays), key=lambda x: x[1], reverse=True)
    return actions

def rollout_centralised(state_n,steps,current_lane,capabilities, agents, train=True, exploration=True, max_episode=30000, log_episode_interval=5, verbose=False,workers=[],sim=None):

  state_n = np.array(state_n)

  if train:
    act = lambda low_s, ex: agents.act(low_s, ex)
    act_high = lambda high_s, ex: agents.act_high(high_s, ex)
  else:
    act = lambda low_s, _:  agents.act(low_s, False)
    act_high = lambda high_s, ex: agents.act_high(high_s, False)


  num_agents_global = 10
  trans_power_list = [u.trans_power_mW for u in sim.users]
  state = _append_action_tlow_state(state_n,capabilities,trans_power_list)
  done_n = [0 for n in range(10)]

  start_time = time.time() 
  
  actions = act(state, exploration)
  amend = False
  if amend:
    actions = action_amender_lower(actions)

  x = np.zeros((20, num_workers_global), dtype=int)
  for a in range(20):
    worker_idx = actions[a]
    if worker_idx != num_workers_global:
        x[a, int(worker_idx)] = 1
  delays= _get_delays(actions,capabilities)
  users_empty = [i for i,a in enumerate(actions) if a==4 and sum(state[i][:-4])!=0]
  users_full_wrong = [i for i,a in enumerate(actions) if a!=4 and sum(state[i][:-4])==0]
  if amend:
    print("before",users_empty,users_full_wrong)
    actions = action_empty_full(actions,users_empty,users_full_wrong,delays,capabilities)
    users_empty = [i for i,a in enumerate(actions) if a==4 and sum(state[i][:-4])!=0]
    users_full_wrong = [i for i,a in enumerate(actions) if a!=4 and sum(state[i][:-4])==0]
    delays= _get_delays(actions,capabilities)
    print("after",users_empty,users_full_wrong)
  print("delays before:",delays)
  #actions = amend_actions_qual(actions,capabilities,state_n)
  #actions = amend_actions(actions,capabilities)
  # We exclude users who don't offload (marked by '6')
  valid_actions = [action for action in actions if action != num_workers_global]
  # Calculate the current load for each worker based on valid actions
  current_loads = np.bincount(valid_actions, minlength=num_workers_global)
  ###actions = greedy_amend(actions, current_loads, capabilities)
  trans_latency = [delays_module.transmission_delay(u) for u in sim.users]
  #actions = remove_exceeding_users(actions, capabilities,0.4,trans_latency)
  x = np.zeros((20, num_workers_global), dtype=int)
  for a in range(20):
    worker_idx = actions[a]
    if worker_idx != num_workers_global:
        x[a, int(worker_idx)] = 1
  delays= _get_delays(actions,capabilities)
  print("delays after:",delays)
  bids_workers = [w.bid for w in workers]
  state_horizontal = _append_horizontal_state(state_n,capabilities,actions,delays,bids=bids_workers,sim=sim)# need to add the latencies here  

                           
  if "nocoop" in sim.model_name :
    actions_y = partition_to_y_matrix(workers_names,combinations_list[-1])#combinations_list[actions_y[0]]
  else:
    actions_y = act_high(state_horizontal,exploration)
    actions_y = partition_to_y_matrix(workers_names,combinations_list[actions_y[0]])#combinations_list[actions_y[0]]

#combinations_list[0]
  #########actions_y = add_single_utilization(x,actions_y)
  #actions_y = action_amender(x,actions_y)
  actions_y_matrix = actions_y.reshape(num_workers_global,num_workers_global)
  #agg_delays = agg_delay_compute(sim.agg_latency,workers)
  #selected_workers, selected_peers = optimization_problem(sim.users, workers, delays, agg_delays, capabilities, bids_workers, x, actions_y_matrix)
  #selected_workers, selected_peers = genetic_algorithm(sim.users, workers, delays, [], capabilities, bids_workers, x, actions_y_matrix)
  #actions_y = action_amender(x,selected_peers)
  actions_y = actions_y.reshape(num_workers_global,num_workers_global)
  selected_peers = []
  for j in range(num_workers_global):
    if np.where(actions_y[j]==1)[0].size == 0:
        selected_peers.append(-1)
    else:
        selected_peers.append(list(np.where(actions_y[j]==1)[0]))
    
  end_time = time.time()
  elapsed_time = end_time- start_time
  #next_state_n,done_n,reward_n,perception_real_agg,pen_deadline,pen_ineff,delay_users_mean,perception_sum_eq,var_np  = _qcpto_env_step(0,[[0]],state_n,dist[0],actions,steps,capabilities,current_lane[0])

  #if steps == 9:
  #  if not train:
  #    for a in agents: a.reset()
  ##############selected_peers = worker_cooperation(workers,2e8,0.1)#greedy#TODO#TODO
  return  actions, selected_peers


#needs to be a function in the size of cluster
def worker_cooperation(workers, cooperation_delay=1e8, delay_threshold=0.1):
    """
    Build clusters of cooperating workers based on CPU frequency and delay threshold.

    Args:
        workers (list): List of worker objects with `cpuFreq` attribute.
        cooperation_delay (float): Base delay for cooperation.
        delay_threshold (float): Maximum allowable aggregated delay for cooperation.

    Returns:
        list: List of clusters, where each cluster is a list of worker indices.
    """
    cooperation_delay=2e8
    delay_threshold = 0.1
    clusters = []          # List to store clusters
    used_workers = set()   # Set to track workers already in a cluster

    for i in range(len(workers)):
        if i not in used_workers:  # If worker is not part of an existing cluster
            current_cluster = [i]  # Start a new cluster with this worker
            used_workers.add(i)

            # Select the cluster head (worker with the highest CPU frequency)
            cluster_head_idx = max(current_cluster, key=lambda w: workers[w].cpuFreq)
            cluster_head_cpu = workers[cluster_head_idx].cpuFreq

            # Calculate the cooperation delay for the cluster
            #cluster_delay = cooperation_delay / converters.Ghz_cyclepersec(cluster_head_cpu)

            # Try to add more workers to the cluster while respecting the delay threshold
            new_agg_delay = 0
            for j in range(i + 1, len(workers)):
                if j not in used_workers:  # Skip workers already in a cluster
                    worker_delay = cooperation_delay / converters.Ghz_cyclepersec(cluster_head_cpu) 
                    new_agg_delay += worker_delay

                    # Add worker to cluster if the new aggregated delay is below the threshold
                    if new_agg_delay < delay_threshold:
                        current_cluster.append(j)
                        used_workers.add(j)

            # If no peers were added, include the current worker alone
            if not current_cluster:
                current_cluster.append(i)

            # Add this cluster to the list of clusters, repeating it for each worker in the cluster
            for worker_id in current_cluster:
                clusters.append(current_cluster)
    return clusters



def agg_delay_compute(agg_latency, workers:list[worker]):
    agg_delay =  [0.0]*len(workers)
    for i,w1 in enumerate(workers):
        agg_delay[i] = delays.computation_delay_aggregation(agg_latency,w1)
    return agg_delay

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
    worker_shape = num_workers_global#x.shape[1]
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
    return y.flatten()

def action_amender_lower(offload_list, num_workers=4, no_offload=4):
    # Initialize a list to count the number of users offloading to each worker
    worker_loads = [0] * num_workers
    
    # Count the number of users offloading to each worker
    for action in offload_list:
        if action != no_offload:
            worker_loads[action] += 1
    
    # Create a list of users to reassign
    users_to_reassign = []
    for i, action in enumerate(offload_list):
        if action != no_offload and worker_loads[action] <= 1:
            users_to_reassign.append(i)
    
    # Update worker loads after removing single-user assignments
    for i in users_to_reassign:
        worker_loads[offload_list[i]] -= 1
    
    # Find the least used worker with load >= 2
    def find_least_used_worker():
        min_load = float('inf')
        least_used_worker = -1
        for worker, load in enumerate(worker_loads):
            if load >= 2 and load < min_load:
                min_load = load
                least_used_worker = worker
        return least_used_worker
    
    # Reassign users
    for i in users_to_reassign:
        least_used_worker = find_least_used_worker()
        if least_used_worker != -1:
            offload_list[i] = least_used_worker
            worker_loads[least_used_worker] += 1
        else:
            offload_list[i] = no_offload
    
    return offload_list


def _computation_delay(num_users_coop, capacity):
    #4e8*5 / 2e9
    comp_req = 3e8 #constant for now
    delay = (num_users_coop * comp_req)/(capacity*1e9)
    return delay

def max_num_of_users(capacity,deadline=0.4):
    comp_req = 3e8 #constant for now
    num_users_coop= (deadline * capacity *1e9 )/ comp_req
    return num_users_coop

    
def _get_delays(actions,capabilities):
   """
      #actions = [0,1,0,0]
      #capabilities = [2,4]
      #_get_delays(actions,capabilities)
   """
   usage_list = Counter(actions)
   delay_list = []
   for i,c in enumerate(capabilities):
      num_users_at_worker = usage_list[i]
      delay = _computation_delay(num_users_at_worker,c)
      delay_list.append(delay)
   return delay_list

def run_experiments(data_set,dist,current_lane,capabilities, EnvArgs, Agent, Hyp_,
                    n_episodes=1000, runs=10, log_interval=1, verbose=False):
  # store data for each run
  train_log = []
  train_reward_log = []
  test_reward_log = []
  print("running...")
  pbar = tqdm(range(runs))
  for i in pbar:
    #print(i)
    #env = Envir(**EnvArgs)
    agents = Agent(*Hyp_)

    #train_, train_real_reward,train_reward ,train_perception_episodes, train_pen_deadline_episodes , train_pen_single_user_episodes, avg_per
    train_, SumPercpetions, reward_pens, MeanDelay_AvgPercs = rollout_centralised(state_n=data_set,
                                              dist = dist,
                                              current_lane = current_lane,
                                               capabilities=capabilities,
                                              agents=agents,
                                              train=True,
                                              exploration=True,
                                              max_episode=n_episodes,
                                              log_episode_interval=log_interval,
                                              verbose=verbose)
    #print(train_reward[-1])

    # store result for every run
    train_log.append(train_)
    ##train_reward_log.append(train_reward)
    print("------testing----------")
    ####################################### TESTING ##############################
    separated_agents = agents.get_agents()# split the agents up
    #test_, test_real_reward,test_reward , test_perception_episodes,test_pen_deadline_episodes, test_pen_single_user_episodes = rollout_centralised(state_n=data_set[7:],
    #                                         capabilities = capabilities,
    #                                         agents=separated_agents,
    #                                         train=False,
    #                                         exploration=False,
    #                                         max_episode=10,
    #                                         log_episode_interval=1,
    #                                         verbose=verbose)
    # store result for every run
    test_reward_log.append([])

    #pbar.set_description('r train: %.4f, r test: %.5f'%(train_reward[-1], test_reward_log[-1]))
  return train_log,agents, separated_agents, SumPercpetions, reward_pens, MeanDelay_AvgPercs
  #return train_log, train_real_reward,train_reward_log, test_reward_log, agents, separated_agents , train_perception_episodes, train_pen_deadline_episodes , train_pen_single_user_episodes,avg_per


def test_only(agents,time_step,data_set,capabilities,workers,sim=None):
    ####################################### TESTING ##############################
    #separated_agents = agents.get_agents()# split the agents up
    actions,actions_y = rollout_centralised(state_n=data_set,steps=time_step,
                                              current_lane = [[0]],
                                              capabilities = capabilities,
                                              agents=agents,
                                              train=False,
                                              exploration=False,
                                              max_episode=10,
                                              log_episode_interval=1,
                                              verbose=False,
                                              workers = workers,
                                              sim=sim)

    return actions, actions_y

class Agents:
  def __init__(self, n_actions, n_agents):
    self.act = lambda o: [np.random.randint(0,n_actions) for _ in range(n_agents)]
    

def VDN(agents,time_step,users, cpu_caps,workers,sim=None):
        platoon_score = np.full(shape=(20,20),fill_value=0)
        users_need_to_offload = []
        
        i_a = -1
        for i,u_a in enumerate(users):
            if u_a.current_mask != 0:
                i_a += 1
                users_need_to_offload.append(u_a)
            i_b = -1
            for _,u_b in enumerate(users):
                if u_b.current_mask != 0:
                    i_b += 1
                if u_a.current_mask != 0 and u_b.current_mask!= 0:
                    score = u_a.get_utility_user_user(u_b)
                    platoon_score[i_a][i_b]= score


        actions,actions_y = test_only(agents,time_step,platoon_score, cpu_caps,workers,sim)
        return actions,actions_y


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
                    need_to_optimize = True
                    users_out_of_range.append(u)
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


    if need_to_optimize :
        print("len_users: " + str(len(users_out_of_range)))
        cpu_caps = [w.cpuFreq for w in workers]
        selected_workers, selected_peers = VDN(sim.VDN_model,sim.simulation_sec,users_out_of_range, cpu_caps,workers,sim)
        selected_workers = [-1 if s == num_workers_global else s for s in selected_workers]
        #singleselected_workers = [-1 if s == 4 else s for s in selected_workers[0]]
        #selected_workers = sorters.fix_repeated_once(selected_workers)
        for i,u in enumerate(users_out_of_range):

            if selected_workers[i] == num_workers_global:
              selected_workers[i] = -1
        

            #if u.budget >0:
            #    pass
            #else:
            #    selected_workers[i] = -1
                
            selected_workers_dict[u] = selected_workers[i]


            #if selected_workers[i] != -1:
            #    #selected_workers_dist_dict[u] = delays_module.dist_between_2_devices(u,workers[selected_workers[i]]) 
            #    ##u.budget -=1
            #    ##u.queue = max(u.queue +u.init_budget*10 - (u.init_budget*10-u.budget*10),0)
            #else:
            #    #selected_workers_dist_dict[u] = -1
            #    pass
        for u in users:
             if u not in users_out_of_range:
                  selected_workers_dict[u] = -1
                  #selected_workers_dist_dict[u] = -1
        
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
    return selected_workers_dict,selected_peers, users_with_no_worker_percentage


def fix_repeated_once(elements):
    element_counts = Counter(elements)
    
    while any(count == 1 for count in element_counts.values()):
        # Find the element repeated once
        element_repeated_once = next((key for key, value in element_counts.items() if value == 1), None)
        
        # Find the second minimum repetition element that is not -1
        eligible_elements = [key for key, value in element_counts.items() if key != -1 and value > 1]
        second_min_element = min(eligible_elements, default=None)
        
        # Check if both elements were found
        if element_repeated_once is not None and second_min_element is not None:
            # Fix the element repeated once to be with the second minimum repetition element
            elements = [second_min_element if ele == element_repeated_once else ele for ele in elements]
            
            # Update the counts
            element_counts = Counter(elements)
        else:
            # Break the loop if no more fixes can be made
            break
    
    return elements

import os
def load_model(model_name):
    SEED = 1
    set_all_seeds(SEED)




    class DQRN_Hyp():
        batch_size = 500
        gamma = 0.99
        learning_rate_multi_agent = 1e-3
        learning_rate_high_dqn = 1e-4
        target_update_period = 80
        train_freq = 30
        eps_start = 1.0
        eps_end = 0.001
        eps_decay = 0.9998
        #env = Switch(num_agents=n_agents)
    #####hyp = DQRN_Hyp()

    n_agents = 10
    action_dim = 4+1
    state_dim =   10+  (action_dim-1)
    high_state = 0
    action_high_dim = 4*4
    state_high_dim = ((n_agents)*n_agents) +  (action_dim-1)+ (n_agents)
    class DQRN_Hyp():
        batch_size = 500
        gamma = 0.99
        learning_rate_multi_agent = 1e-3
        learning_rate_high_dqn = 1e-4
        target_update_period = 80
        train_freq = 30
        eps_start = 1.0
        eps_end = 0.001
        eps_decay = 0.9995
        tau = 1e-2
        batch_sample = True
        lookup_step = 1
        min_epi_num = 100
        max_epi_len = 50
        max_epi_num = 1000
    VDN_model = torch.load('/home/zaki/Desktop/Projects/PlatoonMigrate/assets/pickles/models_hrl/'+model_name+'.torch',map_location=torch.device('cpu'))
    return VDN_model






import numpy as np
import random

def fitness_function(x, y, users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids):
    """Compute the fitness (objective value) for given x and y."""
    obj_fn = sum(
        sum(x[a, i] * x[b, i] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(len(users_out_of_range)) if b != a)
        + sum(x[a, i] * y[i, j] * x[b, j] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(len(users_out_of_range)) if b != a for j in range(len(workers)) if i != j)
        for a in range(len(users_out_of_range)) for i in range(len(workers))
    )
    # Subtract the bids from the fitness (cost)
    #fitness = obj_fn - (
    #    sum(y[i, j] * bids[j] for i in range(len(workers)) for j in range(len(workers)) if i != j)
    #)
    # Latency penalty: penalize delays
    total_latency = 0
    for i in range(len(users_out_of_range)):
        for j in range(len(workers)):
            total_latency += x[i, j] * next_delay_matrix[j]  # Add next delay for each user-worker pair
        #for k in range(len(workers)):
        #    if j != k:
        #        total_latency += y[j, k] * agg_delay[j]  # Add aggregated delay between workers
    latency_weight = 100
    fitness_value = obj_fn - latency_weight * total_latency
    return fitness_value

def initialize_population(pop_size, users_shape, workers_shape, x_start, y_start):
    """Generate initial population based on the starting points x_start and y_start."""
    population = []
    for _ in range(pop_size):
        # Start with the solution from the optimization problem as part of the population
        x = np.copy(x_start)
        y = np.copy(y_start)
        
        # Randomly mutate some individuals in the population
        if random.random() < 0.1:  # Mutation chance for diversity
            x[random.randint(0, users_shape-1), random.randint(0, workers_shape-1)] = 1 - x[random.randint(0, users_shape-1), random.randint(0, workers_shape-1)]
            y[random.randint(0, workers_shape-1), random.randint(0, workers_shape-1)] = 1 - y[random.randint(0, workers_shape-1), random.randint(0, workers_shape-1)]
        
        population.append((x, y))
    return population

def crossover(parent1, parent2):
    """Perform crossover between two parents to produce a child."""
    x1, y1 = parent1
    x2, y2 = parent2
    
    # Crossover on x (user-to-worker assignments)
    cross_point = random.randint(0, len(x1)-1)
    x_child = np.vstack((x1[:cross_point], x2[cross_point:]))
    
    # Crossover on y (worker-to-worker cooperation)
    y_child = np.copy(y1)
    if random.random() > 0.5:
        y_child = np.copy(y2)
    
    return x_child, y_child

def mutate(individual, mutation_rate=0.01):
    """Mutate an individual by flipping random bits in x or y."""
    x, y = individual
    for i in range(len(x)):
        for j in range(len(x[0])):
            if random.random() < mutation_rate:
                x[i, j] = 1 - x[i, j]
    
    for i in range(len(y)):
        for j in range(len(y[0])):
            if random.random() < mutation_rate:
                y[i, j] = 1 - y[i, j]
                
    return x, y

def genetic_algorithm(users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids, 
                      x_start, y_start, population_size=50, generations=10, mutation_rate=0.9):
    """Run GA to optimize x and y matrices starting from initial solution."""
    users_shape = len(users_out_of_range)
    workers_shape = len(workers)
    
    # Initialize population
    population = initialize_population(population_size, users_shape, workers_shape, x_start, y_start)
    
    # Iterate through generations
    for gen in range(generations):
        # Evaluate fitness for each individual
        fitness_scores = [(fitness_function(x, y, users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids), (x, y)) 
                          for (x, y) in population]
        fitness_scores.sort(reverse=True, key=lambda x: x[0])  # Sort by fitness
        
        # Selection: pick the top N individuals (elitism)
        elite_size = int(0.2 * population_size)
        new_population = [ind for _, ind in fitness_scores[:elite_size]]
        
        # Crossover to create new individuals
        while len(new_population) < population_size:
            parent1 = random.choice(new_population)
            parent2 = random.choice(new_population)
            child = crossover(parent1, parent2)
            new_population.append(child)
        
        # Mutation
        new_population = [mutate(ind, mutation_rate) for ind in new_population]
        
        population = new_population
        
        # Print best fitness in each generation
        print(f"Generation {gen}, Best Fitness: {fitness_scores[0][0]}")
    
    # Return the best solution found
    best_solution = fitness_scores[0][1]
    return best_solution

# Example usage
#selected_workers, selected_peers = genetic_algorithm(users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids, x_start, y_start)


from docplex.mp.model import Model
def optimization_problem(users_out_of_range, workers, next_delay_matrix, agg_delay, cpu_capacities, bids, warm_start_x=None, warm_start_y=None):
    assignmnet_model = Model('Assignment')

    users_shape = len(users_out_of_range)
    workers_shape = len(workers)

    # Define decision variables
    x = assignmnet_model.binary_var_matrix(users_shape, workers_shape, name="x")
    y = assignmnet_model.binary_var_matrix(workers_shape, workers_shape, name="y")
    z = assignmnet_model.binary_var_cube(users_shape, workers_shape, workers_shape, name="z")

    result = np.full(shape=(users_shape, workers_shape), fill_value=-1)
    result_peer = np.full(shape=(workers_shape, workers_shape), fill_value=-1)
    result_z = np.full(shape=(users_shape, workers_shape, workers_shape), fill_value=-1)

    selected_workers = np.full(shape=(users_shape), fill_value=-1).astype(int)
    selected_peers = []

    # -------- service_at_one_node -------------- #
    for a in range(users_shape):
        assignmnet_model.add_constraint(sum(x[a, i] for i in range(workers_shape)) <= 1)

    # -------- y_constraint ----------- #
    for i in range(workers_shape):
        assignmnet_model.add_constraint(y[i, i] == (sum(x[a, i] for a in range(users_shape)) >= 1))

    # -------- deadline constraint ----------------- #
    deadline = 500
    for j, w in enumerate(workers):
        assignmnet_model.add_constraint(
            sum(round(next_delay_matrix[j], 2) * x[i, j] for i in range(len(users_out_of_range))) 
              <= users_out_of_range[0].service.deadline,
            ctname=f'deadline_{j}'
        )

    # -------- symmetry and transitivity constraints -------- #
    for i in range(len(workers)):
        for j in range(len(workers)):
            if i != j:
                assignmnet_model.add_constraint(y[i, j] == y[j, i])

    for i in range(len(workers)):
        for j in range(len(workers)):
            for k in range(len(workers)):
                assignmnet_model.add_constraint(y[i, j] + y[j, k] <= 1 + y[i, k])

    # -------- z-constraint ----------------------- #
    for a, _ in enumerate(users_out_of_range):
        for i, _ in enumerate(workers):
            for j, _ in enumerate(workers):
                assignmnet_model.add_constraint(z[a, i, j] <= y[i, j] * x[a, i])
                assignmnet_model.add_constraint(z[a, i, j] >= y[i, j] + x[a, i] - 1)

    # Objective function
    obj_fn = sum(
        sum(z[a, i, i] * x[b, i] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b != a) +
        sum(z[a, i, j] * x[b, j] * (users_out_of_range[a].get_utility_user_user(users_out_of_range[b])) for b in range(users_shape) if b != a for j in range(workers_shape) if i != j)
        for a in range(users_shape) for i in range(workers_shape)
    )

    assignmnet_model.set_objective('max', obj_fn)

    # -------- Warm Start -------- #
    if warm_start_x is not None:
        for a in range(users_shape):
            for i in range(workers_shape):
                x[(a, i)].start = warm_start_x[a, i]  # Set warm start for x

    if warm_start_y is not None:
        for i in range(workers_shape):
            for j in range(workers_shape):
                y[(i, j)].start = warm_start_y[i, j]  # Set warm start for y

    # Optional settings for solving
    assignmnet_model.parameters.preprocessing.presolve.set(1)
    assignmnet_model.parameters.preprocessing.reduce.set(3)
    assignmnet_model.parameters.threads.set(4)
    assignmnet_model.parameters.mip.limits.cutsfactor.set(1)
    assignmnet_model.parameters.mip.tolerances.mipgap.set(0.0)  # Optional: To get the best possible solution


    # Solve the model
    solution = assignmnet_model.solve(log_output=True)

    for a in range(users_shape):
        for i in range(workers_shape):
            result[a][i] = x[(a, i)].solution_value
    for i in range(workers_shape):
        for j in range(workers_shape):
            result_peer[i][j] = y[(i, j)].solution_value
    for a in range(users_shape):
        for i in range(workers_shape):
            for j in range(workers_shape):
                result_z[a][i][j] = z[(a, i, j)].solution_value

    for a in range(users_shape):
        try:
            selected_workers[a] = np.where(result[a] == 1)[0][0]
        except:
            selected_workers[a] = -1

    for j in range(workers_shape):
        if np.where(result_peer[j] == 1)[0].size == 0:
            selected_peers.append(-1)
        else:
            selected_peers.append(list(np.where(result_peer[j] == 1)[0]))

    print("result", result)
    print("result_peer", result_peer)
    print("selected_peers", selected_peers)
    
    return selected_workers, selected_peers
