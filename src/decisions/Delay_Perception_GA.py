from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
import numpy as np
from sklearn.preprocessing import normalize
from jmetal.algorithm.singleobjective.genetic_algorithm import GeneticAlgorithm
from jmetal.operator import BinaryTournamentSelection, BitFlipMutation, SPXCrossover
from src.decisions.Problem_knapsack2d2obj.Knapsack2d_2objs import Knapsack2d_2objs
from jmetal.util.termination_criterion import StoppingByEvaluations


def _coverage_mask(users_out_of_range:list[user],workers:list[worker],total_delay,sim):
    mask = np.ones((len(users_out_of_range), len(workers))) 
    for i,u in enumerate(users_out_of_range):
        for j,w in enumerate(workers):
            value = 0
            if(delays.dist_between_2_devices(u,w) <= sim.comm_range_moving) and round(total_delay[i,j],2)!=0:
                pass
            else:
                mask[i][j] = -np.inf
    return mask

def _GA(workers:list[worker],users_out_of_range:list[user],total_delay,sim):
    total_delay = normalize(total_delay, axis=1, norm='l1')
    mask = _coverage_mask(users_out_of_range,workers,total_delay,sim)
    problem = Knapsack2d_2objs(
        number_of_users = len(users_out_of_range),
        number_of_workers = len(workers),
        profits = total_delay,
        mask = mask,
    )

    algorithm = GeneticAlgorithm(
        problem=problem,
        population_size=5,
        offspring_population_size=1,
        mutation=BitFlipMutation(probability=0.1),
        crossover=SPXCrossover(probability=0.8),
        selection=BinaryTournamentSelection(),
        termination_criterion=StoppingByEvaluations(max_evaluations=1000),
    )

    algorithm.run()
    subset = algorithm.get_result()

    print("Algorithm: {}".format(algorithm.get_name()))
    print("Problem: {}".format(problem.get_name()))
    print("Solution: {}".format(subset.variables))
    print("Fitness: {}".format(-subset.objectives[0]))
    print("Computing time: {}".format(algorithm.total_computing_time))
    print(f"Problem Maximum Capacity: {problem.capacity}")

    return subset.variables

def _diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]

    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            
            #--------total delay---------------#
            total_delay[i][j] = current_delay - next_delay
    
    return np.array(total_delay)

def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    for u in users:
        if first_offlading_done:
            out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
            if out_of_range:
                need_to_optimize = True
                users_out_of_range.append(u)
        else:
            need_to_optimize = True
            users_out_of_range.append(u)

    if need_to_optimize :
        total_delay = _diff_delay(users_out_of_range,workers)
        selected_workers = _GA(workers,users_out_of_range,total_delay,sim)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
        
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated
    return selected_workers_dict










