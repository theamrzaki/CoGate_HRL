import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
from tqdm.auto import tqdm
import time
import os 
from os import listdir
from os.path import isfile, join
import random
from timeit import default_timer as timer
import pickle
#import torch
#import torch.nn as nn
#import torch.optim as optim
#import torch.nn.functional as F
#import torchvision.transforms as T
from random import choices
#from decisions.test import Perception_only_gurobi
import copy

from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel


from src.decisions import Delay_Perception,Delay_Perception_Quality_utility_peer,Delay_Perception_Quality_utility_fcs,Delay_Perception_Quality_PathLoss_MTHG,Delay_Perception_Quality_utility_mutual_benefit,Delay_Perception_Quality_utility,Perception_only,Perception_only_starting,Delay_Perception_Quality_utility_peer_2_GA
from src.decisions import Delay_Perception_Quality_utility_budget,Delay_Perception_Quality_utility_peer,Delay_Perception_Quality_utility_peer_2,Random_CPTO,Delay_Perception_Quality_utility_budget_lyapnouv_fixed
from src.migration import run_offloading_if_needed,log_redundancy_with_perception_intensity,log_used_workers
from src.logger import logger
from src.sender import users_send_data
from assets.helpers import random_folders,sorters,saver_loader
from assets    import services,static_evenly_distributed,delays,path_loss

from src.decisions.MultiAgent.DuelingLSTMCritic import DuelingLSTMCritic
from src.decisions.MultiAgent.EpisodeBuffer import EpisodeBuffer
from src.decisions.MultiAgent.EpisodeMemory import EpisodeMemory
from src.decisions.MultiAgent.single_agent import SingleAgent
from src.decisions.MultiAgent.CentralisedAgents import CentralisedAgents

#from src.decisions.DROO import memory
import concurrent.futures
from multiprocessing import Manager

