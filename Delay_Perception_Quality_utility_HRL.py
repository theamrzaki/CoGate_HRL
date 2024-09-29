import numpy as np
from entities.user import user
from entities.worker import worker
from assets import delays

from tqdm import tqdm
import random, numpy as np, torch
from collections import Counter
import time

nn = torch.nn
F = torch.nn.functional
optim = torch.optim



def set_all_seeds(seed):
  random.seed(seed)
  # os.environ('PYTHONHASHSEED') = str(seed)
  np.random.seed(seed)
  torch.manual_seed(seed)
  torch.cuda.manual_seed(seed)
  torch.backends.cudnn.deterministic = True


def if_0(utility,episode_count):
    #if episode_count>50:
    return utility
    #else:
    #   return 0
   #else:
   # if utility == 0 :
   #     return 10
   # else:
   #     return 1





def _append_action_tlow_state(agents_utilites,capabilities):
  num_agents_global = 20
  states_appended = []
  for i,s in enumerate(agents_utilites):
    s = [round(ss) for ss in s[:num_agents_global]]
    state = np.append(s,[c*100 for c in capabilities ])
    states_appended.append(state)

  return np.array(states_appended)

def _append_horizontal_state(agents_utilites,capabilities,actions,delays,bids=[1,1,4,4],sim=None):
  single_state = []
  num_agents_global = 20
  for i,s in enumerate(agents_utilites):
    s = [round(ss) for ss in s[:num_agents_global]]
    single_state.extend(s)
    
  single_state.extend([c*100 for c in capabilities ])
  single_state.extend([a*100 for a in actions ])
  single_state.extend([d*100 for d in delays ])


  #return np.array(single_state).reshape(1,((4+1*num_agents_global)))
  #if global_model_name == ""
  if sim.model_name == "26August1507-20agents-ifANYRover5-1e3-WITHLoad2k-WITHBIDpricex0.5-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":
    with_bids = True
  else:
    with_bids = False
  if with_bids:
    bids = [x for _, x in sorted(zip(capabilities, bids),reverse = False)]
    single_state.extend([b*100 for b in bids ])
    return np.array(single_state).reshape(1,(((num_agents_global)*num_agents_global)+8+1*num_agents_global+1*8 + 8))
  else:
    return np.array(single_state).reshape(1,(((num_agents_global)*num_agents_global)+8+1*num_agents_global+1*8))


from itertools import combinations

workers = ['w1', 'w2', 'w3', 'w4', 'w5', 'w6', 'w7', 'w8']
combinations_list = [0]  # 0 case with no cooperation

for r in range(2, 9):  # Increase range to include combinations of 2 to 8 workers
    combinations_list.extend(combinations(workers, r))


def generate_cooperation_matrix(combo):
    # List of workers
    workers = ['w1', 'w2', 'w3', 'w4','w5', 'w6', 'w7', 'w8']

    # Dictionary to map worker to index
    worker_index = {worker: i for i, worker in enumerate(workers)}
        # Generate the 4x4 matrix for each combination
    # Initialize a 4x4 matrix with zeros
    matrix = np.zeros((8, 8), dtype=int)
    if combo == 0:
      return matrix
    # Fill in the diagonal for the workers in the combo
    for worker in combo:
        index = worker_index[worker]
        matrix[index, index] = 1
        # Mark cooperation with other workers in the combo
        for other_worker in combo:
            if other_worker != worker:
                other_index = worker_index[other_worker]
                matrix[index, other_index] = 1

    return matrix















def add_single_utilization(x, y):
    """
    Amend the action matrix y according to the rules:
    1. If x uses any worker (x[i][j] == 1 for any i), then y[j][j] = 1.
    
    Args:
    x (torch.Tensor): A binary tensor of shape (10, 4) representing user-worker assignments.
    y (torch.Tensor): A binary tensor of shape (4, 4) representing worker-worker cooperation.

    Returns:
    torch.Tensor: Amended action matrix y of the same shape.
    """
    worker_shape = 8#x.shape[1]
    y = y.reshape(worker_shape, worker_shape)
    # Rule 1: Amend y[j][j] if any user uses worker j
    for worker in range(worker_shape):
        if x[:, worker].any():
            y[worker, worker] = 1
        else:
            y[worker, worker] = 0
    
    return y


