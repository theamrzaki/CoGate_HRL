import numpy as np
from ray.rllib.env.multi_agent_env import MultiAgentEnv
from gym.spaces import Dict as GymDict, Box
from marllib import marl
from marllib.envs.base_env import ENV_REGISTRY


import gym
import torch as th
import pickle
from collections import Counter
import collections
import copy
from itertools import product
import random
from torch.utils.tensorboard import SummaryWriter
from assets    import delays
from src.migration import run_offloading_if_needed,log_redundancy_with_perception_intensity
from src.sender import users_send_data

class qcptoEnv(MultiAgentEnv):

    def __init__(
        self, env_config
    ):
        ##self.utility = np.array(self._load("/home/zaki/Desktop/Projects/MARLlib-qcpto/data/ROUND_4Nov_utility_decimal_opti_xy.pkl.pkl")*20)


        map = env_config["map_name"]
        env_config.pop("map_name", None)

        self.num_agents = 10
        self.n_workers = 4
        self.episode_limit = 9
        self.current_episode = 0
        self.agents = ["AV"+str(i) for i in range(self.num_agents )]
        
        self.action_dim = self.n_workers +1 #for the case of -1  # 4+1
        self.state_dim =   self.num_agents+  (self.action_dim-1) #+1 # 10+4

        self.action_space = gym.spaces.Discrete(self.action_dim) 
        self.observation_space = GymDict({"obs": Box(
            low=0,
            high=100,
            shape=(self.state_dim,),
            dtype=np.dtype("float64"))})
        

        env_config["map_name"] = map
        self.sim = env_config["sim"]
        print([u.id for u in self.sim.users])
        self.cpu_caps = [w.cpuFreq for w in self.sim.workers]
        
        self.env_config = env_config

        self.time_step = 0 
        self.n_actions = self.action_dim
        
        ##self.obs,_,_,_ = self._qcpto_env_step(np.full(shape=(10,10),fill_value=0),[0 for n in range(10)])
        self.obs = None
        self.time_step_perception = []
        self.time_step_delay = []
        self.time_step_pen_delay =[]
        self.time_step_reward = []
        
        
    def set_sim(self,sim):
        self.sim = sim
        

    def get_env_info(self):
        policy_mapping_dict = {
            "road": {
                "description": "two team cooperate",
                "team_prefix": ("1","2","3","4","5","6","7","8","9","10"),
                "all_agents_one_policy": True,
                "one_agent_one_policy": True,
            },
        }
        env_info = {
            "space_obs": self.observation_space,
            "space_act": self.action_space,
            "num_agents": self.num_agents,
            "episode_limit": 1,
            "policy_mapping_info": policy_mapping_dict
        }
        return env_info
    

    def step(self, _actions):
        """Returns reward, terminated, info."""
        if th.is_tensor(_actions):
            actions = _actions.cpu().numpy()
        else:
            actions = _actions
        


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
        print(list(actions.values()))
        observations, r, done_list, infos = self._qcpto_env_step(platoon_score,list(actions.values()))
        action_amender = infos["action_amended"]
        #self.obs = obs
        #done = False
        #if all(done_list):
        #    done = True

        ##return self.obs,sum(rewards), done, infos
    

        rewards = {}
        obs = {}
        for i, key in enumerate(_actions.keys()):
            rewards[key] = r[i]
            obs[key] = {
                "obs": np.array(observations[i])
            }
        dones = {"__all__": True if sum(done_list) == self.num_agents else False}
        if all(done_list):
            done = True
        
        self.time_step_perception.append(infos["perception_sum_eq"])
        self.time_step_delay.append(infos["delay_list"])
        self.time_step_pen_delay.append(infos["pen_delay"])
        self.time_step_reward.append(sum(r))
        if self.time_step >0:
            selected_workers = action_amender ####list(actions.values())
            selected_workers_dict = {}
            selected_workers = [-1 if s == 4 else s for s in selected_workers]
            for i,u in enumerate(self.sim.users):
                selected_workers_dict[u] = selected_workers[i]
                if selected_workers[i] == 4:
                    selected_workers[i] = -1
                if u.budget >0:
                    pass
                else:
                    selected_workers[i] = -1
            #print("selected_workers",selected_workers)
                if selected_workers[i] != -1:
                    u.budget -=1
                    
            print("self.time_step",self.time_step)
            run_offloading_if_needed(self.sim.users,self.sim.workers,selected_workers_dict,self.sim.log,-1)
            self.sim.first_offlading = True #to just run first offloading (for case of no migration)

            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.sim.users,self.sim.workers,None,self.sim.log,self.sim)
            self.sim.simulation_sec = self.time_step
            
            log_redundancy_with_perception_intensity(self.sim.users,self.sim.workers,selected_peers=None,sim=self.sim)
    
            self.sim.log._print_step(None)
        self.time_step += 1
        return obs, rewards, dones, {}

  
    def reset(self):
        ##"""Returns initial observations and states."""
        self.time_step = 0
        self.current_episode += 1
        print("self.current_episode",self.current_episode)
        obs = {}
        for i, name in enumerate(self.agents):
            obs[name] = {"obs": np.array([0 for i in range(self.state_dim)])}
        
        self.time_step_perception = []
        self.time_step_pen_delay = []
        self.time_step_delay = []
        self.time_step_reward = []
        self.sim.print_stats()
        return obs

    def save_replay(self):
        """Save a replay."""
        pass

    def get_stats(self):
        return  {}

    #--------------------------------------------#
    #---------private functions------------------#
    #--------------------------------------------#
    def _rotate_capabilities(self, capabilities,i):
        d = collections.deque(capabilities)
        d.rotate(i)
        return list(d)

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

    def _penalty_deadline(self,delay_list,actions,user_index):
        worker_occupied = actions[user_index]
        deadline = 0.5 #const for all users
        if worker_occupied<4:# for case of when no worker occupied
            delay = delay_list[worker_occupied]
            if delay > deadline:
                return (delay -deadline)* 200 , delay 
            else:
                return 0,delay
        else:
            return 0,0
        
    def if_0(self,utility):
        #if utility == 0 :
        #    return -5
        #else:
        return utility
    
    def _get_state(self,agents_utilites):
        states_appended = []
        for i,s in enumerate(agents_utilites):
            s = [round(ss) for ss in s]
            state = np.append(s,[c for c in self.cpu_caps ])
            #state = np.append(state,self.sim.users[i].budget)
            states_appended.append(state)
        print(self.cpu_caps)
        return np.array(states_appended)
    
    def _penalty_var(self,actions):
        var = sum(Counter(actions).values())/len(Counter(actions).values())
        return var
    
    def _get_num_coop_users(self,actions,user_index):
        worker_occupied = actions[user_index]
        number_of_users_cooperating = Counter(actions)[worker_occupied]
        return number_of_users_cooperating
    
    def _penalty_single_users(self,actions,user_index):
        pen = 0
        number_of_users_cooperating = self._get_num_coop_users(actions,user_index)
        if number_of_users_cooperating<2:
            pen = 1
        return pen
    
    def _qcpto_env_step(self,utility, actions):
        actions = np.array(actions)
        action_amended = []

        reward_fn = []
        perception_sum_eq_list = []
        pen_deadline_sum = []
        delay_users = []
        pen_single_user_list = []
        pen_single_user_list_amended = []


        delay_list = self._get_delays(actions)
        var = self._penalty_var(actions)
        for a in range(self.num_agents):
            perception_per_user = 1
            pen_single_user          = self._penalty_single_users(actions,a)
            pen_deadline ,delay_of_user   = self._penalty_deadline(delay_list,actions,a)

            if pen_single_user == 1 and actions[a]!=4:
                exclude_index = actions[a]
                min_non_zero_index = min(
                    (index, value) for index, value in enumerate(delay_list) if value != 0 and index != exclude_index
                )[0]
                action_amended.append(min_non_zero_index)
            else:
                action_amended.append(actions[a])


            for i in range(self.n_workers):
                sum_for_i =sum(self._get_x(actions,a,i)*self._get_x(actions,b,i)*(self.if_0(utility[a,b])) for b in range(self.num_agents) if a!=b)
                perception_per_user += sum_for_i

            reward_fn.append(((perception_per_user)-(pen_deadline))  )
            pen_deadline_sum.append(pen_deadline)
            delay_users.append(delay_of_user)
            perception_sum_eq_list.append(perception_per_user)
            if actions[a]!=4:
                pen_single_user_list.append(pen_single_user)

        for a in range(self.num_agents):
            pen_single_user  = self._penalty_single_users(action_amended,a)
            if actions[a]!=4:
                pen_single_user_list_amended.append(pen_single_user)



            #perception_sum_eq += perception_per_user
        if self.time_step != self.episode_limit:
            next_utility = utility
            next_state_n = self._get_state(next_utility)
            done_n = [0 for n in range(self.num_agents)]
        else:
            next_utility = utility
            next_state_n = self._get_state(next_utility)
            done_n = [1 for n in range(self.num_agents)]
        if sum(pen_single_user_list_amended) == 1:
            print()
        print("single:" ,sum(pen_single_user_list) , "amended:",sum(pen_single_user_list_amended))
        infos = {
            "delay_list":np.array(delay_users).mean(),
            "pen_delay":sum(pen_deadline_sum),
            "perception_sum_eq":sum(perception_sum_eq_list),
            "action_amended":action_amended
        }
        return next_state_n,reward_fn,done_n,infos