global global_model_name
class simulation:
    def __init__(self,experiment_name,trajectories,trajectories_title,moving_workers,num_users,num_moving_workers,
                cpuFreq_static_limit,cpuFreq_moving_limit,cpu_base,deadline,cluster_modifier,upBW_DSRC_limit,upBW_LTE_limit,power_static,power_moving,perception_limit,quality_limit,
                minutes,quality_memory,peer_limit,
                comm_range_static,comm_range_moving,interferance_range,perception_mask,car_perception_range,perception_range,
                vel_thr,
                System_Model,Solve_Method,DQN_Train,priorities,weights,constraints,
                batch,
                 migrate,model_name,budget,required_budget=-1,
                 random_scheule_budget=False,limit_50percent=False,limit_10percent=False,agg_latency=0,bids=0,bid_factor=0,subsetusers=0):

        self.home_folder = "/home/zaki/Desktop/Projects/PlatoonMigrate"
        self.experiment_name = experiment_name

        
        self.simulation_sec = 0 

        self.V = 30#0.0000055 #1e-05
        self.budget = budget
        self.required_budget = required_budget
        self.random_scheule_budget = random_scheule_budget
        self.limit_50percent = limit_50percent
        self.limit_10percent = limit_10percent
        self.agg_latency = agg_latency
        self.bids = bids
        self.bid_factor = bid_factor

        self.num_users = num_users
        self.num_moving_workers = num_moving_workers
        self.moving_workers = moving_workers
        ##self.cpuFreq_static_limit = cpuFreq_static_limit
        self.cpuFreq_moving_limit = cpuFreq_moving_limit
        self.cpu_base = cpu_base
        self.deadline = deadline
        self.cluster_modifier = cluster_modifier
        self.upBW_DSRC_limit = upBW_DSRC_limit
        self.upBW_LTE_limit = upBW_LTE_limit
        self.power_static = power_static
        self.power_moving = power_moving
        self.perception_limit = perception_limit
        self.perception_mask = perception_mask

        self.predicted_true = 0 
        self.predicted_wrong = 0

        self.timesteps = 10
        self.num_users_in_episode = subsetusers
        self.minutes = minutes
        self.quality_memory = quality_memory
        self.peer_limit = peer_limit
        
        self.train_minutes = 15 #when training --> train on 15 minutes instead of just 5
        self.comm_range_static = comm_range_static
        self.comm_range_moving = comm_range_moving
        self.interferance_range = interferance_range
        self.car_perception_range = car_perception_range
        self.perception_range = perception_range
        
        self.vel_thr = vel_thr

        self.System_Model = System_Model
        self.Solve_Method = Solve_Method
        self.DQN_Train = DQN_Train
        self.priorities = priorities
        self.weights = weights
        self.constraints = constraints
        self.perception_limit = perception_limit
        self.quality_limit = quality_limit

        self.last_reward = 0
        self.last_state = 0

        self.batch = batch
        self.timestr = time.strftime("%d-%h-(%H#%M#%S)")
        self.trajectories_title = trajectories_title
        self.trajectories = trajectories
        self.model_name = model_name
        global_model_name = model_name
        
        self.migrate = migrate

        self._paths_create()
        self.log = logger(self)
        #TODO  case of heursitic
        if self.experiment_name != "test":
            if self.System_Model == SystemModel.NO_OFFLOADING:
                rands = random_folders.create_random_folder(self.sim_folder + "/" + "_Random_integers_1_10.txt")
            else: #for (DelayOnly)
                rands = random_folders.read_random_file(self.rand_folder + "/" + "_Random_integers_1_10.txt")
        else:
            rands = random_folders.read_random_file("/home/zaki/Desktop/Projects/PlatoonMigrate/_Random_integers_1_10.txt")

        self.rands = rands
        self.cpuFreq_static_limit = cpuFreq_static_limit#sorters.get_comp_caps(cpu_base,self.rands[0])

        users,workers = self._initalize_users_workers(trajectories,moving_workers,num_users,num_moving_workers,
                                                    comm_range_static,comm_range_moving,perception_mask,car_perception_range,
                                                    self.cpuFreq_static_limit,cpuFreq_moving_limit,upBW_DSRC_limit,upBW_LTE_limit,power_static,power_moving,perception_limit,quality_limit,
                                                    minutes,
                                                    rands,required_budget,bids)

        self.users:list[user] = users
        self.workers:list[worker] = workers
        self.init_association_quality()
        self.init_recieved_rssi()
        return

    def init_association_quality(self):
        self.association_quality = np.full(shape=(len(self.users)),fill_value=0)#--> 1 score
        self.association_quality_number_of_updates = np.full(shape=(len(self.users),len(self.workers)),fill_value=1)
        return

    def init_recieved_rssi(self):
        self.recieved_rssi = np.full(shape=(len(self.users),len(self.workers)),fill_value=1)
        self.recieved_rssi_number_of_updates = np.full(shape=(len(self.users),len(self.workers)),fill_value=1)
        return

    def _paths_create(self):       
        self.priority = ""
        if self.System_Model == SystemModel.NO_OFFLOADING or self.System_Model == SystemModel.AD_HOC:
            self.sim_folder = "("+self.System_Model.name+")"
        else:

            if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_VDN:
                self.sim_folder = "("+self.Solve_Method.name+")"+"("+self.model_name+")"

            if self.random_scheule_budget or self.limit_50percent or self.limit_10percent:
                if self.random_scheule_budget:
                    self.sim_folder = "("+self.Solve_Method.name+"_random_scheule_budget)"
                if self.limit_50percent:
                    self.sim_folder = "("+self.Solve_Method.name+"_limit_50percent)"
                if self.limit_10percent:
                    self.sim_folder = "("+self.Solve_Method.name+"_limit_10percent)"
            else:
                self.sim_folder = "("+self.Solve_Method.name+")"

        #users_movingworkers  folder
        if not os.path.exists(os.path.join(self.home_folder ,"sims", self.experiment_name)):
            os.mkdir(os.path.join(self.home_folder ,"sims", self.experiment_name))
        folder_with_users_movingworkers = os.path.join(self.home_folder ,"sims", self.experiment_name, "(U_"+str(self.num_users_in_episode)+")"+"("+str(self.cpu_base)+"m)"+"("+str(self.required_budget)+"budget)"+"("+self.trajectories_title+")"+"("+str(self.deadline)+")"+"("+str(self.car_perception_range)+")"+"("+str(self.bid_factor)+")")
        if not os.path.exists(folder_with_users_movingworkers):
            os.mkdir(folder_with_users_movingworkers)
        
        #users_movingworkers_batch  folder
        folder_with_users_movingworkers_batch = os.path.join(folder_with_users_movingworkers , self.batch)
        if not os.path.exists(folder_with_users_movingworkers_batch):
            os.mkdir(folder_with_users_movingworkers_batch)
        
        self.rand_folder = os.path.join(folder_with_users_movingworkers , self.batch,"(NO_OFFLOADING)")

        self.sim_folder =  os.path.join(folder_with_users_movingworkers , self.batch,self.sim_folder)
        self.sim_folder_results = os.path.join(folder_with_users_movingworkers)
        try:
            os.mkdir(self.sim_folder)
        except:
            pass




    def _initalize_users_workers(self,trajectories_path,moving_workers,num_users,num_moving_workers,
                                    comm_range_static,comm_range_moving,perception_mask,car_perception_range,
                                    cpuFreq_static_limit,cpuFreq_moving_limit,upBW_DSRC_limit,upBW_LTE_limit,power_static,power_moving,perception_limit,quality_limit,
                                    minutes,
                                    rands,required_budget,bids):
        trajectories = [join(trajectories_path,"user", f) for f in listdir(trajectories_path+"/user") if isfile(join(trajectories_path,"user", f))]
        trajectories = sorted(trajectories, key=lambda x: int(os.path.splitext(x.split('__')[1])[0]))
        #trajectories = trajectories[0::4] #--> 80    #[0::3] #--> 80   [0::4] #--> 60
        #random.seed(10)
        #trajectories = random.sample(trajectories, num_users)   
        users = [] 
        workers = []

        #perception_limit = [int(num_users/30),int(num_users/31)]
        #if num_moving_workers == 10:
        #    rssi_limit = [50]#--> -0.5 score
        #elif num_moving_workers == 15:
        #    rssi_limit = [55]
        #elif num_moving_workers == 20:
        #    rssi_limit = [60]
        #elif num_moving_workers == 25:
        #    rssi_limit = [65]
        #elif num_moving_workers == 30:
        #    rssi_limit = [70]
        rssi_limit = [12]#--> -0.5 score
        ##########################################random.seed(self.rands[0])#returned back after creating dataset
        u_id = 0
        w_id = 0
        ###budget_list = [3,9]
        while True:
            if u_id < num_users:
                req_perception = car_perception_range[u_id%len(car_perception_range)]
                if required_budget == -1:
                    budget = random.randint(1,10) #random.randint(5,8)#
                else:
                    budget = 1#required_budget#1#budget_list[rands[u_id]%len(budget_list)]#random.randint(required_budget-1,required_budget+1)
                u = user(id=u_id, upBW_DSRC_limit=upBW_DSRC_limit[rands[u_id]%len(upBW_DSRC_limit)], 
                                  upBW_LTE_limit=upBW_LTE_limit[rands[u_id]%len(upBW_LTE_limit)], downBW=15, minutes=minutes,
                         perception_required=perception_limit[rands[u_id]%len(perception_limit)],
                         rssi_required = rssi_limit[rands[u_id]%len(rssi_limit)],
                         quality_limit = quality_limit[rands[u_id]%len(quality_limit)],
                         perception_mask = perception_mask[u_id%len(perception_mask)],
                         car_perception_range = req_perception,budget=budget)
                u.set_service(services.Image)
                #if req_perception == 10:
                u.set_computation_req(3e8)
                #elif req_perception == 30:
                #    u.set_computation_req(5e8)
                u.service.deadline = self.deadline * 1000
                u.set_input_file(trajectories[u_id],self.DQN_Train,self.minutes)
                users.append(u)
                u_id+=1
            else:
                break
        
        trajectories = [join(trajectories_path,"worker", f) for f in listdir(trajectories_path+"/worker") if isfile(join(trajectories_path,"worker", f))]
        trajectories = sorted(trajectories, key=lambda x: int(os.path.splitext(x.split('__')[1])[0]))
        #random.seed(10)
        #trajectories = random.sample(trajectories, num_moving_workers)       
        while True:
            if moving_workers:
                if w_id < num_moving_workers:
                    w = worker(id=w_id,cpuFreq=cpuFreq_moving_limit[rands[u_id]%len(cpuFreq_moving_limit)] ,ram=64,upBw=150,downBw=150,power=power_moving,comm_range = comm_range_moving,Worker_Type_=Worker_Type.Moving)
                    w.set_input_file(trajectories[w_id],self.DQN_Train,self.minutes)
                    
                    workers.append(w)
                    w_id +=1
                else:
                    break
            

        workers.extend(static_evenly_distributed.add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE = comm_range_static,cpuFreq_limit=cpuFreq_static_limit,power_static=power_static,rands=rands,bids=bids))

        return users,workers


    def run_simulation(self):
        if self.System_Model == SystemModel.ONE_LEVEL_OFFLOADING:
            self._one_level_offloading_episodes()
        elif self.System_Model == SystemModel.PEER_OFFLOADING:
            self._peer_offloading()
        elif self.System_Model == SystemModel.NO_OFFLOADING:
            return
            self._no_offloading()
        elif self.System_Model == SystemModel.CREATE_DATA_SET:
            self._no_offloading()
        elif self.System_Model == SystemModel.DQN:
            self._DLO()
        
    def _one_level_offloading(self):
        first_offlading = False
        for sec in tqdm(range(60), position=0, leave=True): #each second
            if sec == 0:
                    #skip the first 15 seconds
                    #25 +10ep for the simple scenario
                    for _ in range(18):
                        for u in self.users:
                            u.update_x_y_dir_speed()
                    delays.cars_within_sensor(self.users,self)         
                    self.users = copy.deepcopy(random.sample([u for u in self.users if u.current_mask != 0],10))
                    continue
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    #move moving worker according to its file
                    w.update_x_y_dir_speed()
            
            delays.cars_within_sensor(self.users,self)
            print(sec)
            start = timer()
            try:
                if sec % 1 == 0:
                    if self.Solve_Method == SolveMethod.DELAY_PERCEPTION:
                        selected_workers,selected_workers_inner = Delay_Perception.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.Random:
                        selected_workers = Random_CPTO.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.PERCEPTION_ONLY:
                        selected_workers,selected_workers_inner,_ = Perception_only.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY:
                        selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER:
                        selected_workers = Delay_Perception_Quality_utility_peer.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_FCS:
                        #_,selected_workers_inner = Delay_Perception.solve(self.users,self.workers,first_offlading,self)            
                        _,selected_workers_inner = Perception_only_starting.solve(self.users,self.workers,first_offlading,self)
                        selected_workers = Delay_Perception_Quality_utility_fcs.solve(self.users,self.workers,first_offlading,self,selected_workers_inner)
            
            except Exception as e:
                print("failed-" + str(e))
                self.log.add_failed_optimizations()
                #if self.log.get_percentage_of_failed_optimizations()*100 >= 10:
                #    os._exit(1)
            end = timer()
            self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

            run_offloading_if_needed(self.users,self.workers,selected_workers,self.log,-1)
            first_offlading = True #to just run first offloading (for case of no migration)

            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.users,self.workers,None,self.log,self)
            self.simulation_sec = sec
            
            log_redundancy_with_perception_intensity(self.users,self.workers,selected_peers=None,sim=self)
                       
            self.log._print_step(None)
        self.print_stats()

    def _one_level_offloading_episodes(self):
        if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_MULTILIB_VDN:        
            from marllib import marl
            from marllib.envs.base_env import ENV_REGISTRY
            from src.envs.QCpto_env import qcptoEnv

            ENV_REGISTRY["qcpto"] = qcptoEnv
            for _ in range(18+5*0):
                for u in self.users:
                    u.update_x_y_dir_speed()
            delays.cars_within_sensor(self.users,self)

            random.seed(self.rands[0])
            self.users = copy.deepcopy(random.sample([u for u in self.users if u.current_mask != 0],10))
            

            env = marl.make_env(environment_name="qcpto", map_name="road", 
                                abs_path="/home/zaki/Desktop/Projects/PlatoonMigrate/marllib/examples/config/env_config/qcpto.yaml",
                                simulation = self)
            mappo = marl.algos.vdn(hyperparam_source="mpe")
            model = marl.build_model(env, mappo, {"core_arch": "mlp"})
            
            mappo.render(
                env, model, 
                local_mode=True, 
                num_gpus=0,
                share_policy='all',
                restore_path={'params_path': "/home/zaki/Desktop/Projects/PlatoonMigrate/assets/pickles/models/"+self.model_name+"/params.json",
                                'model_path': "/home/zaki/Desktop/Projects/PlatoonMigrate/assets/pickles/models/"+self.model_name+"/checkpoint_000350/checkpoint-350",
                                'render': True},
                checkpoint_end=False
            )
            
            return
        
        if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_STABLEBASELINE:  
    
            import gym
            from gym import spaces
            from stable_baselines3 import A2C
            from stable_baselines3.common.evaluation import evaluate_policy
            from torch.utils.tensorboard import SummaryWriter
            from stable_baselines3 import DQN

            import numpy as np
            import pickle
            from collections import Counter
            from src.envs.QCpto_env_single import qcptoEnv_single
            import torch 
            
            seed = 42
            np.random.seed(seed)
            torch.manual_seed(seed)  
            for _ in range(18+5*0):
                for u in self.users:
                    u.update_x_y_dir_speed()
            delays.cars_within_sensor(self.users,self)

            random.seed(self.rands[0])
            self.users = copy.deepcopy(random.sample([u for u in self.users if u.current_mask != 0],10))
            
            # Train and evaluate DQN agent
            env = qcptoEnv_single(self)

            # Instantiate the A2C agent
            model = A2C("MlpPolicy", env, verbose=1, tensorboard_log="./a2c_qmkp_tensorboard/")
            model.load("assets/pickles/models/a2c_qmkp_model")
            # Train the agent
            ##model.learn(total_timesteps=80000)

            # Evaluate the trained agent
            mean_reward, _ = evaluate_policy(model, env, n_eval_episodes=1, deterministic=True)
            print(f"Mean reward: {mean_reward}")

            # Save the trained model
            ###model.save("a2c_qmkp_model")

            env.close()
            
            return
        

        if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_VDN:
            
            from src.decisions.MultiAgent import Delay_Perception_Quality_utility_VDN 
            self.VDN_model = Delay_Perception_Quality_utility_VDN.load_model(self.model_name)

        
        if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_HRL:
            
            from src.decisions.HRL import Delay_Perception_Quality_utility_HRL 
            self.VDN_model = Delay_Perception_Quality_utility_HRL.load_model(self.model_name)
                    

        for ep in range(1):
            self.log = logger(self)
            random.seed(self.rands[0])
            users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                            self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                            self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                            self.minutes,
                                            self.rands,self.required_budget,self.bids)

            self.users:list[user] = users
            self.workers:list[worker] = workers
            first_offlading = False
            step_data = []
            obj_value_list = []
            for sec in tqdm(range(self.timesteps+1), position=0, leave=True): #each m.second
                if sec == 0:
                    for _ in range(30):
                        for u in self.users:
                            u.update_x_y_dir_speed()
                    delays.cars_within_sensor(self.users,self)
                    ids = [u.id for u in users if u.current_mask != 0]
                    print(ids,"len of ids:",len(ids))
                    
                    ##self.users = copy.deepcopy([u for u in users if u.current_mask != 0][:10])
                    self.users = copy.deepcopy(random.sample([u for u in users if u.current_mask != 0],self.num_users_in_episode))
                    print("ids", [u.id for u in self.users])
                    print("budget", [u.budget for u in self.users])
                    
                    budget_fixed_list = [10 for i in range(self.num_users_in_episode)]#[3] * 10 + [7] * 10
                    #budget_fixed_list = [random.randint(self.required_budget,self.required_budget+3) for i in range(10)]
                    for u_index,u in enumerate(self.users):
                        u.budget = budget_fixed_list[u_index]
                        u.init_budget = copy.deepcopy(u.budget)
                else:
                    for u in self.users:
                        #move vehicle according to its file
                        u.update_x_y_dir_speed()
                    
                    delays.cars_within_sensor(self.users,self)
                    print(sec)
                    start = timer()
                    #try:
                    if sec % 1 == 0:
                        if self.Solve_Method == SolveMethod.DELAY_PERCEPTION:
                            selected_workers,selected_workers_inner = Delay_Perception.solve(self.users,self.workers,first_offlading,self)
                        if self.Solve_Method == SolveMethod.Random_fixed2:
                            selected_workers = Random_CPTO.solve(self.users,self.workers,first_offlading,self)
                        elif self.Solve_Method == SolveMethod.PERCEPTION_ONLY_FIX:
                            selected_workers,selected_workers_inner,_ = Perception_only.solve(self.users,self.workers,first_offlading,self)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY:
                            selected_workers,selected_peers,users_with_no_worker_percentage,obj_value = Delay_Perception_Quality_utility.solve(self.users,self.workers,first_offlading,self)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget:
                            selected_workers,selected_peers,users_with_no_worker_percentage,obj_value = Delay_Perception_Quality_utility_budget.solve(self.users,self.workers,first_offlading,self)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_MUTUAL_BENEFIT:
                            selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility_mutual_benefit.solve(self.users,self.workers,first_offlading,self)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER_GA:
                            selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility_peer_2_GA.solve(self.users,self.workers,first_offlading,self)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_FCS:
                            #_,selected_workers_inner = Delay_Perception.solve(self.users,self.workers,first_offlading,self)            
                            _,selected_workers_inner = Perception_only_starting.solve(self.users,self.workers,first_offlading,self)
                            selected_workers = Delay_Perception_Quality_utility_fcs.solve(self.users,self.workers,first_offlading,self,selected_workers_inner)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_VDN:
                            selected_workers,selected_workers_inner,_ = Delay_Perception_Quality_utility_VDN.solve(self.users,self.workers,first_offlading,self)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed:
                            selected_workers,selected_peers,users_with_no_worker_percentage,obj_value = Delay_Perception_Quality_utility_budget_lyapnouv_fixed.solve(self.users,self.workers,first_offlading,self)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER_NO_LOAD_DIST:
                            selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility_peer.solve(self.users,self.workers,first_offlading,self,peer_limit=self.peer_limit)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION:
                            selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility_peer_2.solve(self.users,self.workers,first_offlading,self,peer_limit=self.peer_limit)
                        elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_HRL:
                            selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility_HRL.solve(self.users,self.workers,self)

                    budgets = [u.budget for u in self.users]
                    #except Exception as e:
                    #    print("failed-" + str(e))
                    #    self.log.add_failed_optimizations()
                    #    #if self.log.get_percentage_of_failed_optimizations()*100 >= 10:
                    #    #    os._exit(1)
                    end = timer()
                    self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885
                    self.log.load_balancing_index(selected_workers)
                    print("selected_workers:", [w for _,w in selected_workers.items()])        
                    print("selected_peers:" ,selected_peers)                          
                    run_offloading_if_needed(self.users,self.workers,selected_workers,self.log,-1)
                    first_offlading = True #to just run first offloading (for case of no migration)

                    #vehicle sends new batch of data (emiiter and reciever)
                    users_send_data(self.users,self.workers,selected_peers,self.log,self)
                    self.simulation_sec = sec
                    
                    log_redundancy_with_perception_intensity(self.users,self.workers,selected_peers=selected_peers,sim=self)
                            
                    #platoon_score = np.full(shape=(10,10),fill_value=0)
                    #users_need_to_offload = []
                    #i_a = -1
                    #for _,u_a in enumerate(self.users):
                    #    if u_a.current_mask != 0:
                    #        i_a += 1
                    #        users_need_to_offload.append(u_a)
                    #    i_b = -1
                    #    for _,u_b in enumerate(self.users):
                    #        if u_b.current_mask != 0:
                    #            i_b += 1
                    #        if u_a.current_mask != 0 and u_b.current_mask!= 0:
                    #            score = u_a.get_utility_user_user(u_b)
                    #            platoon_score[i_a][i_b]= score