def amend_actions(actions, capabilities, deadline=0.4):
    iteration = 0
    
    while iteration<10:
        iteration += 1
        
        delays = _get_delays(actions, capabilities)
                
        # Identify positions where the worker's delay exceeds the deadline
        workers_to_amend = [i for i, d in enumerate(delays) if d > deadline]

        worker_user = [[],[],[],[],[],[],[],[],[]]
        for user_id,worker_id in enumerate(actions):
            worker_user[worker_id].append(user_id)

        users_to_reassign = []
        for worker_id,num_users in enumerate(worker_user):
            load = len(num_users)
            if worker_id!=8:
                max_users = max_num_of_users(capabilities[worker_id])
                if (load>max_users):
                    num_users_to_reassign = load - int(max_users)
                    users_to_reassign.extend(num_users[-num_users_to_reassign:])

        if len(users_to_reassign) == 0:
            # If no positions need amending, break the loop
            break
        
        def find_least_used_worker():
            min_load = float('inf')
            least_used_workers = []
            for worker_id, num_users in enumerate(worker_user):
                if worker_id != 8:
                    load = len(num_users)
                    if (load >= 2 and load < min_load) or load == 0:
                        min_load = load
                        least_used_workers.append(worker_id)
            least_used_workers = [x for _, x in sorted(zip(capabilities, least_used_workers),reverse=True)]
            return least_used_workers

        
        # Reassign users
        for user_id in users_to_reassign:
            least_used_worker = find_least_used_worker()[0]
            old_worker = actions[user_id]
            actions[user_id] = least_used_worker
            worker_user[old_worker].remove(user_id)
            worker_user[least_used_worker].append(user_id)
        
        # Recalculate delays after amendments
        delays = _get_delays(actions, capabilities)
        if all(d <= deadline for d in delays):
            # If all delays are within the deadline, exit the loop
            break
        
    print("delays after amending:",delays)
    return actions

def rollout_centralised(state_n,steps,current_lane,capabilities, agents, train=True, exploration=True, max_episode=30000, log_episode_interval=5, verbose=False,sim=None):

  state_n = np.array(state_n)

  if train:
    act = lambda low_s, ex: agents.act(low_s, ex)
    act_high = lambda high_s, ex: agents.act_high(high_s, ex)
  else:
    act = lambda low_s, _:  agents.act(low_s, False)
    act_high = lambda high_s, ex: agents.act_high(high_s, False)


  num_agents_global = 10
  state = _append_action_tlow_state(state_n,capabilities)
  done_n = [0 for n in range(10)]

  start_time = time.time() 
  
  actions = act(state, exploration)
  ####actions = action_amender_lower(actions)
  x = np.zeros((20, 8), dtype=int)
  for a in range(20):
    worker_idx = actions[a]
    if worker_idx != 8:
        x[a, int(worker_idx)] = 1
  delays= _get_delays(actions,capabilities)
  print("delays before:",delays)
  actions = amend_actions(actions,capabilities)
  x = np.zeros((20, 8), dtype=int)
  for a in range(20):
    worker_idx = actions[a]
    if worker_idx != 8:
        x[a, int(worker_idx)] = 1
  delays= _get_delays(actions,capabilities)
  print("delays after:",delays)
  state_horizontal = _append_horizontal_state(state_n,capabilities,actions,delays,bids=sim.bids,sim=sim)# need to add the latencies here  

  actions_y = act_high(state_horizontal,exploration)
  if sim.model_name ==     "02September1510-20agents-8workers-1e3-NOLoad2k-NOBid-23000-100batch-500kreplay-specificbid-0.4-1e-4-4e8-nodist":
    actions_y = generate_cooperation_matrix(combinations_list[0])#combinations_list[actions_y[0]]
  else:
    actions_y = generate_cooperation_matrix(combinations_list[actions_y[0]])#combinations_list[actions_y[0]]
