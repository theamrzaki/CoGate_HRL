import numpy as np
import copy


def _get_winning_workers(allocation,num_workers):
    allocated_workers = list(set([val for key,val in allocation[0].items() if val!=-1]))
    winning_workers = [1 if worker in allocated_workers else 0 for worker in range(num_workers)]
    return winning_workers

# Function to calculate the critical value for each winning worker
def calculate_critical_values(sim, allocation_fn):
    num_workers = len(sim.workers)
    bids = [w.bid for w in sim.workers] 
    allocation = allocation_fn(sim.users, sim.workers, sim) 
    critical_values = np.full(num_workers, np.inf)
    winning_workers = _get_winning_workers(allocation, num_workers)

    for i in range(num_workers):
        if winning_workers[i] == 1:  # Only calculate for winning workers
            low = bids[i]  # Initialize low bound to the current bid
            high = 1.1 * bids[i]  # Initialize high bound to twice the bid

            while high - low > 1e-3:  # Precision level
                mid = (low + high) / 2
                temp_workers = copy.deepcopy(sim.workers)
                temp_workers[i].bid = mid
                new_allocation = allocation_fn(sim.users, temp_workers, sim)
                new_winning_workers = _get_winning_workers(new_allocation, num_workers)

                if new_winning_workers[i] == 1:  # Still a winner
                    high = mid
                else:  # No longer a winner
                    low = mid

            critical_values[i] = high

    return critical_values
