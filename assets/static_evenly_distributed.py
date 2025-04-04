import random
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np

from entities.worker    import worker
from entities.type import Worker_Type
from assets.helpers    import map,saver_loader





def add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE,cpuFreq_limit,power_static,rands,bids):
    new_workers = []

    coords =   [(482.39,517.26),  
                (483.21,489.33), 
                (483.21,489.33),  
                (483.21,489.33)]
    id = len(workers)
    low = cpuFreq_limit[0]
    high= cpuFreq_limit[1]
    #cpu_pattern = [low,low,high,high]

    cpu_patterns = {
        (2, 3): [[2, 2, 2, 3], [2, 2, 3, 3], [2, 3, 3, 3]],
        (3, 4): [[3, 3, 3, 4], [3, 3, 4, 4], [3, 4, 4, 4]],
        (4, 5): [[4, 4, 4, 5], [4, 4, 5, 5], [4, 5, 5, 5]],
        (5, 6): [[5, 5, 5, 6], [5, 5, 6, 6], [5, 6, 6, 6]],
        (6, 7): [[6, 6, 6, 7], [6, 6, 7, 7], [6, 7, 7, 7]],
        (7, 8): [[7, 7, 7, 8], [7, 7, 8, 8], [7, 8, 8, 8]]
    }

    cpu_patterns = {
        (2, 3): [
            [2, 2, 2, 2, 2, 2, 2, 3],
            [2, 2, 2, 2, 2, 2, 3, 3],
            [2, 2, 2, 2, 2, 3, 3, 3],
            [2, 2, 2, 2, 3, 3, 3, 3],
        ],
        (3, 4): [
            [3, 3, 3, 3, 3, 3, 3, 4],
            [3, 3, 3, 3, 3, 3, 4, 4],
            [3, 3, 3, 3, 3, 4, 4, 4],
            [3, 3, 3, 3, 4, 4, 4, 4],
        ],
        (4, 5): [
            [4, 4, 4, 4, 4, 4, 4, 5],
            [4, 4, 4, 4, 4, 4, 5, 5],
            [4, 4, 4, 4, 4, 5, 5, 5],
            [4, 4, 4, 4, 5, 5, 5, 5],
        ],
        (5, 6): [
            [5, 5, 5, 5, 5, 5, 5, 6],
            [5, 5, 5, 5, 5, 5, 6, 6],
            [5, 5, 5, 5, 5, 6, 6, 6],
            [5, 5, 5, 5, 6, 6, 6, 6],
        ],
        (6, 7): [
            [6, 6, 6, 6, 6, 6, 6, 7],
            [6, 6, 6, 6, 6, 6, 7, 7],
            [6, 6, 6, 6, 6, 7, 7, 7],
            [6, 6, 6, 6, 7, 7, 7, 7],
        ],
        (7, 8): [
            [7, 7, 7, 7, 7, 7, 7, 8],
            [7, 7, 7, 7, 7, 7, 8, 8],
            [7, 7, 7, 7, 7, 8, 8, 8],
            [7, 7, 7, 7, 8, 8, 8, 8],
        ],
    }

    cpu_patterns = cpu_patterns[(low, high)]

    #cpu_patterns = generate_patterns(low = cpuFreq_limit[0], high= cpuFreq_limit[1], num_workers=len(coords) )
    #random.shuffle(cpu_patterns)
    #low = cpuFreq_limit[0]
    #high = cpuFreq_limit[1]
    random.shuffle(cpu_patterns)
    cpu_patterns_selected = cpu_patterns[0]
    for i,h in enumerate(coords):
        cpu_selected = cpu_patterns_selected[id]  #cpu_patterns_selected[id]
        """
            if the selected cpu -> max
                then bid -> max 
        """
        if cpu_selected == max(cpuFreq_limit):
            bid_selected = max(bids)
        else:
            bid_selected = min(bids)
        greedy_factor = random.choice([0.01,0.08])
        bid_selected += greedy_factor
        w = worker(id=id,cpuFreq=cpu_selected  ,ram=64,upBw=150,downBw=150,power=power_static,comm_range = CLOUDLET_COVERAGE,Worker_Type_=Worker_Type.static,bid=bid_selected)
        w.update_x_y(h[0],h[1])
        new_workers.append(w)
        id+=1

    
    #fig, ax = plt.subplots()
    #for w in new_workers:
    #    ax.scatter(w.x,w.y,color='red')
    #for w in workers:
    #    ax.scatter(w.x,w.y,color='green')
    ###plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/workers_evenly_distributed.pdf')
    #for u in users:
    #    ax.scatter(u.x,u.y,color='blue')
    #plt.show()
    
    return new_workers
    

import itertools

def generate_patterns(low, high, num_workers):
    """
    Generate patterns of worker capacities.
    
    Args:
    low (int): The lower limit for worker capacity.
    high (int): The upper limit for worker capacity.
    num_workers (int): The total number of workers.
    
    Returns:
    List[List[int]]: A list of patterns with capacities constrained between low and high.
    """
    patterns = []

    # Create a range of values from low to high
    values = [low, high]
    
    # Generate combinations for different patterns
    for r in range(1, num_workers + 1):
        for combination in itertools.combinations_with_replacement(values, r):
            # Ensure the pattern length matches the number of workers
            if len(combination) <= num_workers:
                # Create a pattern with the right number of workers
                pattern = list(combination) + [low] * (num_workers - len(combination))
                patterns.append(pattern)
                
                # Sort the pattern to allow for fair distribution
                patterns.append(sorted(pattern))
                
    # Filter unique patterns
    unique_patterns = list(set(tuple(p) for p in patterns))
    
    # Return unique patterns as a list of lists
    return [list(p) for p in unique_patterns]
