import numpy as np
from docplex.mp.model import Model

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters

import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
from tqdm import tqdm
import collections, random, numpy as np, torch
from collections import Counter
import copy
import math,time
from itertools import product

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

def _penalty_deadline(delay_list,actions,user_index):
    worker_occupied = actions[user_index]
    deadline = 0.3 #const for all users
    if worker_occupied<4:# for case of when no worker occupied
      delay = delay_list[worker_occupied]
      if delay > deadline:
          return (delay -deadline)*1000000, delay  ########*300 22oct
      else:
          return 1,delay#-(deadline-delay)* 100, delay
      #pen = math.log2((delay/(deadline-0.2))+0.01)#*5
      #with open("_penalty_deadline.txt","a") as f:
      #  f.write("sum:" +str(delay) + "  pen:" +str(pen)+"\n"+"\n")
      #  f.close()
      #if pen<0:
      #   pen =1
      #return pen,delay
    else:
       return 1,0####-120,0#math.log2((deadline/deadline)+0.01), 0#(deadline)*100

def _get_num_coop_users(actions,user_index):
    worker_occupied = actions[user_index]
    number_of_users_cooperating = Counter(actions)[worker_occupied]
    return number_of_users_cooperating

def _penalty_single_users(actions,user_index):
    #count number of single users
    #if global  -->   pen = ([v for v in Counter(actions).values()]).count(1)*10
    pen = 0
    number_of_users_cooperating = _get_num_coop_users(actions,user_index)
    if number_of_users_cooperating<2:
      pen = 10
    return pen

def _penalty_per(sum_per):
    pen = math.log2((sum_per/50)+0.01)#*5  #--> best /5
    #with open("_penalty_per.txt","a") as f:
    #    f.write("------------"+str(details)+"------------"+"\n")
    #    f.write("sum:" +str(sum_per) + "  pen:" +str(pen)+"\n"+"\n")
    #    f.close()
    return pen

def _penalty_var(actions):
    var = sum(Counter(actions).values())/len(Counter(actions).values())
    if var>3:
      return (var-3)*1000 ,var
    else:
       return 0,var

def _penalty_inefficient_offloading(actions,utility,worker_len,user_len,user_index):
    pen = 0
    a = user_index
    for i in range(worker_len):
        sum_for_i = 0
        for b in range(user_len):
            sum_for_i += _get_x(actions,a,i)*_get_x(actions,b,i)*(utility[a,b])
            if (_get_x(actions,a,i)*_get_x(actions,b,i)) !=0 and  utility[a,b] ==0:
               pen += 10
    #pen_log = math.log2((pen/2)+0.01)#*2 --> 5 was the best so far
    #with open("_pen_log.txt","a") as f:
    #    f.write("sum:" +str(pen) + "  pen:" +str(pen_log)+"\n"+"\n")
    #    f.close()
    #if pen>30:
    #   pen = pen*5
    return pen



def _computation_delay(num_users_coop, capacity):
    #4e8*5 / 2e9
    comp_req = 4e8 #constant for now
    delay = (num_users_coop * comp_req)/(capacity*1e9)
    return delay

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

def _get_x(actions,a,i):
    """
        x --> input of user length with worker indexes
        a --> user
        i --> required worker
    """
    if actions[a] == float(i):
        return 1
    else:
        return 0


def _per_avg_real_per(avg_per_VDN):
    pen = avg_per_VDN#/100)+0.01)
    return pen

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