#
                    #step_data.append(platoon_score)
                    #obj_value_list.append(obj_value)    
                    ##self.log._print_step(None)
            self.print_stats()
            ##saver_loader.save(step_data,"platoon_data.pkl")
            ##saver_loader.save(obj_value_list,"obj_value_list.pkl")
            

    def _one_level_offloading_intersection(self):
        for ep in range(4):
            self.log = logger(self)
            users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                            self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                            self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                            self.minutes,
                                            self.rands)

            self.users:list[user] = users
            self.workers:list[worker] = workers
            first_offlading = False
            for sec in tqdm(range(11), position=0, leave=True): #each m.second
                if sec == 0:
                    #skip the first 15 seconds
                    #25 +10ep for the simple scenario
                    for _ in range(10+10*ep):
                        for u in self.users:
                            u.update_x_y_dir_speed()
                    delays.cars_within_sensor_2(self.users,self)         
                    self.users = copy.deepcopy(random.sample([u for u in users if u.current_mask != 0],20))
                else:
                    for u in self.users:
                        u.update_x_y_dir_speed()
                    delays.cars_within_sensor_2(self.users,self)
                    start = timer()
                    try:
                        if sec % 1 == 0:
                            if self.Solve_Method == SolveMethod.DELAY_PERCEPTION:
                                selected_workers,selected_workers_inner = Delay_Perception.solve(self.users,self.workers,first_offlading,self)
                            elif self.Solve_Method == SolveMethod.PERCEPTION_ONLY:
                                selected_workers,selected_workers_inner,_ = Perception_only.solve(self.users,self.workers,first_offlading,self)
                            elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY:
                                selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility.solve(self.users,self.workers,first_offlading,self)
                    except Exception as e:
                        print("failed-" + str(e))
                        self.log.add_failed_optimizations()
                        #if self.log.get_percentage_of_failed_optimizations()*100 >= 10:
                        #    os._exit(1)
                    end = timer()
                    self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

                    run_offloading_if_needed(self.users,self.workers,selected_workers,self.log,-1)
                    first_offlading = True #to just run first offloading (for case of no migration)

                    #vehicle sends new batch of data (emiiter and reciever)
                    users_send_data(self.users,self.workers,None,self.log,self)
                    self.simulation_sec = sec
                    
                    log_redundancy_with_perception_intensity(self.users,self.workers,selected_peers=None,sim=self)
                            
            self.print_stats()

    def _peer_offloading(self):
        first_offlading = False
        for sec in tqdm(range(60), position=0, leave=True): #each second
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    #move moving worker according to its file
                    w.update_x_y_dir_speed()
            #--test specific timestamp
            #if sec != 27:
            #    continue
            delays.cars_within_sensor_2(self.users,self)
            print(sec)
            start = timer()
            try:
                if sec % 1 == 0:
                    if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER_NO_LOAD_DIST:
                        selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility_peer.solve(self.users,self.workers,first_offlading,self,peer_limit=self.peer_limit)
                    if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER:
                        selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility_peer_2.solve(self.users,self.workers,first_offlading,self,peer_limit=self.peer_limit)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY:
                        selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility.solve(self.users,self.workers,first_offlading,self)
                        selected_peers = None
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER_GA:
                        selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility_peer_2_GA.solve(self.users,self.workers,first_offlading,self,peer_limit=self.peer_limit)       
                    elif self.Solve_Method == SolveMethod.PERCEPTION_ONLY:
                        selected_workers,selected_workers_inner,users_with_no_worker_percentage = Perception_only.solve(self.users,self.workers,first_offlading,self)
                        selected_peers = None
            
            except Exception as e:
                print("failed-" + str(e))
                self.log.add_failed_optimizations()
                #if self.log.get_percentage_of_failed_optimizations()*100 >= 10:
                #    os._exit(1)
            end = timer()
            self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885
            self.simulation_sec = sec
            
            run_offloading_if_needed(self.users,self.workers,selected_workers,self.log,users_with_no_worker_percentage=users_with_no_worker_percentage)
            first_offlading = True #to just run first offloading (for case of no migration)

            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.users,self.workers,selected_peers,self.log,self)
            
            
            log_redundancy_with_perception_intensity(self.users,self.workers,selected_peers=selected_peers,sim=self)
                       
            self.log._print_step(selected_peers)

    def _no_offloading(self):
        episodes = []
        episodes_current_lane = []
        episodes_dist = []
        episodes_location = []
        for run in tqdm(range(3000)):
            print("--------run-----------"+str(run))
            for ep in range(1):
                step_data = []
                dist_data = []
                x_y_location = []
                self.log = logger(self)
                users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                                self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                                self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                                self.minutes,
                                                self.rands,-1,[1,1,4,4])

                self.users:list[user] = users
                self.workers:list[worker] = workers
                comp_req_list = []
                comp_capability_list = []
                #for u in users:
                #    comp_req_list.append(u.service.computation_intensity)
                #for w in workers:
                #    comp_capability_list.append(w.cpuFreq)
                #saver_loader.save({
                #                        "comp_req_list":comp_req_list,
                #                        "comp_capability_list":comp_capability_list
                #                  },"comps_10x10_users_bigger_40runs_20secs_random_smapled.pkl")
                #work with a random sample of 5 users for now 
                
                for sec in tqdm(range(11), position=0, leave=True): #each m.second

                    #for u in self.users:
                    #    #move vehicle according to its file
                    #    u.update_x_y_dir_speed()
        ##
                    #for w in self.workers:
                    #    if w.Worker_Type == Worker_Type.Moving:
                    #        #move moving worker according to its file
                    #        w.update_x_y_dir_speed()
                    #start = timer()
                    #delays.cars_within_sensor_2(self.users,self)

                    if sec == 0:
                        #skip the first 15 seconds
                        #25 +10ep for the simple scenario
                        for _ in range(15):
                            for u in self.users:
                                u.update_x_y_dir_speed()
                        delays.cars_within_sensor(self.users,self)
                        ids = [u.id for u in users if u.current_mask != 0]
                        print(ids,"len of ids:",len(ids))
                        #####self.users = copy.deepcopy([u for u in users if u.current_mask != 0][:10])
                        self.users = copy.deepcopy(random.sample([u for u in users if u.current_mask != 0],20))
                        print([u.id for u in self.users])
                        #for _,u_a in enumerate(self.users[:10]):
                        #    step_data_current_lane.append(u_a.state)
                        #print(step_data_current_lane)
                        #self.users = copy.deepcopy(
                        #        random.sample([u for u in users if u.current_mask != 0],10))
                        #continue
                    
                    else:
                        for u in self.users:
                            u.update_x_y_dir_speed()
                        delays.cars_within_sensor(self.users,self)