#combinations_list[0]
  actions_y = add_single_utilization(x,actions_y)
  actions_y = action_amender(x,actions_y)
  actions_y = actions_y.reshape(8,8)
  selected_peers = []
  for j in range(8):
    if np.where(actions_y[j]==1)[0].size == 0:
        selected_peers.append(-1)
    else:
        selected_peers.append(list(np.where(actions_y[j]==1)[0]))
    
  end_time = time.time()
  elapsed_time = end_time- start_time
  #next_state_n,done_n,reward_n,perception_real_agg,pen_deadline,pen_ineff,delay_users_mean,perception_sum_eq,var_np  = _qcpto_env_step(0,[[0]],state_n,dist[0],actions,steps,capabilities,current_lane[0])

  #if steps == 9:
  #  if not train:
  #    for a in agents: a.reset()
      
  return  actions, selected_peers

def action_amender(x, y):
    """
    Amend the action matrix y according to the rules:
    1. If x uses any worker (x[i][j] == 1 for any i), then y[j][j] = 1.
    2. If y[w][k] == 1 and no users utilize both worker w and worker k, set y[w][k] = 0.
    
    Args:
    x (torch.Tensor): A binary tensor of shape (10, 4) representing user-worker assignments.
    y (torch.Tensor): A binary tensor of shape (4, 4) representing worker-worker cooperation.

    Returns:
    torch.Tensor: Amended action matrix y of the same shape.
    """
    worker_shape = 8#x.shape[1]
    y = np.array(y).reshape(worker_shape, worker_shape)
    # Rule 1: Amend y[j][j] if any user uses worker j
    for worker in range(worker_shape):
        if x[:, worker].any():
            y[worker, worker] = 1
        else:
            y[worker, worker] = 0
    
    # Rule 2: Remove empty cooperation
    for w in range(worker_shape):
        for k in range(worker_shape):
            if w != k and y[w, k] == 1 and not (x[:, w].any() and x[:, k].any()):
                y[w, k] = 0
    
    # Rule 3: Ensure symmetry
    for w in range(worker_shape):
        for k in range(worker_shape):
            if y[w, k] == 1:
                y[k, w] = 1
    return y.flatten()

def action_amender_lower(offload_list, num_workers=8, no_offload=4):
    # Initialize a list to count the number of users offloading to each worker
    worker_loads = [0] * num_workers
    
    # Count the number of users offloading to each worker
    for action in offload_list:
        if action != no_offload:
            worker_loads[action] += 1
    
    # Create a list of users to reassign
    users_to_reassign = []
    for i, action in enumerate(offload_list):
        if action != no_offload and worker_loads[action] <= 1:
            users_to_reassign.append(i)
    
    # Update worker loads after removing single-user assignments
    for i in users_to_reassign:
        worker_loads[offload_list[i]] -= 1
    
    # Find the least used worker with load >= 2
    def find_least_used_worker():
        min_load = float('inf')
        least_used_worker = -1
        for worker, load in enumerate(worker_loads):
            if load >= 2 and load < min_load:
                min_load = load
                least_used_worker = worker
        return least_used_worker
    
    # Reassign users
    for i in users_to_reassign:
        least_used_worker = find_least_used_worker()
        if least_used_worker != -1:
            offload_list[i] = least_used_worker
            worker_loads[least_used_worker] += 1
        else:
            offload_list[i] = no_offload
    
    return offload_list


def _computation_delay(num_users_coop, capacity):
    #4e8*5 / 2e9
    comp_req = 3e8 #constant for now
    delay = (num_users_coop * comp_req)/(capacity*1e9)
    return delay

def max_num_of_users(capacity,deadline=0.4):
    comp_req = 3e8 #constant for now
    num_users_coop= (deadline * capacity *1e9 )/ comp_req
    return num_users_coop

    
def _get_delays(actions,capabilities):
   """
      #actions = [0,1,0,0]
      #capabilities = [2,4]
      #_get_delays(actions,capabilities)
   """
   usage_list = Counter(actions)
   delay_list = []
   for i,c in enumerate(capabilities):
      num_users_at_worker = usage_list[i]
      delay = _computation_delay(num_users_at_worker,c)
      delay_list.append(delay)
   return delay_list

