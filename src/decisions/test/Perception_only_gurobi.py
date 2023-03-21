import numpy as np
import gurobipy as gp
from gurobipy import GRB
import operator

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters


def optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,next_delay_matrix,first_offlading_done,sim):
    assignmnet_model = gp.Model("diet")

    users_shape   = total_delay.shape[0]
    workers_shape = total_delay.shape[1]

    x = assignmnet_model.addVars(users_shape, workers_shape, vtype=GRB.BINARY, name='x')
    
    y = assignmnet_model.addVars(workers_shape, name='y')

    result = np.full(shape=(users_shape,workers_shape),fill_value=-1)
    selected_workers = np.full(shape=(users_shape),fill_value=-1)
    selected_workers = selected_workers.astype(int)

    #--------service_at_one_node--------------#
    assignmnet_model.addConstrs((sum(x[i,j] for j in range(workers_shape)) <= 1
                                    for i in range(users_shape)), "service_at_one_node")
    
    
    for j,w in enumerate(workers):
            assignmnet_model.addConstr(
                        sum(x[i,j] for i,u in enumerate(users_out_of_range))  == y[j]
                        ,
                        'deadline'
            )
    #assignmnet_model.addConstrs((sum(x[i,j] for i in range(users_shape)) == y[j]
    #                                for j in range(workers_shape)), "slack")


    #--------perception_constraint-----------#
    #for i,u in enumerate(users_out_of_range):
    #    for j,w in enumerate(workers):
    #            sum_of_users_at_worker = sum(x[i,j] for i in range(users_shape)) 
    #            vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)
    #
    #            assignmnet_model.add_constraint((sum_of_users_at_worker) + (1-x[i,j])*2*2 >= 2)
    
      

    #-----communication range constraint-------#
    #if Constraints.range in sim.constraints:
    #    for i,u in enumerate(users_out_of_range):
    #        for j,w in enumerate(workers):
    #                assignmnet_model.addConstr(x[i,j]*delays.dist_between_2_devices(u,w) <= sim.comm_range_moving )
    

    ##-----deadline constraint-----------------#
    for j,w in enumerate(workers):
            assignmnet_model.addConstr(
                        sum(round(next_delay_matrix[i,j],2)*x[i,j] for i,u in enumerate(users_out_of_range))  <= users_out_of_range[0].service.deadline
                        ,
                        'deadline'
            )
    


    #obj_fn = sum(round(total_delay[i,j],2)*x[i,j] for i in range(users_shape) for j in range(workers_shape))
    #least_bags = sum((sum(x[i,j] for i in range(users_shape) ) for j in range(workers_shape))/(sum(x[i,j] for i in range(users_shape) ) for j in range(workers_shape)))
    #Cooperative_Perception = sum(
    #     (sum((w.getCapacity() - sum(x[i,j] for i in range(users_shape))) )
    #      /
    #      (sum(x[i,j] for i in range(users_shape) )))
    #        for j in range(workers_shape)
    #        )
    Cooperative_Perception = sum(
         ((w.getCapacity() - sum(x[i,j] for i in range(users_shape))) 
          /
          (y[j]))
            for j in range(workers_shape)
            )


    
    #Cooperative_Perception = sum((w.getCapacity() - sum(x[i,j] for i in range(users_shape))) for j,w in enumerate(workers) )

    #priorities=[1,2]
    #weights=[sim.weights["alpha"],sim.weights["beta"]]
    #assignmnet_model.set_multi_objective('max',[Cooperative_Perception])
    assignmnet_model.setObjective(Cooperative_Perception, GRB.MINIMIZE)
    #assignmnet_model.set_objective('min',Cooperative_Perception)

    #if first_offlading_done:
     #assignmnet_model.print_information()
    #output = assignmnet_model.export_as_lp_string()
    #f = open("demofile2.txt", "w")
    #f.write(output)
    #f.close()
