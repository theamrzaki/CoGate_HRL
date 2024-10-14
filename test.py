from collections import Counter
import numpy as np

# Given data
actions = [3, 0, 5, 0, 5, 2, 5, 3, 5, 1, 3, 3, 6, 2, 1, 5, 0, 6, 6, 6]  # 20 users, 6 workers, '6' means no offloading
worker_capabilities = [2, 2, 2, 3, 3, 2]  # Worker capacities
delays = [0.45, 0.3, 0.3, 0.4, 0.0, 0.75]  # Delays for each worker

# We exclude users who don't offload (marked by '6')
valid_actions = [action for action in actions if action != 6]

# Calculate the current load for each worker based on valid actions
current_loads = np.bincount(valid_actions, minlength=6)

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
    amended_actions = actions.copy()
    
    # Find indices of users assigned to worker_from
    user_indices = [i for i, a in enumerate(amended_actions) if a == worker_from]
    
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

def _computation_delay(num_users_coop, capacity):
    """
    Calculate the computation delay based on the number of cooperative users and worker capacity.
    """
    comp_req = 3e8  # constant for now
    delay = (num_users_coop * comp_req) / (capacity * 1e9)
    return delay

def _get_delays(actions, capabilities):
    """
    Get the computation delays for each worker based on the current actions and their capabilities.
    """
    usage_list = Counter(actions)
    delay_list = []
    for i, c in enumerate(capabilities):
        num_users_at_worker = usage_list[i]
        delay = _computation_delay(num_users_at_worker, c)
        delay_list.append(delay)
    return delay_list

def remove_exceeding_users(actions, capabilities, deadline):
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

deadline = 0.3
# Test the greedy amend function
amended_actions = greedy_amend(actions, current_loads, worker_capabilities)

# Remove users exceeding the deadline
final_actions = remove_exceeding_users(amended_actions, worker_capabilities, deadline)

# Display results
print("Original Actions (User-to-Worker):", actions, "Delay:", _get_delays(actions, worker_capabilities))
print("Amended Actions (User-to-Worker):", amended_actions, "Delay:", _get_delays(amended_actions, worker_capabilities))
print("Final Actions after User Removal (User-to-Worker):", final_actions, "Delay:", _get_delays(final_actions, worker_capabilities))
