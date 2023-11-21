from math import floor
import numpy as np
from geneticalgorithm import geneticalgorithm as ga

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters




class ga_Helper():
    def __init__(self,user_len,worker_len,total_delay,deadline,utility_matrix):
        self.user_len = user_len 
        self.worker_len = worker_len 
        self.total_delay = total_delay
        self.deadline = deadline
        self.utility_matrix = utility_matrix

    def get_x(self,x,a,i):
        """
            x --> input of user length with worker indexes
            a --> user
            i --> required worker
        """
        if x[a] == float(i):
            return 1
        else:
            return 0

    def utility(self,a,b):
        return self.utility_matrix[a][b]

    #-----------------------------------------------------#
    #-----------------------------------------------------#
    #-----------------------------------------------------#
    def constraint__deadline(self,x):
        penalty=0
        delay_at_workers = {}
        for user_index, worker_index in enumerate(x):
            if worker_index != int(-1):
                if worker_index not in delay_at_workers.keys():
                    delay_at_workers[worker_index]  = self.total_delay[user_index,int(worker_index)]
                else:
                    delay_at_workers[worker_index] += self.total_delay[user_index,int(worker_index)]

        for delays in delay_at_workers.values():
            if delays > self.deadline:
                penalty += 100*(delays-self.deadline)
            else:
                penalty -= 5*(self.deadline-delays)
        return penalty

    def constraint__2_users(self,x):
        penalty=0
        users_at_workers = {}
        for user_index, worker_index in enumerate(x):
            if worker_index != int(-1):
                if worker_index not in users_at_workers.keys():
                    users_at_workers[worker_index]  = 1
                else:
                    users_at_workers[worker_index] += 1

        for uu in users_at_workers.values():
            if uu < 2:
                penalty += 5000
        return penalty

    def constraint__neg_ones(self,x):
        penalty=0
        for user_index, worker_index in enumerate(x):
            if worker_index == int(-1):
                penalty += 5000
        return penalty

    #-----------------------------------------------------#
    #-----------------------------------------------------#
    def get_peers(self,x):
        penalty=0
        users_at_workers = {}
        for user_index, worker_index in enumerate(x):
            if worker_index != int(-1):
                if worker_index not in users_at_workers.keys():
                    users_at_workers[worker_index]  = [user_index]
                else:
                    users_at_workers[worker_index].append(user_index)
            #else:
            #    users_at_workers[worker_index]  = [-1]

        peers = []
        for w in range(self.worker_len):
            peers.append(-1)
        i=0
        for w1,u1 in users_at_workers.items():
            inner_peer = []
            for w2,u2 in users_at_workers.items():
                total = 0
                for uu1 in u1:
                    for uu2 in u2:
                        total +=  self.utility(uu1,uu2)
                if w1 == w2:
                    total = -1
                inner_peer.append((w2,total))
            peers[int(w1)]=inner_peer
            i+=1

        result_peers = []
        for pp in peers:
            inner_peer = []
            if type(pp) is not list:
                result_peers.append(
                    -1
                )
                continue
            for pp_element in pp:
                worker_index = pp_element[0]
                utility_value = pp_element[1]   #-1 if the same worker
                if utility_value==-1:
                    inner_peer.append(int(worker_index))
                if utility_value >0: #or threshold
                    inner_peer.append(int(worker_index))
            result_peers.append(
                            inner_peer
                        )
        return result_peers

    def load(self,x):
        load_balancing_index = 0 
        for i in range(self.worker_len):
            total_workload = sum(
                                    sum(self.get_x(x,a,ww) for a in range(self.user_len)) 
                                for ww in range(self.worker_len))
            sum_of_users_at_worker_i = sum(self.get_x(x,a,i) for a in range(self.user_len)) 
            load_balancing_index +=  (sum_of_users_at_worker_i - total_workload/(self.worker_len+1))**2
        load_balancing_index = load_balancing_index/(self.worker_len+1)
        return load_balancing_index

    def fitness_function(self,x,calc = False):
        obj_fn = 0
        for a in range(self.user_len):
            for i in range(self.worker_len):
                sum_for_i = sum(self.get_x(x,a,i)*self.get_x(x,b,i)*(self.utility(a,b)) for b in range(self.user_len) if b!=a ) 
                obj_fn +=  sum_for_i 
        
        pen_deadline     =  self.constraint__deadline(x)
        pen_users_coop   =  self.constraint__2_users(x)
        pen_neg_ones     =  0#self.constraint__neg_ones(x)   

        load = self.load(x)
        obj_fn =  (obj_fn)#/ (load**2+1)

        return - ((obj_fn) - pen_deadline - pen_users_coop - pen_neg_ones)