#
                    dist = np.full(shape=(20,20),fill_value=0)
                    platoon_score = np.full(shape=(20,20),fill_value=0)
                    users_need_to_offload = []
                    
                    i_a = -1
                    for _,u_a in enumerate(self.users):
                        if u_a.current_mask != 0:
                            i_a += 1
                            users_need_to_offload.append(u_a)
                        i_b = -1
                        for _,u_b in enumerate(self.users):
                            if u_b.current_mask != 0:
                                i_b += 1
                            if u_a.current_mask != 0 and u_b.current_mask!= 0:
                                score = u_a.get_utility_user_user(u_b)
                                platoon_score[i_a][i_b]= score
                                dist[i_a][i_b]= delays.dist_between_2_devices(u_a,u_b)
                    end = timer()
                    step_data.append(platoon_score)
                    dist_data.append(dist)

                    x_y_location.append([(u.x,u.y,u.dir_rad_anti) for u in self.users])
                    #print("cars_within_sensor: " + str(end - start))#https://stackoverflow.com/a/25823885

                    #start = timer()
                    #log_redundancy_with_perception_intensity(self.users,self.workers,None,self,no_offloading=True)
                    #end = timer()
                    ##print("log perceptions: " + str(end - start))
                    #for u in self.users:
                    #    self.log.sending_data_per_user_per_second_simple(#per message
                    #            user=u
                    #        )
                episodes.append(step_data)
                #episodes_dist.append(dist_data)
                #episodes_location.append(x_y_location)

        saver_loader.save(episodes,"Intersection_14Aug-20user-10timstep_utility_decimal_opti_xy-20-10_12.pkl")
        #######saver_loader.save(episodes_dist,"Intersection_14Aug-20user-10timstep_dist_decimal_opti_xy-20-10_6.pkl")
        #######saver_loader.save(episodes_location,"Intersection_14Aug-20user-10timstep_location_opti_xy-20-10_6.pkl")
        return

    def print_trajectories(self):
        #colors = cm.rainbow(np.linspace(0, 1, len(self.users)))
        #
        #plts = []
        #plts_names = []
        #for w in self.workers:
        #    if w.Worker_Type == Worker_Type.Moving:
        #        a = plt.scatter(w.x_list[:20],w.y_list[:20],color='black',s=10)
        #        plts.append(a)
        #        plts_names.append("moving-worker"+str(w.id))
        #    else:
        #        a = plt.scatter(w.x,w.y,color='black',s=10,marker="D")
        #        plts.append(a)
        #        plts_names.append("RSU"+str(w.id))
        #for i,v in enumerate(self.users):
        #    a = plt.scatter(v.x_list[:20],v.y_list[:20], color=colors[i],s=3,alpha=0.2)
        #    plts.append(a)
        #    plts_names.append("user"+str(v.id))
        #plt.legend(plts,plts_names,ncol=5,fontsize=4)
        #plt.show()
        #from matplotlib import pyplot as plta
        #u = self.users[0]
        #plta.scatter(u.x_list,u.y_list,color="black")
        #try:
        #    data = np.array(u.straight_list)
        #    x, y = data.T
        #    plta.scatter(x,y,color="gray")
        #except:
        #    pass
