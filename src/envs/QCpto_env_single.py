import gym
from gym import spaces
from stable_baselines3 import A2C
from stable_baselines3.common.evaluation import evaluate_policy
from torch.utils.tensorboard import SummaryWriter
from stable_baselines3 import DQN

import numpy as np
import pickle
import random
from collections import Counter

from assets    import delays
from src.migration import run_offloading_if_needed,log_redundancy_with_perception_intensity
from src.sender import users_send_data

class qcptoEnv_single(gym.Env):

    def __init__(
        self,sim
    ):
        super(qcptoEnv_single, self).__init__()

        self.num_agents = 10
        self.n_workers = 4
        self.episode_limit = 9

        self.action_dim = self.n_workers +1 #for the case of -1  # 4+1
        self.state_dim =   self.num_agents+  (self.action_dim-1)  # 10+4

        self.observation_space = spaces.Box(
            low=0,
            high=100,
            shape=((self.num_agents*self.num_agents)+  (self.action_dim-1),),
            dtype=np.dtype("float64"))

        self.action_space = spaces.MultiDiscrete([5] * self.num_agents)
        self.sim = sim
        self.cpu_caps = [w.cpuFreq for w in self.sim.workers]
        self.state = np.zeros(((self.num_agents*self.num_agents)+  (self.action_dim-1)))

        self.episode_length = 9
        self.rotate = 0
        
        self.time_step = 0
        self.current_episode = 0

        self.time_step_perception = []
        self.time_step_delay = []
        self.time_step_pen_delay =[]
        self.time_step_reward = []
        self.time_opti_objective = []
        self.time_step_fcs_perception = []
        self.time_step_diff_perception_fcs = []

    def step(self, _actions):


        for u in self.sim.users:
            u.update_x_y_dir_speed()
        delays.cars_within_sensor(self.sim.users,self.sim)

        platoon_score = np.full(shape=(10,10),fill_value=0)
        users_need_to_offload = []
        i_a = -1
        for _,u_a in enumerate(self.sim.users):
            if u_a.current_mask != 0:
                i_a += 1
                users_need_to_offload.append(u_a)
            i_b = -1
            for _,u_b in enumerate(self.sim.users):
                if u_b.current_mask != 0:
                    i_b += 1
                if u_a.current_mask != 0 and u_b.current_mask!= 0:
                    score = u_a.get_utility_user_user(u_b)
                    platoon_score[i_a][i_b]= score

        self.time_step += 1
        observations, r, done_list, infos = self._qcpto_env_step(platoon_score,list(_actions))
        reward = sum(r)
        done = False
        if all(done_list):
            done = True
        else:
            done = False

        self.time_step_perception.append(infos["perception_sum_eq"])
        self.time_step_delay.append(infos["delay_list"])
        self.time_step_pen_delay.append(infos["pen_delay"])
        
        self.time_step_reward.append(reward)
        if self.time_step >0:
            selected_workers = list(_actions)
            selected_workers_dict = {}
            selected_workers = [-1 if s == 4 else s for s in selected_workers]
            for i,u in enumerate(self.sim.users):
                selected_workers_dict[u] = selected_workers[i]
                if selected_workers[i] == 4:
                    selected_workers[i] = -1
            #print("selected_workers",selected_workers)
            print("self.time_step",self.time_step)
            run_offloading_if_needed(self.sim.users,self.sim.workers,selected_workers_dict,self.sim.log,-1)
            self.sim.first_offlading = True #to just run first offloading (for case of no migration)

            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.sim.users,self.sim.workers,None,self.sim.log,self.sim)
            self.sim.simulation_sec = self.time_step
            
            log_redundancy_with_perception_intensity(self.sim.users,self.sim.workers,selected_peers=None,sim=self.sim)
    
            self.sim.log._print_step(None)
        return observations, reward, done, {}

    def reset(self):
        ##"""Returns initial observations and states."""
        self.time_step = 0
        self.current_episode += 1
        print("current_episode",self.current_episode)
        self.state = np.zeros(((self.num_agents*self.num_agents)+  (self.action_dim-1)))
        
        self.time_step_perception = []
        self.time_step_pen_delay = []
        self.time_step_delay = []
        self.time_step_reward = []
        self.sim.print_stats()
        return self.state

    #--------------------------------------------#
    #---------private functions------------------#
    #--------------------------------------------#

    def _load(self,filename):
        return pickle.load( open(filename, "rb" ) )
    
    def _get_x(self,actions,a,i):
        """
            x --> input of user length with worker indexes
            a --> user
            i --> required worker
        """
        if actions[a] == float(i):
            return 1
        else:
            return 0
        
    def _computation_delay(self,num_users_coop, capacity):
        """ 
            4e8*5 / 2e9 
        """
        comp_req = 4e8 #constant for now
        delay = (num_users_coop * comp_req)/(capacity*1e9)
        return delay

    def _get_delays(self,actions):
        """
            actions = [0,1,0,0]
            capabilities = [2,4]
            _get_delays(actions,capabilities)
        """
        usage_list = Counter(actions)
        delay_list = []
        for i,c in enumerate(self.cpu_caps):
            num_users_at_worker = usage_list[i]
            delay = self._computation_delay(num_users_at_worker,c)
            delay_list.append(delay)
        return delay_list

    
    def _custom_exponential_function(self,p,avg_delay):
        if p == 0:
            reward =  -1
            pen_delay = 0
            final_reward = reward
            return final_reward, reward , pen_delay
        #if fcs_reslt>p:
        reward = (p**2)/100 ##(p/fcs_reslt)*100#(p**2)/100
        #else:
        #    reward = p
        pen_delay = 0
        if avg_delay>0.5:
            pen_delay = (avg_delay-0.5)*-100 - 10
            final_reward =  (reward)*0.1 + pen_delay 
        else:
            pen_delay = 0
            final_reward =  (reward) 

        return final_reward, reward, pen_delay

    def _get_state(self,agents_utilites):
        states_appended = []
        for i,s in enumerate(agents_utilites):
            s = [round(ss) for ss in s]
            states_appended.append(s)
        states_appended = np.array(states_appended).reshape(10*10)
        state = np.append(np.array([c for c in self.cpu_caps ]),states_appended)
        return state
    
    def _penalty_deadline(self,delay_list,actions,user_index):
        worker_occupied = actions[user_index]
        deadline = 0.5 #const for all users
        if worker_occupied<4:# for case of when no worker occupied
            delay = delay_list[int(worker_occupied)]
            if delay > deadline:
                return 0,delay
            else:
                return 0,delay
            #if delay > deadline:
            #    return 50 , delay 
            #else:
            #    return 0,delay
        else:
            return 0,0
        
    def _penalty_var(self,actions):
        var = sum(Counter(actions).values())/len(Counter(actions).values())
        return var
    
    def _qcpto_env_step(self,utility, actions):
        actions = np.array(actions)
        
        reward_fn = []
        perception_sum_eq_list = []
        pen_deadline_sum = []
        delay_users = []

        delay_list = self._get_delays(actions)
        var = self._penalty_var(actions)

        utilized_delay = [d for d in delay_list if d!=0]
        len_utilized_delay = len(utilized_delay)
        if len(utilized_delay) == 0:
            len_utilized_delay = 1
        avg_delay = sum(utilized_delay)/len_utilized_delay
        totoal_percpetion = 0

        for a in range(self.num_agents):
            ##perception_per_user = 0
            _ ,delay_of_user   = self._penalty_deadline(delay_list,actions,a)
            for i in range(self.n_workers):
                sum_for_i =sum(self._get_x(actions,a,i)*self._get_x(actions,b,i)*(utility[a,b]) for b in range(self.num_agents) if a!=b)
                totoal_percpetion += sum_for_i
            
        
        final_reward , perception_reward , pen_deadline = self._custom_exponential_function(totoal_percpetion,avg_delay)
        reward_fn.append(final_reward)
        pen_deadline_sum.append(pen_deadline)
        delay_users.append(delay_of_user)
        perception_sum_eq_list.append(totoal_percpetion)
        if self.time_step != self.episode_limit:
            next_utility = utility
            next_state_n = self._get_state(next_utility)
            done_n = [0 for n in range(self.num_agents)]
        else:
            next_utility = utility
            next_state_n = self._get_state(next_utility)
            done_n = [1 for n in range(self.num_agents)]
        infos = {
            "delay_list":np.array(delay_users).mean(),
            "pen_delay":sum(pen_deadline_sum),
            "perception_sum_eq":sum(perception_sum_eq_list)
        }
        return next_state_n,reward_fn,done_n,infos