#-----------------------------------------------------#
#-----------------------------------------------------#
#-----------------------------------------------------#


def optimization_problem(users_out_of_range:list[user],workers:list[worker],total_delay,next_delay_matrix,dec_percentage,first_offlading_done,sim,peer_limit=1):
    user_len   = total_delay.shape[0]
    worker_len = total_delay.shape[1]

    deadline = users_out_of_range[0].service.deadline

    dimension  = user_len 
    varbound=np.array([[-1,worker_len-1]]*dimension)

    utility_matrix = []
    for a,_ in enumerate(users_out_of_range):
        inner_list = []
        for b,_ in enumerate(users_out_of_range):
            inner_list.append( users_out_of_range[a].get_utility_user_user(users_out_of_range[b]) )
        utility_matrix.append(inner_list )    
    
    ga_helper = ga_Helper(user_len = user_len,
                         worker_len = worker_len,
                         total_delay = next_delay_matrix,
                         deadline = deadline,
                         utility_matrix = utility_matrix)
    
    algorithm_parameters={  'max_num_iteration': 100,
                            'population_size':200,
                            'mutation_probability':0.5,
                            'elit_ratio': 0.06,
                            'crossover_probability': 0.5,
                            'parents_portion': 0.3,
                            'crossover_type':'uniform',
                            'max_iteration_without_improv':100}

    model=ga(function=ga_helper.fitness_function,
                    convergence_curve=False,function_timeout=100000000,dimension=dimension,
                    variable_type='int',variable_boundaries=varbound,algorithm_parameters=algorithm_parameters)


    model.run()
    result_peers = ga_helper.get_peers(model.best_variable)
    pen_deadline   = ga_helper.constraint__deadline(model.best_variable)
    pen_users_coop = ga_helper.constraint__2_users(model.best_variable)
    print(result_peers)
    result_workers = [int(val) for val in model.best_variable]
    return result_workers,result_peers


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
            total_delay[i][j] = ((current_delay - next_delay)/current_delay)# + 20*(current_power-next_power)
            #if current_worker.Worker_Type == Worker_Type.static and w.Worker_Type == Worker_Type.Moving:
            dec_percentage[i][j] = (total_delay[i][j] / current_delay) * 100
                #if dec_percentage < 70:
                #    total_delay[i][j]=-100
                #else:
                #    print(dec_percentage)

                #print(dec_percentage)
    return np.array(total_delay), np.array(next_delay_matrix),np.array(dec_percentage)

def solve(users:list[user],workers:list[worker],first_offlading_done,sim,peer_limit=1):
    need_to_optimize = False
    selected_workers = []
    selected_peers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    selected_workers_dist_dict = {}
    users_with_no_worker_percentage = -1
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
            #if u.state == "bottom" or u.state == "top":
                #out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
                #if out_of_range or sim.association_quality[u.id]<30:
            if u.current_mask != 0:
                #out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
                #if out_of_range or sim.association_quality[u.id]<30:
                    need_to_optimize = True
                    users_out_of_range.append(u)
    
            #for key_u in u.user_user_utility.keys():
            #    need_to_optimize = True
            #    if users[key_u] not in users_out_of_range:
            #        users_out_of_range.append(users[key_u])

    print("------>"+str(len(users_out_of_range)))
    if need_to_optimize :
        total_delay,next_delay_matrix,dec_percentage = diff_delay(users_out_of_range,workers)
        selected_workers,selected_peers = optimization_problem(users_out_of_range,workers,total_delay,next_delay_matrix,dec_percentage,first_offlading_done,sim,peer_limit)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
            if selected_workers[i] != -1:
                selected_workers_dist_dict[u] = delays.dist_between_2_devices(u,workers[selected_workers[i]]) 
            else:
                selected_workers_dist_dict[u] = -1
        for u in users:
             if u not in users_out_of_range:
                  selected_workers_dict[u] = -1
                  selected_workers_dist_dict[u] = -1
        

        #len(users_out_of_range) = len(list(selected_workers))
        users_with_no_worker_percentage = (list(selected_workers).count(-1) / len(list(selected_workers))) *100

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
            #https://stackoverflow.com/questions/67825598/docplexexception-expression-xx-cannot-be-used-as-divider-of-xxxnf
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = -1 #u.worker_associated


    workers_to_users = {}
    for k,v in selected_workers_dict.items():
        if v not in workers_to_users.keys():
            workers_to_users[v] = []
        workers_to_users[v].append(k)

    
    #for k,v in workers_to_users.items():
    #    print(len(workers_to_users[v]))
    return selected_workers_dict,selected_peers,users_with_no_worker_percentage