#
        #try:
        #    data = np.array(u.left_list)
        #    x, y = data.T
        #    plta.scatter(x,y,color="blue",label="left")
        #except:
        #    pass
#
        #try:
        #    data = np.array(u.right_list)
        #    x, y = data.T
        #    plta.scatter(x,y,color="green",label="right")
        #except:
        #    pass
#
        #plta.legend()
        #plta.show()
        #print()
        return

    def print_stats(self):
        #accuracy = []
        #for u in self.users:
        #    accuracy.append(u.predicted_true/(u.predicted_true+u.predicted_wrong))
        #print(sorters.get_avg(accuracy))
        #self.log.migration_per_user()
        self.log.out()

        #for u in self.users:
        #    path = self.sim_folder+'/'+'result_each_step_report'+str(u.id)+'.csv'
        #    if not os.path.exists(path):
        #        with open(path, 'w') as fd:
        #            fd.write("time_step"+
        #                " ,total_delay"+" ,exec_delay"+" ,trans_delay"+ " ,num_coop"+ "\n")
        #            
        #    with open(path, 'a') as fd:
        #        for t in range(10):
        #            if str(t) in u._delays_dict.keys():
        #                fd.write(
        #                    str(t)  +","+ 
        #                    str(u._delays_dict[str(t)])   +","+
        #                    str(u._delays_exec_dict[str(t)])   +","+
        #                    str(u._delays_trans_dict[str(t)])   +","+
        #                    str(u._users_at_worker_dict[str(t)])   +","
        #                    +"\n"
        #                )
#