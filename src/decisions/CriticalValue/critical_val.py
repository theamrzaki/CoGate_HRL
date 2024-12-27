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
    utilities = []
    for deviation in [0.1,0.5,1,1.5,2,2.5,3,2.5,4,4.5,5]:#from 40 --> 8
        temp_workers = copy.deepcopy(sim.workers)
        temp_workers[worker_index].bid = deviation
        new_allocation = allocation_fn(sim.users, temp_workers, sim)
        new_critical_values = calculate_critical_values(temp_workers, sim, allocation_fn)
        payment = new_critical_values[worker_index]
        utility = payment - true_bid if payment < np.inf else 0
        utilities.append(utility)
        a=1

    font_size = 20

    plt.figure(figsize=(10, 6))
    plt.plot([0.1, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5], utilities, label='Utility')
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

    plt.savefig('sims/Auction_results/Auction/'+"truthfulness"+'.pdf', format='pdf')
    plt.show()
    print()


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
