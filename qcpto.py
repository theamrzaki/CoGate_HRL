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



# register all scenario with env class
REGISTRY = {}
REGISTRY["raod"] = {}
policy_mapping_dict = {
    "road": {
        "description": "two team cooperate",
        "team_prefix": ("1","2","3","4","5","6","7","8","9","10"),
        "all_agents_one_policy": True,
        "one_agent_one_policy": True,
    },
}
class qcptoEnv(MultiAgentEnv):

    def __init__(
        self, env_config
    ):
        log_dir = "looogs"
        self.writer = SummaryWriter(log_dir)
        self.utility = np.array(self._load("/home/zaki/Desktop/Projects/MARLlib-qcpto/data/ROUND_4Nov_utility_decimal_opti_xy.pkl.pkl")*20)
        ##self.cpu_caps = [1,5,5,1]
        ##self.original_cap = copy.deepcopy(self.cpu_caps)

        map = env_config["map_name"]
        env_config.pop("map_name", None)

        #self.env = REGISTRY[map](**env_config)

        self.rotate = 0
        self.all_combinations = []
        value_range = [2,3]
        self.all_combinations = list(product(value_range, repeat=4))
        value_range = [3,4]
        self.all_combinations.extend(list(product(value_range, repeat=4)))
        value_range = [4,5]
        self.all_combinations.extend(list(product(value_range, repeat=4)))
        value_range = [5,6]
        self.all_combinations.extend(list(product(value_range, repeat=4)))
        value_range = [6,7]
        self.all_combinations.extend(list(product(value_range, repeat=4)))
        random.shuffle(self.all_combinations)
        self.cpu_caps = self.all_combinations[0]

        self.num_agents = 10
        self.n_workers = 4
        self.episode_limit = 9
        self.current_episode = 0
        self.agents = ["AV"+str(i) for i in range(self.num_agents )]
        
        self.action_dim = self.n_workers +1 #for the case of -1  # 4+1
        self.state_dim =   self.num_agents+  (self.action_dim-1)  # 10+4

        self.action_space = gym.spaces.Discrete(self.action_dim) 
        self.observation_space = GymDict({"obs": Box(
            low=0,
            high=100,
            shape=(self.state_dim,),
            dtype=np.dtype("float64"))})
        
        self.time_step = 0 
        self.n_actions = self.action_dim
        self.obs,_,_,_ = self._qcpto_env_step([0 for n in range(10)])

        env_config["map_name"] = map
        self.env_config = env_config

        self.time_step_perception = []
        self.time_step_delay = []
        self.time_step_pen_delay =[]
        self.time_step_reward = []
        

    def get_env_info(self):
        env_info = {
            "space_obs": self.observation_space,
            "space_act": self.action_space,
            "num_agents": self.num_agents,
            "episode_limit": 5000,
            "policy_mapping_info": policy_mapping_dict
        }
        return env_info
    

    def step(self, _actions):
        """Returns reward, terminated, info."""
        if th.is_tensor(_actions):
            actions = _actions.cpu().numpy()
        else:
            actions = _actions
        self.time_step += 1
        observations, r, done_list, infos = self._qcpto_env_step(list(actions.values()))
        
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

        return obs, rewards, dones, {}

  
    def reset(self):
        ##"""Returns initial observations and states."""
        self.time_step = 0
        self.current_episode += 1
        print(self.current_episode)
        #self._rotate_capabilities(self.original_cap,self.current_episode)
        if self.rotate < len(self.all_combinations)-1:
            self.cpu_caps = self.all_combinations[self.rotate]
            self.rotate +=1
        else:
            self.rotate  = 0
            random.shuffle(self.all_combinations)
            self.cpu_caps = self.all_combinations[self.rotate]
        obs = {}
        for i, name in enumerate(self.agents):
            obs[name] = {"obs": np.array([0 for i in range(self.state_dim)])}
        
        self.writer.add_scalar("qcpto/perception",np.mean(self.time_step_perception),self.current_episode)
        self.writer.add_scalar("qcpto/delay",np.mean(self.time_step_delay),self.current_episode)
        self.writer.add_scalar("qcpto/pen_delay",np.mean(self.time_step_pen_delay),self.current_episode)
        self.writer.add_scalar("qcpto/reward",np.mean(self.time_step_reward),self.current_episode)
        self.time_step_perception = []
        self.time_step_pen_delay = []
        self.time_step_delay = []
        self.time_step_reward = []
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
                return (delay -deadline)* 10000 , delay 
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
            s = [round(ss,-1) for ss in s]
            state = np.append(s,[c for c in self.cpu_caps ])
            states_appended.append(state)
        return np.array(states_appended)
    
    def _penalty_var(self,actions):
        var = sum(Counter(actions).values())/len(Counter(actions).values())
        return var
    
    def _qcpto_env_step(self, actions):
        utility = self.utility[self.current_episode][self.time_step]
        actions = np.array(actions)

        reward_fn = []
        perception_sum_eq_list = []
        pen_deadline_sum = []
        delay_users = []

        delay_list = self._get_delays(actions)
        var = self._penalty_var(actions)
        for a in range(self.num_agents):
            perception_per_user = 1
            pen_deadline ,delay_of_user   = self._penalty_deadline(delay_list,actions,a)
            for i in range(self.n_workers):
                sum_for_i =sum(self._get_x(actions,a,i)*self._get_x(actions,b,i)*(self.if_0(utility[a,b])) for b in range(self.num_agents) if a!=b)
                perception_per_user += sum_for_i

            reward_fn.append(((perception_per_user)-(pen_deadline))  )
            pen_deadline_sum.append(pen_deadline)
            delay_users.append(delay_of_user)
            perception_sum_eq_list.append(perception_per_user)
            #perception_sum_eq += perception_per_user
        if self.time_step != self.episode_limit:
            next_utility = self.utility[self.current_episode][self.time_step+1]
            next_state_n = self._get_state(next_utility)
            done_n = [0 for n in range(self.num_agents)]
        else:
            next_utility = self.utility[self.current_episode][-1]
            next_state_n = self._get_state(next_utility)
            done_n = [1 for n in range(self.num_agents)]

        infos = {
            "delay_list":np.array(delay_users).mean(),
            "pen_delay":sum(pen_deadline_sum),
            "perception_sum_eq":sum(perception_sum_eq_list)
        }
        return next_state_n,reward_fn,done_n,infos



if __name__ == '__main__':
    # register new env
    ENV_REGISTRY["qcpto"] = qcptoEnv
    # initialize env
    env = marl.make_env(environment_name="qcpto", map_name="road", abs_path="../../examples/config/env_config/qcpto.yaml")
    # pick mappo algorithms
    mappo = marl.algos.vdn(hyperparam_source="mpe")
    # customize model
    model = marl.build_model(env, mappo, {"core_arch": "mlp", "encode_layer": "500-500-500"})
    # start learning
    mappo.fit(env, model, local_mode=True, num_gpus=1,
              num_workers=2, share_policy='all', checkpoint_freq=1)