def run_experiments(data_set,dist,current_lane,capabilities, EnvArgs, Agent, Hyp_,
                    n_episodes=1000, runs=10, log_interval=1, verbose=False):
  # store data for each run
  train_log = []
  train_reward_log = []
  test_reward_log = []
  print("running...")
  pbar = tqdm(range(runs))
  for i in pbar:
    #print(i)
    #env = Envir(**EnvArgs)
    agents = Agent(*Hyp_)

    #train_, train_real_reward,train_reward ,train_perception_episodes, train_pen_deadline_episodes , train_pen_single_user_episodes, avg_per
    train_, SumPercpetions, reward_pens, MeanDelay_AvgPercs = rollout_centralised(state_n=data_set,
                                              dist = dist,
                                              current_lane = current_lane,
                                               capabilities=capabilities,
                                              agents=agents,
                                              train=True,
                                              exploration=True,
                                              max_episode=n_episodes,
                                              log_episode_interval=log_interval,
                                              verbose=verbose)
    #print(train_reward[-1])

    # store result for every run
    train_log.append(train_)
    ##train_reward_log.append(train_reward)
    print("------testing----------")
    ####################################### TESTING ##############################
    separated_agents = agents.get_agents()# split the agents up
    #test_, test_real_reward,test_reward , test_perception_episodes,test_pen_deadline_episodes, test_pen_single_user_episodes = rollout_centralised(state_n=data_set[7:],
    #                                         capabilities = capabilities,
    #                                         agents=separated_agents,
    #                                         train=False,
    #                                         exploration=False,
    #                                         max_episode=10,
    #                                         log_episode_interval=1,
    #                                         verbose=verbose)
    # store result for every run
    test_reward_log.append([])

    #pbar.set_description('r train: %.4f, r test: %.5f'%(train_reward[-1], test_reward_log[-1]))
  return train_log,agents, separated_agents, SumPercpetions, reward_pens, MeanDelay_AvgPercs
  #return train_log, train_real_reward,train_reward_log, test_reward_log, agents, separated_agents , train_perception_episodes, train_pen_deadline_episodes , train_pen_single_user_episodes,avg_per


def test_only(agents,time_step,data_set,capabilities,sim=None):
    ####################################### TESTING ##############################
    #separated_agents = agents.get_agents()# split the agents up
    actions,actions_y = rollout_centralised(state_n=data_set,steps=time_step,
                                              current_lane = [[0]],
                                              capabilities = capabilities,
                                              agents=agents,
                                              train=False,
                                              exploration=False,
                                              max_episode=10,
                                              log_episode_interval=1,
                                              verbose=False,
                                              sim=sim)

    return actions, actions_y

class Agents:
  def __init__(self, n_actions, n_agents):
    self.act = lambda o: [np.random.randint(0,n_actions) for _ in range(n_agents)]
    

def VDN(agents,time_step,users, cpu_caps,sim=None):
        platoon_score = np.full(shape=(20,20),fill_value=0)
        users_need_to_offload = []
        
        i_a = -1
        for i,u_a in enumerate(users):
            if u_a.current_mask != 0:
                i_a += 1
                users_need_to_offload.append(u_a)
            i_b = -1
            for _,u_b in enumerate(users):
                if u_b.current_mask != 0:
                    i_b += 1
                if u_a.current_mask != 0 and u_b.current_mask!= 0:
                    score = u_a.get_utility_user_user(u_b)
                    platoon_score[i_a][i_b]= score


        actions,actions_y = test_only(agents,time_step,platoon_score, cpu_caps,sim)
        return actions,actions_y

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

def solve(users:list[user],workers:list[worker],sim):
    need_to_optimize = False
    selected_workers = []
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
            if u.current_mask != 0:
                #out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
                #if out_of_range or sim.association_quality[u.id]<30:
                    need_to_optimize = True
                    users_out_of_range.append(u)
    #if len(users_out_of_range) > 0:
    #    import matplotlib.pyplot as plt
    #    import matplotlib.cm as cm
    #    colors = cm.rainbow(np.linspace(0, 1, len(workers)+1))
    #    fig, ax = plt.subplots()
    #    plt.rcParams.update({'font.size': 22})
    #    for u in users_out_of_range:
    #        ax.scatter(u.x,u.y,color="red")
    #    for u in users:
    #        if u not in users_out_of_range:
    #            ax.scatter(u.x,u.y,color="blue")