#
    assignmnet_model.optimize()

    for i in range(users_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i,j)].X
    
    for i in range(users_shape):
        try:
            selected_workers[i] = np.where(result[i]==1)[0][0]
        except: #if not found #TODO we can find a better condition
            selected_workers[i] = -1

    return selected_workers


def diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]
    next_delay_matrix = [ [0.0]*len(workers) for i in users]
    dec_percentage = [ [0.0]*len(workers) for i in users]
    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay
        current_power = current_worker.get_energy_used()

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            next_power = w.get_energy_used()
            next_delay_matrix[i][j] = next_delay

            #--------total delay---------------#
            total_delay[i][j] = (current_delay - next_delay)# + 20*(current_power-next_power)
            #if current_worker.Worker_Type == Worker_Type.static and w.Worker_Type == Worker_Type.Moving:
            dec_percentage[i][j] = (total_delay[i][j] / current_delay) * 100
                #if dec_percentage < 70:
                #    total_delay[i][j]=-100
                #else:
                #    print(dec_percentage)

                #print(dec_percentage)
    return np.array(total_delay), np.array(next_delay_matrix),np.array(dec_percentage)

def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    selected_workers_dist_dict = {}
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
    if need_to_optimize :
        """
        workers_cap = {}
        workers_cap_test = {}
        original_cap = {}
        new_users_for_workers = {}
        old_users_for_workers = {}
        selected_workers_dist = []
        users_on_workers = {}
        for w in workers:
            new_users_for_workers[w] = 0
            old_users_for_workers[w] = len([u for u in w.vehicle_list if u not in users_out_of_range])
            available_cpu = converters.Ghz_cyclepersec(w.cpuFreq)- (old_users_for_workers[w]*2e8)
            workers_cap[w]  = int((5 * available_cpu) /2e8)
            workers_cap_test[w]  = int((5 * available_cpu) /2e8)
            original_cap[w] = int((5 * converters.Ghz_cyclepersec(w.cpuFreq)) /2e8)
            users_on_workers[w] = len([u for u in w.vehicle_list if u not in users_out_of_range]) 
        for u in users_out_of_range:
             selected_workers.append(-1)
             selected_workers_dist.append(0)
                
        for i,u in enumerate(users_out_of_range):
            workers_cap_sorted_list = sorters.sort_dict_by_value(workers_cap)
            workers_cap_sorted_list.reverse() #to get highest capacity first 
            workers_cap_sorted_list_workers = sorters.sort_list_by_dict([a[0] for a in workers_cap_sorted_list],users_on_workers )
            workers_cap_sorted_highest_cap_highest_usage = []
            for worker in workers_cap_sorted_list_workers:
                 workers_cap_sorted_highest_cap_highest_usage.append((worker,[item[1] for item in workers_cap_sorted_list if item[0].id==worker.id][0]))
            for worker in workers_cap_sorted_highest_cap_highest_usage:   
                if  delays.dist_between_2_devices(u,worker[0]) <= sim.comm_range_moving and users_on_workers[worker[0]] < (workers_cap[worker[0]]):
                    selected_workers[i] = worker[0].id
                    selected_workers_dist[i] = delays.dist_between_2_devices(u,worker[0]) 
                    #if new_users_for_workers[worker[0]]+1 > workers_cap[worker[0]]-1:
                    #    print("eeeeer")
                    workers_cap[worker[0]] -= 1
                    users_on_workers[worker[0]] += 1

                    break
        """
        #for k,v in original_cap.items():
        #    if new_users_for_workers[k] > original_cap[k]-old_users_for_workers[k]:
        #        print("error")
        #        print(workers_cap)
        
        
        total_delay,next_delay_matrix,dec_percentage = diff_delay(users_out_of_range,workers)
        selected_workers = optimization_problem(users_out_of_range,workers,total_delay,next_delay_matrix,first_offlading_done,sim)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
            #selected_workers_dist_dict[u] = selected_workers_dist[i]
        
        for u in users:
             if u not in users_out_of_range:
                  selected_workers_dict[u] = -1
                  selected_workers_dist_dict[u] = -1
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
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = -1#u.worker_associated

    return selected_workers_dict
