import numpy as np
import copy
import matplotlib.pyplot as plt

from assets import delays
from src.migration import log_redundancy_with_perception_intensity

def _get_winning_workers(allocation):
    winning_workers = set()  # Use a set to avoid duplicates
    
    for cluster in allocation[1]:
        if len(cluster) > 1:  # Check if the cluster has more than one worker
            winning_workers.update(cluster)  # Add all workers in the cluster to the set
    return list(winning_workers)

def _get_winning_workers_normal_offload(allocation):
    winning_workers = set()  # Use a set to avoid duplicates
    
    for worker_id in allocation[0].values():
        if worker_id != -1:  # Check if the cluster has more than one worker
            winning_workers.add(worker_id)  # Add all workers in the cluster to the set
    return list(winning_workers)

def _get_winning_users_normal_offload(allocation):
    winning_users = set()  # Use a set to avoid duplicates
    
    for u,worker_id in allocation[0].items():
        if worker_id != -1:  # Check if the cluster has more than one worker
            winning_users.add(u.id)  # Add all workers in the cluster to the set
    return list(winning_users)



def check_truthfulness(sim, allocation_fn):
    """
    Check if workers have no incentive to misrepresent their bids.
    :param sim: Simulation object containing workers and their bids.
    :param allocation_fn: Function used to allocate resources based on bids.
    :return: Boolean indicating if the auction mechanism is truthful.
    """
    num_workers = len(sim.workers)
    bids = [w.bid for w in sim.workers]
    
    for i in range(num_workers):
        true_bid = bids[i]
        for deviation in [true_bid * 0.9, true_bid * 1.1]:
            temp_workers = copy.deepcopy(sim.workers)
            temp_workers[i].bid = deviation
            new_allocation = allocation_fn(sim.users, temp_workers, sim)
            new_winning_workers = _get_winning_workers(new_allocation, num_workers)
            new_critical_values = calculate_critical_values(temp_workers,sim, allocation_fn)
            
            if new_winning_workers[i] == 1:  # If worker is still selected with deviation
                if new_critical_values[i] < true_bid:
                    print(f"Worker {i} can benefit from misrepresenting their bid.")
                    return False
    return True


# Function to calculate the critical value for each winning worker
def calculate_critical_values(workers,sim, allocation_fn):
    num_workers = len(workers)
    bids = [w.bid for w in workers] 
    allocation = allocation_fn(sim.users, workers, sim) 
    critical_values = np.full(num_workers, np.inf)
    winning_workers = _get_winning_workers_normal_offload(allocation)

    for i in range(len(winning_workers)):
            low = bids[i]  # Initialize low bound to the current bid
            high = 2 * bids[i]  # Initialize high bound to twice the bid
            winning_worker_index =  winning_workers[i]
            while high - low > 1e-1:  # Precision level
                mid = (low + high) / 2
                temp_workers = copy.deepcopy(workers)
                temp_workers[i].bid = mid
                new_allocation = allocation_fn(sim.users, temp_workers, sim)
                new_winning_workers = _get_winning_workers_normal_offload(new_allocation)

                if winning_worker_index in new_winning_workers:  # Still a winner
                    high = mid
                else:  # No longer a winner
                    low = mid

            critical_values[winning_worker_index] = high

    return critical_values


def plot_truthfulness(sim, allocation_fn, worker_index=1):
    """
    Plot the utility of a worker based on bid deviations to evaluate truthfulness.
    """
    true_bid = sim.workers[worker_index].bid
    utilities = []
    for deviation in [0.5,1,2,5,10,30,50]:#from 40 --> 8
        temp_workers = copy.deepcopy(sim.workers)
        temp_workers[worker_index].bid = deviation
        new_allocation = allocation_fn(sim.users, temp_workers, sim)
        new_critical_values = calculate_critical_values(temp_workers,sim, allocation_fn)
        payment = new_critical_values[worker_index]
        utility = payment - true_bid if payment < np.inf else 0
        utilities.append(utility)
        a=1

    font_size = 20

    plt.figure(figsize=(10, 6))
    plt.plot([0.5,1,2,5,10,30,50], utilities, label='Utility')
    plt.axvline(true_bid, color='r', linestyle='--', label='True Bid')

    # Set font sizes
    plt.xlabel('Bid', fontsize=font_size)
    plt.ylabel('Utility', fontsize=font_size)
    # Uncomment if title is needed
    # plt.title('Fig. 6: Performance on Truthfulness', fontsize=20)
    plt.legend(fontsize=font_size)
    plt.grid(True)

    # Adjust tick parameters for larger font size
    plt.xticks(fontsize=font_size)
    plt.yticks(fontsize=font_size)

    plt.savefig('sims/Auction_results/DoubleAuction/'+"truthfulness-worker"+'.pdf', format='pdf')
    plt.show()
    print()