def _qcpto_env_step(episode_count,location,state_dat_set, dist_state, actions,time_step,capabilities,current_lane):
    utility = state_dat_set[time_step]
    dist = dist_state[time_step]
    user_len = len(actions)
    worker_len = 4 #plus the -1 for no offloading


    perception_sum_eq = 0

    reward_fn = []
    pen_deadline_sum = []
    pen_perception_real_agg = []
    pen_ineff_off_list = []

    delay_users = []
    var_list = []
    delay_list = _get_delays(actions,capabilities)
    pen_var,var = _penalty_var(actions)

    for a in range(user_len):
        perception_per_user = 1
        pen_deadline ,delay_of_user   = _penalty_deadline(delay_list,actions,a)
        pen_ineff_offloading          = _penalty_inefficient_offloading(actions,utility,worker_len,user_len,user_index=a)
        ##pen_ineff_offloading          = _penalty_single_users(actions,a)
        for i in range(worker_len):
            sum_for_i =sum(_get_x(actions,a,i)*_get_x(actions,b,i)*(if_0(utility[a,b],episode_count)) for b in range(user_len) )
            perception_per_user += sum_for_i
        avg_per_VDN     = 0#get_agg_perception_user(location[time_step],current_lane,actions,a)
        #avg_per_VDN = _penalty_per(avg_per_VDN)
        #if perception_per_user<-50:
        #   perception_per_user = perception_per_user*2
        reward_fn.append(((perception_per_user)-  pen_deadline)  )
        pen_deadline_sum.append(pen_deadline)
        pen_perception_real_agg.append(avg_per_VDN)
        pen_ineff_off_list.append(perception_per_user)
        delay_users.append(delay_of_user)
        var_list.append(var)
        
        perception_sum_eq += perception_per_user
    ##print(time_step+1 ,len(state_dat_set)-2)
    if time_step+1 != len(state_dat_set)-2:
      next_utility = state_dat_set[time_step+1]
      next_dist = dist_state[time_step+1]
      next_state_n = _append_action_to_state(next_utility,next_dist,np.array(actions),np.array(delay_users),capabilities,var,current_lane)
      done_n = [0 for n in range(user_len)]
    else:
      next_utility = state_dat_set[-1]
      next_dist = dist_state[-1]
      next_state_n = _append_action_to_state(next_utility,next_dist,np.array(actions),np.array(delay_users),capabilities,var,current_lane)
      done_n = [1 for n in range(user_len)]

    return next_state_n,done_n,reward_fn,sum(pen_perception_real_agg),sum(pen_deadline_sum),sum(pen_ineff_off_list),np.array(delay_users),perception_sum_eq,np.array(var_list)
    #return next_state_n,done_n,sum(reward_fn),np.array(delay_users),reward_fn,perception_sum,pen_deadline_sum,sum(pen_single_user_sum),sum(pen_ineff_offloading_list),var,sum(perception_sum_reward),sum(perception_real_agg)


from sklearn import preprocessing
def _append_action_to_state(agents_utilites,dist, actions,delays_users,capabilities,var,lanes,prev_budgets,budgets,init_budget,queue):
  states_appended = []
  for i,s in enumerate(agents_utilites):
    s = [round(ss) for ss in s]
    state = np.append(s,[int(c) for c in capabilities ])
    #state = np.append(state,budgets[i])
    #state = np.append(state,init_budget[i]-budgets[i])
    #state = np.append(state,queue[i])
    drift = 0.5*(init_budget[i]*10-budgets[i]*10)**2 + queue[i]*(init_budget[i]*10-budgets[i]*10)
    state = np.append(state,drift)
    #state = np.append(state,budgets[i])
    #state = np.append(state,init_budget[i])
    states_appended.append(state)
  return np.array(states_appended)

def _append_action_to_state_single(agents_utilites,dist, actions,delays_users,capabilities,var,lanes,prev_budget,budget,init_budget,queue):
  single_state = []
  num_agents_global = 10
  for i,s in enumerate(agents_utilites):
    s = [round(ss) for ss in s[:num_agents_global]]
    single_state.extend(s)
    drift = 0.5*(init_budget[i]*10-budget[i]*10)**2 + queue[i]*(init_budget[i]*10-budget[i]*10)
    single_state.extend([drift])
    
  single_state.extend([c for c in capabilities ])
  return np.array(single_state).reshape(1,(((num_agents_global)*num_agents_global)+4+1*num_agents_global))

def _rotate_capabilities(capabilities,i):
    d = collections.deque(capabilities)
    d.rotate(i)
    return list(d)







def rollout_centralised(state_n,steps,dist,current_lane,capabilities, agents, train=True, exploration=True, max_episode=30000, log_episode_interval=5, verbose=False,prev_budgets=[],budgets=[],init_budgets=[],queue=[]):

  state_n = np.array(state_n)

  if train:
    act = lambda o_s, ex: agents.act(o_s, ex)
  else:
    act = lambda o_s, _: [a.act(o) for a, o in zip(agents, o_s)]

  state = _append_action_to_state(state_n,dist,np.array([0 for n in range(10)]),np.array([0 for n in range(10)]),capabilities,0,current_lane[0],prev_budgets,budgets,init_budgets,queue)
  done_n = [0 for n in range(10)]

  start_time = time.time() 
  actions = act(state, exploration)
  print("exploration",exploration)
  end_time = time.time()
  elapsed_time = end_time- start_time
  print(elapsed_time)
  #next_state_n,done_n,reward_n,perception_real_agg,pen_deadline,pen_ineff,delay_users_mean,perception_sum_eq,var_np  = _qcpto_env_step(0,[[0]],state_n,dist[0],actions,steps,capabilities,current_lane[0])

  if steps == 9:
    if not train:
      for a in agents: a.reset()
      
  return  actions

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