#
    #    coord = [[487,505] ,[487,532] ,[500,532] ,[500,505], [487,505]]
    #    coord.append(coord[0]) #repeat the first point to create a 'closed loop'
    #    xs, ys = zip(*coord) #create lists of x and y values
    #    plt.plot(xs,ys,color="green") 
#
    #    coord = [[500,477], [500,504], [513,504], [513,477], [500,477] ]
    #    coord.append(coord[0]) #repeat the first point to create a 'closed loop'
    #    xs, ys = zip(*coord) #create lists of x and y values
    #    plt.plot(xs,ys,color="orange") 
    #    plt.show()


    if need_to_optimize :
        print("len_users: " + str(len(users_out_of_range)))
        total_delay,next_delay_matrix,dec_percentage = diff_delay(users_out_of_range,workers)
        cpu_caps = [w.cpuFreq for w in workers]
        selected_workers, selected_peers = VDN(sim.VDN_model,sim.simulation_sec,users_out_of_range, cpu_caps,sim)
        selected_workers = [-1 if s == 8 else s for s in selected_workers]
        #singleselected_workers = [-1 if s == 4 else s for s in selected_workers[0]]
        #selected_workers = sorters.fix_repeated_once(selected_workers)
        for i,u in enumerate(users_out_of_range):

            if selected_workers[i] == 8:
              selected_workers[i] = -1
        

            if u.budget >0:
                pass
            else:
                selected_workers[i] = -1
                
            selected_workers_dict[u] = selected_workers[i]


            if selected_workers[i] != -1:
                selected_workers_dist_dict[u] = delays.dist_between_2_devices(u,workers[selected_workers[i]]) 
                u.budget -=1
                u.queue = max(u.queue +u.init_budget*10 - (u.init_budget*10-u.budget*10),0)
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
        print(selected_workers)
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
    return selected_workers_dict,selected_peers, users_with_no_worker_percentage


def fix_repeated_once(elements):
    element_counts = Counter(elements)
    
    while any(count == 1 for count in element_counts.values()):
        # Find the element repeated once
        element_repeated_once = next((key for key, value in element_counts.items() if value == 1), None)
        
        # Find the second minimum repetition element that is not -1
        eligible_elements = [key for key, value in element_counts.items() if key != -1 and value > 1]
        second_min_element = min(eligible_elements, default=None)
        
        # Check if both elements were found
        if element_repeated_once is not None and second_min_element is not None:
            # Fix the element repeated once to be with the second minimum repetition element
            elements = [second_min_element if ele == element_repeated_once else ele for ele in elements]
            
            # Update the counts
            element_counts = Counter(elements)
        else:
            # Break the loop if no more fixes can be made
            break
    
    return elements

import os
def load_model(model_name):
    SEED = 1
    set_all_seeds(SEED)




    class DQRN_Hyp():
        batch_size = 500
        gamma = 0.99
        learning_rate_multi_agent = 1e-3
        learning_rate_high_dqn = 1e-4
        target_update_period = 80
        train_freq = 30
        eps_start = 1.0
        eps_end = 0.001
        eps_decay = 0.9998
        #env = Switch(num_agents=n_agents)
    #####hyp = DQRN_Hyp()

    n_agents = 10
    action_dim = 4+1
    state_dim =   10+  (action_dim-1)
    high_state = 0
    action_high_dim = 4*4
    state_high_dim = ((n_agents)*n_agents) +  (action_dim-1)+ (n_agents)
    class DQRN_Hyp():
        batch_size = 500
        gamma = 0.99
        learning_rate_multi_agent = 1e-3
        learning_rate_high_dqn = 1e-4
        target_update_period = 80
        train_freq = 30
        eps_start = 1.0
        eps_end = 0.001
        eps_decay = 0.9995
        tau = 1e-2
        batch_sample = True
        lookup_step = 1
        min_epi_num = 100
        max_epi_len = 50
        max_epi_num = 1000
    VDN_model = torch.load('/home/zaki/Desktop/Projects/PlatoonMigrate/assets/pickles/models_hrl/'+model_name+'.torch',map_location=torch.device('cpu'))
    return VDN_model