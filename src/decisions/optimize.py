#!/usr/bin/python
# ---------------------------------------------------------------------------
# File: diet.py
# Version 20.1.0
# ---------------------------------------------------------------------------
# Licensed Materials - Property of IBM
# 5725-A06 5725-A29 5724-Y48 5724-Y49 5724-Y54 5724-Y55 5655-Y21
# Copyright IBM Corporation 2009, 2020. All Rights Reserved.
#
# US Government Users Restricted Rights - Use, duplication or
# disclosure restricted by GSA ADP Schedule Contract with
# IBM Corp.
# ---------------------------------------------------------------------------
"""Reads data for a dietary problem, builds the model, and solves it.

Input data:
foodmin[j]          minimum amount of food j to use
foodmax[j]          maximum amount of food j to use
cost[j]             cost for one unit of food j
nutrmin[i]          minimum amount of nutrient i
nutrmax[i]          maximum amount of nutrient i
nutrPer[i][j]       nutrition amount of nutrient i in food j

Modeling variables:
buy[j]              amount of food j to purchase

Objective:
minimize sum(j) buy[j] * cost[j]

Constraints:
forall foods i: nutrmin[i] <= sum(j) buy[j] * nutrper[i][j] <= nutrmax[j]

Options:
- build the model by column, rather than by row
- restrict to selecting integral food quantities
- create a multi-objective model

See the usage message for more details.
"""
import sys

import cplex
from entities.type import Worker_Type,Constraints
#from cplex.exceptions import CplexSolverError
from src.decisions.inputdata import read_dat_file

from entities.user import user
from entities.worker import worker
from assets import delays
import numpy as np
from docplex.mp.model import Model
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker
class ProbData():
    """A class to store problem data."""

    def __init__(self, filename):

        # Read in the data from diet.dat.
        (self.food_cost, self.food_min, self.food_max, self.nutr_min,
         self.nutr_max, self.nutr_per) = read_dat_file(filename)

        # Check data consistency.
        if (len(self.food_cost) != len(self.food_min) or
                len(self.food_cost) != len(self.food_max) or
                len(self.nutr_min) != len(self.nutr_max) or
                len(self.nutr_min) != len(self.nutr_per)):
            print("ERROR: Data file '%s' contains inconsistent data\n" %
                  filename)
            raise Exception("data file error")

        for np in self.nutr_per:
            if len(self.food_cost) != len(np):
                print("ERROR: Data file '%s' contains inconsistent data\n" %
                      filename)
                raise Exception("data file error")


def use_integral_variables(prob, varind):
    """Require that foods are purchased/used in integral quantities.

    This will convert the model into a MIP.
    """
    prob.variables.set_types(
        [(ind, prob.variables.type.integer)
         for ind in varind])


def add_second_objective(prob, varind):
    """Add another objective to maximize the number of foods selected.

    This should improve the variety in the diet.
    """
    nvars = len(varind)

    # Create binary variables for each food.
    binvars = list(prob.variables.add(
        lb=[0.0] * nvars,
        ub=[1.0] * nvars,
        types=['B'] * nvars,
        names=['b' + str(j) for j in range(nvars)]))

    # Add indicator constraints that force the binary variables to 1 if
    # a food is purchased/used.
    indvars = list(prob.indicator_constraints.add_batch(
        lin_expr=[[[ind], [1.0]] for ind in varind],
        sense='L' * nvars,
        rhs=[0.0] * nvars,
        indvar=binvars,
        complemented=[1] * nvars,
        name=['i' + str(j) for j in range(nvars)],
        indtype=[prob.indicator_constraints.type_.iff] * nvars))

    # Create a second objective. By default, we always have one
    # objective.
    prob.multiobj.set_num(2)

    # Set the objective name of the second objective (0-indexed).
    prob.multiobj.set_name(1, "number of foods")

    # Set the objective function for the second objective (0-indexed) to
    # maximize the sum of the binary variables.
    prob.multiobj.set_linear(1, [(ind, 1.0) for ind in binvars])

    # Use a negative weight to maximize the second objective. The
    # objective senses of all objective functions must match. Hence, we
    # have to formulate max(sum) as min(-sum).
    prob.multiobj.set_weight(1, -1.0)

    # Adjust priorities, we want to optimize the first objective
    # first so we give it a higher priority.
    prob.multiobj.set_priority(0, 2)
    prob.multiobj.set_priority(1, 1)

    # Allow some small degradation in the first objective.
    prob.multiobj.set_abstol(0, 0.5)