def test_only(agents,time_step,data_set,dist,capabilities,prev_budgets,budgets,init_budgets,queue):
    ####################################### TESTING ##############################
    separated_agents = agents.get_agents()# split the agents up
    actions = rollout_centralised(state_n=data_set,steps=time_step,
                                              dist = dist,
                                              current_lane = [[0]],
                                              capabilities = capabilities,
                                              agents=separated_agents,
                                              train=False,
                                              exploration=False,
                                              max_episode=10,
                                              log_episode_interval=1,
                                              verbose=False,prev_budgets=prev_budgets,budgets=budgets,init_budgets=init_budgets,queue=queue)

    return actions


import pandas as pd

def plot_experiments(SumPercpetions, reward_pens, MeanDelay_AvgPercs):
  ####################################### TRAINING #######################################

  for i in range(1):

    total_perception_opti,total_perception_sum = SumPercpetions
    total_reward,total_pen_deadline,total_pen_perception,total_pen_ineff = reward_pens
    total_mean_delay,total_mean_delay_optimal,total_avg_perception_optimal,total_avg_perception_VDN,total_epsilon,total_var = MeanDelay_AvgPercs

    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111)

    #ax.spines['bottom'].set_color('white')
    #ax.spines['top'].set_color('white')
    #ax.xaxis.label.set_color('white')
    #ax.yaxis.label.set_color('white')
    #ax.tick_params(axis='x', colors='white')
    #ax.tick_params(axis='y', colors='white')

    ax.plot(pd.DataFrame(total_reward).rolling(10).mean(), 'r', label=f'reward')
    ax.plot(pd.DataFrame(total_pen_deadline).rolling(10).mean(), 'y', label=f'deadline')
    ax.plot(pd.DataFrame(total_perception_sum).rolling(10).mean(), 'g', label=f'perception')
    #ax.plot(pd.DataFrame(total_pen_ineff).rolling(10).mean(), 'b', label=f'ineff')
    ax.set_title(f"total_reward")
    ax.set_ylabel("Real Reward")
    ax.set_xlabel("Iterations")
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig('Real Reward.pdf')
    plt.show()


      
    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111)
    #ax.spines['bottom'].set_color('white')
    #ax.spines['top'].set_color('white')
    #ax.xaxis.label.set_color('white')
    #ax.yaxis.label.set_color('white')
    #ax.tick_params(axis='x', colors='white')
    #ax.tick_params(axis='y', colors='white')
    ax.plot(pd.DataFrame(total_perception_sum).rolling(10).mean(), 'g', label=f'perception')
    ax.set_title(f"perception sum")
    ax.set_ylabel("perception sum")
    ax.set_xlabel("Iterations")
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig('Real Reward.pdf')
    plt.show()

    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111)
    #ax.spines['bottom'].set_color('white')
    #ax.spines['top'].set_color('white')
    #ax.xaxis.label.set_color('white')
    #ax.yaxis.label.set_color('white')
    #ax.tick_params(axis='x', colors='white')
    #ax.tick_params(axis='y', colors='white')
    ax.plot(pd.DataFrame(total_var).rolling(10).mean(), 'g', label=f'perception')
    ax.set_title(f"total_var")
    ax.set_ylabel("total_var")
    ax.set_xlabel("Iterations")
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.show()


    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111)
    #ax.spines['bottom'].set_color('white')
    #ax.spines['top'].set_color('white')
    #ax.xaxis.label.set_color('white')
    #ax.yaxis.label.set_color('white')
    #ax.tick_params(axis='x', colors='white')
    #ax.tick_params(axis='y', colors='white')
    ax.plot(pd.DataFrame(total_epsilon).rolling(10).mean(), 'r', label=f'epsilon')
    ax.set_title(f"Epsilon")
    ax.set_ylabel("Real Reward")
    ax.set_xlabel("Iterations")
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig('Real Reward.pdf')
    plt.show()

    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111)
    #ax.spines['bottom'].set_color('white')
    #ax.spines['top'].set_color('white')
    #ax.xaxis.label.set_color('white')
    #ax.yaxis.label.set_color('white')
    #ax.tick_params(axis='x', colors='white')
    #ax.tick_params(axis='y', colors='white')
    ax.plot(pd.DataFrame(total_perception_opti).rolling(10).mean(), 'r', label=f'optimal')
    ax.plot(pd.DataFrame(total_perception_sum).rolling(10).mean(), 'g', label=f'VDN')
    ax.set_title(f"Sum Perceptions")
    ax.set_ylabel("Real Reward")
    ax.set_xlabel("Iterations")
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig('Real Reward.pdf')
    plt.show()

    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111)
    #ax.spines['bottom'].set_color('white')
    #ax.spines['top'].set_color('white')
    #ax.xaxis.label.set_color('white')
    #ax.yaxis.label.set_color('white')
    #ax.tick_params(axis='x', colors='white')
    #ax.tick_params(axis='y', colors='white')
    ax.plot(pd.DataFrame(total_mean_delay).rolling(10).mean(), 'orange', label=f'Delay')
    ax.plot(pd.DataFrame(total_mean_delay_optimal).rolling(10).mean(), 'red', label=f'Delay-optimal')
    ax.set_title(f"Real Delay")
    ax.set_ylabel("Episodic Reward")
    ax.set_xlabel("Iterations")
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig('Single User penalty.pdf')
    plt.show()