def calculate_what_worker_receives(worker,sim,new_allocation):
    total_receive = 0
    for user,worker_id in new_allocation[0].items():
        if worker_id!=-1 and worker_id == worker.id:
            total_receive += (user.car_perception_range*10)
    total_receive *= worker.bid
    return total_receive

def plot_truthfulness_test(sim, allocation_fn, worker_index=1):
    """
    Plot the utility of a worker based on bid deviations to evaluate truthfulness.
    """
    max_worker_bid = max(w.bid for w in sim.workers) if sim.workers else 1
    max_user_payment = max(u.pay for u in sim.users) *len(sim.users)*max_worker_bid

    utilities = []
    for deviation in [0.1,0.2,0.5,1,2]:#from 40 --> 8
        temp_workers = copy.deepcopy(sim.workers)
        temp_workers[worker_index].bid = temp_workers[worker_index].cpuFreq * deviation
        new_allocation = allocation_fn(sim.users, temp_workers, sim)
        new_critical_values = calculate_critical_values(temp_workers,sim, allocation_fn)
        total_receive = calculate_what_worker_receives(temp_workers[worker_index],sim,new_allocation)
        payment = new_critical_values[worker_index]
        utility = (payment/max_worker_bid) - (total_receive/max_user_payment) if total_receive < np.inf else 0
        utilities.append(utility)
        a=1

    font_size = 20

    plt.figure(figsize=(10, 6))
    plt.plot([0.1,0.2,0.5,1,2], utilities, label='Utility')

    # Set font sizes
    plt.xlabel('Bid', fontsize=font_size)
    plt.ylabel('Utility', fontsize=font_size)
    # Uncomment if title is needed
    # plt.title('Fig. 6: Performance on Truthfulness', fontsize=20)
    plt.legend(fontsize=font_size)
    plt.grid(True)

    # Adjust tick parameters for larger font size
    plt.xticks(fontsize=font_size)
    plt.yticks(fontsize=font_size)

    #plt.savefig('sims/Auction_results/DoubleAuction/'+"truthfulness-worker"+'.pdf', format='pdf')
    plt.show()
    print()



def calculate_user_critical_FoV_values(users, sim, allocation_fn):
    """
    For each user, determine the critical value of their gain – 
    the smallest gain at which they are still selected (assigned to a worker).
    """
    num_users = len(users)
    gains = {u.id:u.car_perception_range for u in users}
    allocation = allocation_fn(users, sim.workers, sim)
    critical_values = {}
    winning_users = _get_winning_users_normal_offload(allocation)

    for i in range(len(winning_users)):
        user_idx = winning_users[i]
        low = 0  # User reports almost no gain
        high = gains[user_idx]  # Start with true gain

        while high - low > 1e-1:  # Precision level
            mid = (low + high) / 2
            temp_users = copy.deepcopy(users)
            for u in temp_users:
                if u.id==user_idx:
                    u.car_perception_range = mid

            delays.cars_within_sensor(temp_users,sim)
            new_allocation = allocation_fn(temp_users, sim.workers, sim)
            new_winning_users = _get_winning_users_normal_offload(new_allocation)

            if user_idx in new_winning_users:  # Still a winner
                high = mid
            else:  # No longer a winner
                low = mid

        critical_values[user_idx] = high

    return critical_values


