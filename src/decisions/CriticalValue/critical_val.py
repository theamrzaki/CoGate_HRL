import numpy as np
import copy
import matplotlib.pyplot as plt

def _get_winning_workers(allocation):
    winning_workers = set()  # Use a set to avoid duplicates
    
    for cluster in allocation[1]:
        if len(cluster) > 1:  # Check if the cluster has more than one worker
            winning_workers.update(cluster)  # Add all workers in the cluster to the set
    return list(winning_workers)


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
    winning_workers = _get_winning_workers(allocation)

    for i in range(len(winning_workers)):
            low = bids[i]  # Initialize low bound to the current bid
            high = 2 * bids[i]  # Initialize high bound to twice the bid
            winning_worker_index =  winning_workers[i]
            while high - low > 1e-5:  # Precision level
                mid = (low + high) / 2
                temp_workers = copy.deepcopy(workers)
                temp_workers[i].bid = mid
                new_allocation = allocation_fn(sim.users, temp_workers, sim)
                new_winning_workers = _get_winning_workers(new_allocation)

                if winning_worker_index in new_winning_workers:  # Still a winner
                    high = mid
                else:  # No longer a winner
                    low = mid

            critical_values[winning_worker_index] = high

    return critical_values




def plot_truthfulness(sim, allocation_fn, worker_index=3):
    """
    Plot the utility of a worker based on bid deviations to evaluate truthfulness.
    """
    true_bid = sim.workers[worker_index].bid
    bid_deviations = np.linspace(0.1, 2.5, 10)
    utilities = []
    dev = [0.01,0.08]
    for deviation in [0.1,0.5,1,1.5,2,2.5,3,2.5,4,4.5,5]:#from 40 --> 8
        temp_workers = copy.deepcopy(sim.workers)
        temp_workers[worker_index].bid = deviation
        new_allocation = allocation_fn(sim.users, temp_workers, sim)
        new_critical_values = calculate_critical_values(temp_workers, sim, allocation_fn)
        payment = new_critical_values[worker_index]
        utility = payment - true_bid if payment < np.inf else 0
        utilities.append(utility)
        a=1

    plt.figure(figsize=(10, 6))
    plt.plot([0.1,0.5,1,1.5,2,2.5,3,3.5,4,4.5,5], utilities, label='Utility')
    plt.axvline(true_bid, color='r', linestyle='--', label='True Bid')
    plt.xlabel('Bid')
    plt.ylabel('Utility')
    plt.title('Fig. 6: Performance on Truthfulness')
    plt.legend()
    plt.grid(True)
    plt.show()
    print()