def plot_experiments_chunks(SumPercpetions, reward_pens, MeanDelay_AvgPercs):

  total_perception_opti,total_perception_sum = SumPercpetions
  total_reward,total_pen_deadline,total_pen_perception,total_pen_ineff = reward_pens
  total_mean_delay,total_mean_delay_optimal,total_avg_perception_optimal,total_avg_perception_VDN = MeanDelay_AvgPercs

  fig = plt.figure(figsize=(9, 7))
  ax = fig.add_subplot(111)
  ax.plot(pd.DataFrame([np.array(total_reward[x:x+100]) for x in range(0, len(total_reward), 100)]), 'r', label=f'reward')
  ax.plot(pd.DataFrame([np.array(total_pen_deadline[x:x+100]) for x in range(0, len(total_pen_deadline), 100)]), 'y', label=f'deadline')
  ax.plot(pd.DataFrame([np.array(total_pen_perception[x:x+100]) for x in range(0, len(total_pen_perception), 100)]), 'g', label=f'perception')
  ax.plot(pd.DataFrame([np.array(total_pen_ineff[x:x+100]) for x in range(0, len(total_pen_ineff), 100)]), 'b', label=f'ineff')
  ax.set_title(f"total_reward")
  ax.set_ylabel("Real Reward")
  ax.set_xlabel("Iterations")
  ax.legend(loc="upper left")
  plt.tight_layout()
  #plt.savefig('Real Reward.pdf')
  plt.show()



class Agents:
  def __init__(self, n_actions, n_agents):
    self.act = lambda o: [np.random.randint(0,n_actions) for _ in range(n_agents)]
    

from src.decisions.MultiAgent.CentralisedAgents import CentralisedAgents
from src.decisions.MultiAgent.DuelingLSTMCritic import DuelingLSTMCritic
from src.decisions.MultiAgent.EpisodeBuffer import EpisodeBuffer
from src.decisions.MultiAgent.EpisodeMemory import EpisodeMemory
from src.decisions.MultiAgent.single_agent import SingleAgent
from src.decisions.MultiAgent.Qmixer import QMIXMixer_complicated

def VDN(agents,time_step,users, cpu_caps):
        prev_budgets = np.full(shape=(10),fill_value=5)
        budgets = np.full(shape=(10),fill_value=5)
        init_budgets = np.full(shape=(10),fill_value=5)
        queue = np.full(shape=(10),fill_value=0)
        
        dist = np.full(shape=(10,10),fill_value=0)
        platoon_score = np.full(shape=(10,10),fill_value=0)
        users_need_to_offload = []
        
        i_a = -1
        for i,u_a in enumerate(users):
            prev_budgets[i] = u_a.prev_budget
            budgets[i] = u_a.budget
            init_budgets[i] = u_a.init_budget
            queue[i] = u_a.queue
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
                    dist[i_a][i_b]= delays.dist_between_2_devices(u_a,u_b)


        actions = test_only(agents,time_step,platoon_score,dist, cpu_caps,prev_budgets,budgets,init_budgets,queue)
        return actions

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

def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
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
        selected_workers = VDN(sim.VDN_model,sim.simulation_sec,users_out_of_range, cpu_caps)
        selected_workers = [-1 if s == 4 else s for s in selected_workers]
        #singleselected_workers = [-1 if s == 4 else s for s in selected_workers[0]]
        #selected_workers = sorters.fix_repeated_once(selected_workers)
        for i,u in enumerate(users_out_of_range):

            if selected_workers[i] == 4:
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
    return selected_workers_dict,None, users_with_no_worker_percentage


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
    os.chdir("/home/zaki/Desktop/Projects/PlatoonMigrate/src/decisions/MultiAgent")

    class DQRN_Hyp():
        batch_size = 500
        gamma = 0.99
        learning_rate = 1e-3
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
        #env = Switch(num_agents=n_agents)
    hyp = DQRN_Hyp()

    n_agents = 10
    action_dim = 4+1
    state_dim =   10+  (action_dim-1)
    VDN_model = CentralisedAgents(hyp, state_dim, action_dim, n_agents)
    

    VDN_model = torch.load('/home/zaki/Desktop/Projects/PlatoonMigrate/assets/pickles/models/'+model_name+'.torch', map_location=torch.device('cpu'))
    return VDN_model