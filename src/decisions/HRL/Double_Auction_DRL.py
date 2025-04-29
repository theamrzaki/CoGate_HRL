import numpy as np
from entities.user import user
from entities.worker import worker
from src.decisions import Double_Auction_Offload

import random, numpy as np, torch

nn = torch.nn
F = torch.nn.functional
optim = torch.optim

global num_workers_global 
num_workers_global = 4

def set_all_seeds(seed):
  random.seed(seed)
  # os.environ('PYTHONHASHSEED') = str(seed)
  np.random.seed(seed)
  torch.manual_seed(seed)
  torch.cuda.manual_seed(seed)
  torch.backends.cudnn.deterministic = True


def _append_action_tlow_state(agents_utilites,FoV,capabilities,bids):
  num_agents_global = 20
  states_appended = []
  FoV_20_users = [0 for a in range(20)]
  for i,f_value in enumerate(FoV):
      FoV_20_users[i]= f_value
  for i,s in enumerate(agents_utilites):
    s = [ss for ss in s[:num_agents_global]]
     
    #state = np.append(s,FoV_20_users[i]*10)
    state = np.append(s,[c*100 for c in capabilities ])
    state = np.append(state,[b for b in bids ])
    states_appended.append(state)

  return np.array(states_appended)


def rollout_centralised(state_n,FoV,capabilities,bids, agents, train=True, exploration=True):

  state_n = np.array(state_n)

  if train:
    act = lambda low_s, ex: agents.act(low_s, ex)
  else:
    act = lambda low_s, _:  agents.act(low_s, False)


  state = _append_action_tlow_state(state_n,FoV,capabilities,bids)
  
  actions = act(state, exploration)

  return  actions


def test_only(agents,data_set,FoV,capabilities,bids):
    actions = rollout_centralised(state_n=data_set,
                                              FoV = FoV,
                                              capabilities = capabilities,
                                              bids = bids,
                                              agents=agents,
                                              train=False,
                                              exploration=False)

    return actions

class Agents:
  def __init__(self, n_actions, n_agents):
    self.act = lambda o: [np.random.randint(0,n_actions) for _ in range(n_agents)]
    

def VDN(agents,users, cpu_caps,bids):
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

        FoV = [u.car_perception_range for u in users]
        actions = test_only(agents,platoon_score,FoV, cpu_caps,bids)
        return actions


def solve(users:list[user],workers:list[worker],sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    users_with_no_worker_percentage = -1
    for u in users:
            if u.current_mask != 0:
                #out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
                #if out_of_range or sim.association_quality[u.id]<30:
                    need_to_optimize = True
                    users_out_of_range.append(u)


    if need_to_optimize :
        print("len_users: " + str(len(users_out_of_range)))
        cpu_caps = [w.cpuFreq for w in workers]
        bids = [w.bid for w in workers]
        selected_workers = VDN(sim.VDN_model,users_out_of_range, cpu_caps,bids)
        result = np.full(shape=(20,num_workers_global),fill_value=-1)
        for i in range(20):
            for j in range(num_workers_global):
                result[i][j] = _get_x(selected_workers,i,j)
        selected_workers = [-1 if s == num_workers_global else s for s in selected_workers]
        for i,u in enumerate(users_out_of_range):

            if selected_workers[i] == num_workers_global:
              selected_workers[i] = -1
        

                
            selected_workers_dict[u] = selected_workers[i]

        for u in users:
             if u not in users_out_of_range:
                  selected_workers_dict[u] = -1
        
        users_with_no_worker_percentage = (list(selected_workers).count(-1) / len(list(selected_workers))) *100
        
        print(selected_workers)
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = -1 #u.worker_associated


    user_sat, worker_sat,_ = Double_Auction_Offload.calculate_satisfaction_ratios(users_out_of_range, workers, result,evaluation=True)

    workers_to_users = {}
    for k,v in selected_workers_dict.items():
        if v not in workers_to_users.keys():
            workers_to_users[v] = []
        workers_to_users[v].append(k)

    return selected_workers_dict, None, users_with_no_worker_percentage, user_sat, worker_sat,result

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
    VDN_model = torch.load('/home/zaki/Desktop/Projects/DoubleAuction-DRL/'+model_name+'.torch',map_location=torch.device('cpu'))
    return VDN_model


def _get_x(actions,a,i):
    """
        x --> input of user length with worker indexes
        a --> user
        i --> required worker
    """
    if actions[a] == i:
        return 1
    else:
        return 0