def populate_by_row(prob, data):
    """Generate the problem by row.

    Returns the indices of the variables created.
    """
    users = len(data)
    workers = len(data[0])
    lower_bound = [ [0.0]  *len(range(workers)) for i in range(users)]
    upper_bound = [ [1.0]*len(range(workers)) for i in range(users)]

    # We want to minimize costs.
    prob.objective.set_sense(prob.objective.sense.maximize)

    # Set the objective name.
    prob.objective.set_name("cost")

    # Add variables
    varnames = []
    for i in range(users):
        inner_vars = []
        for j in range(workers):
            inner_vars.append("x" + str(i)+ str(j))
        varnames.append(inner_vars)
    varind = list(prob.variables.add(obj=np.array(data).flatten().tolist(),
                                     lb=np.array(lower_bound).flatten().tolist(),
                                     ub=np.array(upper_bound).flatten().tolist(),
                                     names=np.array(varnames).flatten().tolist()))
    
    ## Add constraints to specify limits for each of the nutrients. Notice
    ## that we utilize ranged constraints here.
    #rownames = ["r" + str(j) for j in range(nnutrients)]
    #prob.linear_constraints.add(
    #    lin_expr=[[varind, data.nutr_per[n]] for n in range(nnutrients)],
    #    senses=["R"] * nnutrients,
    #    rhs=[data.nutr_min[n] for n in range(nnutrients)],
    #    range_values=[data.nutr_max[n] - data.nutr_min[n]
    #                  for n in range(nnutrients)],
    #    names=rownames)
    
    return varind



def print_multiobj_info(prob, subprob, info, what):
    """Print multi-objective solution info."""
    try:
        # Temporarily turn off the error stream to prevent expected
        # errors from being shown in the output.
        prob.set_error_stream(None)
        val = str(prob.solution.multiobj.get_info(subprob, what))
    except CplexSolverError:
        val = "---"
    finally:
        # Restore the error stream.
        prob.set_error_stream(sys.stderr)
    print("    {0}: {1}".format(info[what], val))


def print_solution_stats(prob):
    """Print multi-objective solution statistics."""
    num = prob.solution.multiobj.get_num_solves()
    float_info = prob.solution.multiobj.float_info
    int_info = prob.solution.multiobj.int_info
    long_info = prob.solution.multiobj.long_info
    for i in range(num):
        prio = prob.solution.multiobj.get_info(i, int_info.priority)
        print("subproblem {0} [priority {1}]:".format(i, prio))
        for info, what in ((int_info, int_info.error),
                           (int_info, int_info.status),
                           (float_info, float_info.time),
                           (float_info, float_info.dettime),
                           (long_info, long_info.num_iterations),
                           (float_info, float_info.objective),
                           (float_info, float_info.best_objective),
                           (long_info, long_info.num_nodes),
                           (long_info, long_info.num_nodes_left)):
            print_multiobj_info(prob, i, info, what)


def __optimization_problem(total_delay):
    # Create CPLEX object.
    prob = cplex.Cplex()

    # Populate the problem by row or column.
    varind = populate_by_row(prob, total_delay)

    # Restrict the decision variables to take integral values.
    use_integral_variables(prob, varind)

    # Create a second objective.
    if False:
        add_second_objective(prob, varind)

    # Write the model to LP format.
    prob.write("diet.py.lp")

    # Solve the problem.
    if False:
        # Set multi-objective display level to "detailed".
        prob.parameters.multiobjective.display.set(
            prob.parameters.multiobjective.display.values.detailed)

        # Purely for demonstrative purposes, set global and local limits
        # using parameter sets.

        # First, set the global deterministic time limit.
        prob.parameters.dettimelimit.set(60000)

        # Second, create a parameter set for each priority.
        ps1 = prob.create_parameter_set()
        ps2 = prob.create_parameter_set()

        # Set the local deterministic time limits. Optimization will stop
        # whenever either the global or local limit is exceeded.
        ps1.add(prob.parameters.dettimelimit, 50000)
        ps2.add(prob.parameters.dettimelimit, 25000)

        # Optimize the multi-objective problem and apply the parameter
        # sets that were created above. The parameter sets are used
        # one-by-one by each optimization.
        prob.solve([ps1, ps2])
    else:
        prob.solve()

    numrows = prob.linear_constraints.get_num()
    numcols = prob.variables.get_num()

    solution = prob.solution

    # Print the solution status.
    print()
    print("Solution status = {0}: {1}".format(
        solution.get_status(),
        solution.get_status_string()))

    # Print the objective value(s).
    if False:
        for ind in range(prob.multiobj.get_num()):
            print("Objective value {0} ({1}) = {2}".format(
                ind,
                prob.multiobj.get_names(ind),
                solution.multiobj.get_objective_value(ind)))
        print()

        print_solution_stats(prob)
    else:
        print("Objective value = ", solution.get_objective_value())
    print()

    # Print the solution values.
    x = solution.get_values(varind)
    #for j, val in enumerate(x):
    #    print("Buy %d = %17.10g" % (j, val))



def optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,sim):
    assignmnet_model = Model('Assignment')

    users_shape   = total_delay.shape[0]
    workers_shape = total_delay.shape[1]

    x = assignmnet_model.binary_var_matrix(users_shape,
                                           workers_shape,
                                           name="x")

    result = np.zeros(shape=(users_shape,workers_shape))
    selected_workers = np.zeros(shape=(users_shape))
    selected_workers = selected_workers.astype(int)

    #--------service_at_one_node--------------#
    assignmnet_model.add_constraints((sum(x[i,j] for j in range(workers_shape)) == 1
                                    for i in range(users_shape)),
                                    names = 'service_at_one_node')
    
    #--------direction constraint--------------#
    if Constraints.dir_vel in sim.constraints:
        for i,u in enumerate(users_out_of_range):
            for j,w in enumerate(workers):
                if w.Worker_Type == Worker_Type.Moving:
                    if round(total_delay[i,j],2)!=0:
                        assignmnet_model.add_constraint(x[i,j]*(u.dir.value - w.dir.value) == 0 )
    
    
    #--------relative velocity constraint--------------#
    if Constraints.dir_vel in sim.constraints:
        for i,u in enumerate(users_out_of_range):
            for j,w in enumerate(workers):
                if w.Worker_Type == Worker_Type.Moving:
                    if round(total_delay[i,j],2)!=0:
                        assignmnet_model.add_constraint(x[i,j]*(abs(u.speed - w.speed)) <= sim.vel_thr )
    

    #-----communication range constraint-------#
    if Constraints.range in sim.constraints:
        for i,u in enumerate(users_out_of_range):
            for j,w in enumerate(workers):
                if round(total_delay[i,j],2)!=0:
                    assignmnet_model.add_constraint(x[i,j]*delays.dist_between_2_devices(u,w) <= sim.comm_range_moving )
    
    #-----deadline constraint-----------------#
    if Constraints.deadline in sim.constraints:
        for i,u in enumerate(users_out_of_range):
            for j,w in enumerate(workers):
                if round(total_delay[i,j],2)!=0:
                    sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape))
                    vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)

                    assignmnet_model.add_constraint(
                                delays.transmission_delay(u,w)+
                                ( 
                                    (users_out_of_range[i].service.computation_intensity * (sum_of_users_at_worker + vehicle_list_not_in_optimization)
                                                        / 
                                    (converters.Ghz_cyclepersec(workers[j].cpuFreq)))
                                    *1000
                                )
                        <= u.service.deadline
                    )
    


    obj_fn = sum(round(total_delay[i,j],2)*x[i,j] for i in range(users_shape) for j in range(workers_shape))
    Cooperative_Perception = sum(x[i,j] for i in range(users_shape) for j in range(workers_shape))

    priorities=sim.priorities
    weights=[sim.weights["alpha"],sim.weights["beta"]]
    assignmnet_model.set_multi_objective('max',[obj_fn,Cooperative_Perception],priorities,weights)
    #assignmnet_model.set_objective('max',obj_fn)

    #if first_offlading_done:
    #    #assignmnet_model.print_information()
    #    output = assignmnet_model.export_as_lp_string()
    #    f = open("demofile2.txt", "w")
    #    f.write(output)
    #    f.close()

    solution = assignmnet_model.solve()
    #print(solution)
    for i in range(users_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i,j)].solution_value
    
    for i in range(users_shape):
        selected_workers[i] = np.where(result[i]==1)[0][0]

    return selected_workers

def diff_delay(users:list[user],workers:list[worker]):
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
        total_delay = diff_delay(users_out_of_range,workers)
        selected_workers = optimization_problem(users_out_of_range,workers,total_delay,sim)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
        
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated
    return selected_workers_dict