def plot_user_truthfulness_with_feature(sim, allocation_fn, user_index=23, feature_name="fov_overlap"):
    """
    Plot the utility of a user by varying the feature that influences gain (e.g., FoV overlap),
    to evaluate truthfulness in a system where gain is computed, not reported.
    """
    # Store the original feature to restore later
    feature_values = [1,5,10,15,20] 
    utilities = []
    user_id = 47
    location_of_user_id_in_allocation = 4
    for feature_val in feature_values:
        temp_users = copy.deepcopy(sim.users)        
        for u in temp_users:
            if u.id == user_id:
                u.car_perception_range = feature_val
                break
        # Update the gain matrix based on new feature values
        delays.cars_within_sensor(temp_users,sim)

        # Run auction and calculate payment
        allocation = allocation_fn(temp_users, sim.workers, sim)
        critical_values = calculate_user_critical_FoV_values(temp_users, sim, allocation_fn)
        if len(critical_values)>0 and user_id in critical_values.keys():
            payment = critical_values[user_id]*10
        else:
            payment = 0
        max_user_payment = max(u.pay for u in temp_users) 
        max_shared_interest_i = sum(
            u.get_utility_user_user(temp_users[k])
            for k in range(len(temp_users)) if location_of_user_id_in_allocation != k
        )
        shared_interest_i = sum(
            allocation[-1][location_of_user_id_in_allocation, j] * allocation[-1][k, j] * u.get_utility_user_user(temp_users[k])
            for j in range(len(sim.workers))
            for k in range(len(allocation[-1])) if location_of_user_id_in_allocation != k
        )
        # Compute utility = gain - payment
        # dont use the real world gain, ise
        utility = (shared_interest_i)/max_shared_interest_i - (payment)/max_user_payment if payment < np.inf else 0
        utilities.append(utility)

    # Plot
    font_size = 20
    plt.figure(figsize=(10, 6))
    plt.plot([1,5,10,15,20] , utilities, marker='o', label='Utility')
    plt.axhline(0, color='gray', linestyle='--', linewidth=0.8)
    plt.xlabel('Field-Of-View (FoV)', fontsize=font_size)
    plt.ylabel('Utility', fontsize=font_size)
    plt.legend(fontsize=font_size)
    plt.grid(True)
    plt.xticks(fontsize=font_size)
    plt.yticks(fontsize=font_size)
    plt.savefig('sims/Auction_results/DoubleAuction/'+"truthfulness-user"+'.pdf', format='pdf')
    plt.show()
    a=1

def plot_individual_rationality(sim, allocation_fn):
    """
    Plot the bids and payments for workers to evaluate individual rationality.
    """
    allocation = allocation_fn(sim.users, sim.workers, sim)
    critical_values = calculate_critical_values(sim.workers, sim, allocation_fn)
    bids = [w.bid for w in sim.workers]

    plt.figure(figsize=(10, 6))
    x = np.arange(len(sim.workers))  # the label locations
    width = 0.35  # the width of the bars
    fontsize = 15
    # Plotting
    fig, ax = plt.subplots(figsize=(10, 6))  # Adjusted figure size for clarity
    bars1 = ax.bar(x - width / 2, bids, width, label='Bids', color='orange')
    bars2 = ax.bar(x + width / 2, critical_values, width, label='Payments', color='blue')

    # Add labels, title, and legend with fontsize
    ax.set_xlabel('Workers', fontsize=fontsize)
    ax.set_ylabel('Amount', fontsize=fontsize)
    # Uncomment if the title is needed
    # ax.set_title('Fig. 7: Performance on Individual Rationality', fontsize=20)
    ax.set_xticks(x)
    ax.set_xticklabels(['Worker 1', 'Worker 2', 'Worker 3', 'Worker 4'], fontsize=fontsize)
    ax.legend(loc='lower left', fontsize=fontsize)

    # Add value labels on top of bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{height:.2f}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom',
                        fontsize=fontsize)  # Font size for the annotations

    # Adjust tick parameters for larger font size
    plt.xticks(fontsize=fontsize)
    plt.yticks(fontsize=fontsize)

    # Adjust layout for better spacing
    plt.tight_layout()
    plt.savefig('sims/Auction_results/Auction/'+"individual_rationality"+'.pdf', format='pdf')
    plt.show()
