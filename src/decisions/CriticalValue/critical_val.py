import numpy as np
import copy


def _get_winning_workers(allocation,num_workers):
    allocated_workers = list(set([val for key,val in allocation[0].items() if val!=-1]))
    winning_workers = [1 if worker in allocated_workers else 0 for worker in range(num_workers)]
    return winning_workers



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
    winning_workers = _get_winning_workers(allocation, num_workers)

    for i in range(num_workers):
        if winning_workers[i] == 1:  # Only calculate for winning workers
            low = bids[i]  # Initialize low bound to the current bid
            high = 2 * bids[i]  # Initialize high bound to twice the bid

            while high - low > 1e-3:  # Precision level
                mid = (low + high) / 2
                temp_workers = copy.deepcopy(workers)
                temp_workers[i].bid = mid
                new_allocation = allocation_fn(sim.users, temp_workers, sim)
                new_winning_workers = _get_winning_workers(new_allocation, num_workers)

                if new_winning_workers[i] == 1:  # Still a winner
                    high = mid
                else:  # No longer a winner
                    low = mid

            critical_values[i] = high

    return critical_values
