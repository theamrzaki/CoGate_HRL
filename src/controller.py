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
#import torch
#import torch.nn as nn
#import torch.optim as optim
#import torch.nn.functional as F
#import torchvision.transforms as T
from random import choices
from src.decisions import Delay_Perception_Quality_utility_peer_2
#from decisions.test import Perception_only_gurobi
import copy

from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel
from src.decisions import Delay_Perception,Random,Delay_Perception_Quality_utility_peer,Delay_Perception_Quality_PathLoss,Delay_Perception_Quality_PathLoss_MTHG,Delay_Perception_Quality_utility,Perception_only,Perception_only_starting,Delay_Perception_Quality_utility_peer_2_GA
from src.migration import run_offloading_if_needed,log_redundancy_with_perception_intensity,log_used_workers
from src.logger import logger
from src.sender import users_send_data
from assets.helpers import random_folders,sorters,saver_loader
from assets    import services,static_evenly_distributed,delays,path_loss
#from src.decisions.DROO import memory
class simulation:
    def __init__(self,experiment_name,trajectories,trajectories_title,moving_workers,num_users,num_moving_workers,
                cpuFreq_static_limit,cpuFreq_moving_limit,cpu_base,deadline,cluster_modifier,upBW_DSRC_limit,upBW_LTE_limit,power_static,power_moving,perception_limit,quality_limit,
                minutes,quality_memory,peer_limit,
                comm_range_static,comm_range_moving,interferance_range,perception_mask,car_perception_range,perception_range,
                vel_thr,
                System_Model,Solve_Method,DQN_Train,priorities,weights,constraints,
                batch,
                 migrate):

        self.home_folder = "/home/zaki/Desktop/Projects/PlatoonMigrate"
        self.experiment_name = experiment_name

        self.log = logger(self)
        self.simulation_sec = 0 

        self.num_users = num_users
        self.num_moving_workers = num_moving_workers
        self.moving_workers = moving_workers
        self.cpuFreq_static_limit = cpuFreq_static_limit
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

        self.migrate = migrate

        self._paths_create()

        #TODO  case of heursitic
        if self.experiment_name != "test":
            if self.System_Model == SystemModel.NO_OFFLOADING:
                rands = random_folders.create_random_folder(self.sim_folder + "/" + "_Random_integers_1_10.txt")
            else: #for (DelayOnly)
                rands = random_folders.read_random_file(self.rand_folder + "/" + "_Random_integers_1_10.txt")
        else:
            rands = random_folders.read_random_file("/home/zaki/Desktop/Projects/PlatoonMigrate/_Random_integers_1_10.txt")

        self.rands = rands
        users,workers = self._initalize_users_workers(trajectories,moving_workers,num_users,num_moving_workers,
                                                    comm_range_static,comm_range_moving,perception_mask,car_perception_range,
                                                    cpuFreq_static_limit,cpuFreq_moving_limit,upBW_DSRC_limit,upBW_LTE_limit,power_static,power_moving,perception_limit,quality_limit,
                                                    minutes,
                                                    rands)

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
            self.sim_folder = "("+self.Solve_Method.name+")"

        #users_movingworkers  folder
        if not os.path.exists(os.path.join(self.home_folder ,"sims", self.experiment_name)):
            os.mkdir(os.path.join(self.home_folder ,"sims", self.experiment_name))
        folder_with_users_movingworkers = os.path.join(self.home_folder ,"sims", self.experiment_name, "(U_"+str(self.num_users)+")"+"("+str(self.cpu_base)+"m)"+"("+self.trajectories_title+")"+"("+str(self.deadline)+")")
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
                                    rands):
        trajectories = [join(trajectories_path,"user", f) for f in listdir(trajectories_path+"/user") if isfile(join(trajectories_path,"user", f))]
        trajectories = sorted(trajectories, key=lambda x: int(os.path.splitext(x.split('__')[1])[0]))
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

        u_id = 0
        w_id = 0
        while True:
            if u_id < num_users:
                req_perception = car_perception_range[u_id%len(car_perception_range)]
                u = user(id=u_id, upBW_DSRC_limit=upBW_DSRC_limit[rands[u_id]%len(upBW_DSRC_limit)], 
                                  upBW_LTE_limit=upBW_LTE_limit[rands[u_id]%len(upBW_LTE_limit)], downBW=15, minutes=minutes,
                         perception_required=perception_limit[rands[u_id]%len(perception_limit)],
                         rssi_required = rssi_limit[rands[u_id]%len(rssi_limit)],
                         quality_limit = quality_limit[rands[u_id]%len(quality_limit)],
                         perception_mask = perception_mask[u_id%len(perception_mask)],
                         car_perception_range = req_perception)
                u.set_service(services.Image)
                u.set_computation_req(4e8)
                ##############################if req_perception == 10:
                ##############################    u.set_computation_req(4e8)
                ##############################elif req_perception == 30:
                ##############################    u.set_computation_req(5e8)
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
            

        workers.extend(static_evenly_distributed.add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE = comm_range_static,cpuFreq_limit=cpuFreq_static_limit,power_static=power_static,rands=rands))

        return users,workers


    def run_simulation(self):
        if self.System_Model == SystemModel.ONE_LEVEL_OFFLOADING:
            self._one_level_offloading()
        elif self.System_Model == SystemModel.PEER_OFFLOADING:
            self._peer_offloading()
        elif self.System_Model == SystemModel.NO_OFFLOADING:
            self._no_offloading()
        elif self.System_Model == SystemModel.DQN:
            self._DLO()
        
    def _one_level_offloading(self):
        first_offlading = False
        for sec in tqdm(range(20), position=0, leave=True): #each second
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
                        selected_workers = Random.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.PERCEPTION_ONLY:
                        selected_workers,selected_workers_inner = Perception_only.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY:
                        selected_workers,selected_peers,users_with_no_worker_percentage = Delay_Perception_Quality_utility.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER:
                        selected_workers = Delay_Perception_Quality_utility_peer.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_FCS:
                        #_,selected_workers_inner = Delay_Perception.solve(self.users,self.workers,first_offlading,self)
                        _,selected_workers_inner = Perception_only_starting.solve(self.users,self.workers,first_offlading,self)
                        selected_workers = Delay_Perception_Quality_utility_peer_2.solve(self.users,self.workers,first_offlading,self,selected_workers_inner)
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

    def _peer_offloading(self):
        first_offlading = False
        for sec in tqdm(range(30), position=0, leave=True): #each second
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
        for run in range(100):
            print("--------run-----------"+str(run))
            for ep in range(4):
                step_data = []
                dist_data = []
                x_y_location = []
                step_data_current_lane = []
                self.log = logger(self)
                users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                                self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                                self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                                self.minutes,
                                                self.rands)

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
                        for _ in range(10+10*ep):
                            for u in self.users:
                                u.update_x_y_dir_speed()
                        delays.cars_within_sensor_2(self.users,self)
                        ids = [u.id for u in users if u.current_mask != 0]
                        print(ids,"len of ids:",len(ids))
                        self.users = copy.deepcopy(random.sample([u for u in users if u.current_mask != 0],10))
                        for _,u_a in enumerate(self.users[:10]):
                            step_data_current_lane.append(u_a.state)
                        #print(step_data_current_lane)
                        #self.users = copy.deepcopy(
                        #        random.sample([u for u in users if u.current_mask != 0],10))
                        #continue
                    
                    else:
                        for u in self.users:
                            u.update_x_y_dir_speed()
                        delays.cars_within_sensor_2(self.users,self)
#
                    dist = np.full(shape=(10,10),fill_value=0)
                    platoon_score = np.full(shape=(10,10),fill_value=0)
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
                episodes_current_lane.append(step_data_current_lane)
                episodes_dist.append(dist_data)
                episodes_location.append(x_y_location)

        saver_loader.save(episodes,"utility_decimal_opti_xy.pkl")
        saver_loader.save(episodes_dist,"dist_decimal_opti_xy.pkl")
        saver_loader.save(episodes_current_lane,"current_lane_decimal_opti_xy.pkl")
        saver_loader.save(episodes_location,"location_opti_xy.pkl")
        return

    def _DQN_offloading_DDPG(self):
            first_offlading = False
            
            _,last_screen = DDPG_RL.get_state_image(self.users,self.workers )
            ddpg = DDPG_RL.DDPG(last_screen.size, len(self.users), len(self.workers)*len(self.users))
            self.first_offlading = False

            #####################  hyper parameters  ####################
            CHECK_EPISODE = 4
            LEARNING_MAX_EPISODE = 30
            MAX_EP_STEPS = 60 #10 sec
            TEXT_RENDER = False
            SCREEN_RENDER = False
            CHANGE = False
            SLEEP_TIME = 0.1
            #############################################################

            r_var = 1  # control exploration
            b_var = 1
            ep_reward = []
            r_v, b_v = [], []
            var_reward = []
            max_rewards = 0
            episode = 0
            var_counter = 0
            epoch_inf = []
            while var_counter < LEARNING_MAX_EPISODE:
                # initialize
                _,s = DDPG_RL.get_state_image(self.users,self.workers )
                ep_reward.append(0)

                self.log = logger(self)
                users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                            self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                            self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                            self.minutes,
                                            self.rands)

                self.users:list[user] = users
                self.workers:list[worker] = workers
                self.init_association_quality()

                for j in range(MAX_EP_STEPS):
                    
                    for u in self.users:
                        #move vehicle according to its file
                        u.update_x_y_dir_speed()

                    for w in self.workers:
                        if w.Worker_Type == Worker_Type.Moving:
                            #move moving worker according to its file
                            w.update_x_y_dir_speed()
                    delays.cars_within_sensor(self.users)

                    # DDPG
                    # choose action according to state
                    a = ddpg.choose_action(s)  # a = [R B O]
                    # add randomness to action selection for exploration
                    a = self.exploration(a, ddpg.a_dim)
                    # store the transition parameter
                    r = DDPG_RL.env_step(a, self.users,self.workers,self)
                    print(r)
                    _,s_ = DDPG_RL.get_state_image(self.users,self.workers) 
                    ddpg.store_transition(s, a, r , s_)
                    # learn
                    if ddpg.pointer == ddpg.memory_capacity:
                        print("start learning")
                    if ddpg.pointer > ddpg.memory_capacity:
                        ddpg.learn()
                        if CHANGE:
                            r_var *= .99999
                            b_var *= .99999
                    # replace the state
                    s = s_
                    # sum up the reward
                    ep_reward[episode] += r
                    # in the end of the episode
                    if j == MAX_EP_STEPS - 1:
                        var_reward.append(ep_reward[episode])
                        r_v.append(r_var)
                        b_v.append(b_var)
                        print('Episode:%3d' % episode, ' Reward: %5d' % ep_reward[episode], '###  r_var: %.2f ' % r_var,'b_var: %.2f ' % b_var, )
                        string = 'Episode:%3d' % episode + ' Reward: %5d' % ep_reward[episode] + '###  r_var: %.2f ' % r_var + 'b_var: %.2f ' % b_var
                        epoch_inf.append(string)
                        # variation change
                        if var_counter >= CHECK_EPISODE and np.mean(var_reward[-CHECK_EPISODE:]) >= max_rewards:
                            CHANGE = True
                            var_counter = 0
                            max_rewards = np.mean(var_reward[-CHECK_EPISODE:])
                            var_reward = []
                        else:
                            CHANGE = False
                            var_counter += 1

                ## end the episode
                #if SCREEN_RENDER:
                #    env.canvas.tk.destroy()
                episode += 1
                self.print_stats()
                print("-----------------")

    def _DQN_offloading_old(self):
        last_screen = DDPG_RL.get_state_image(self.users,self.workers,self)
        current_screen = DDPG_RL.get_state_image(self.users,self.workers,self)
        state = current_screen - last_screen
        
        minutes = self.minutes 
        if self.DQN_Train:
            minutes = self.train_minutes

        for sec in tqdm(range(30), position=0, leave=True): #each second
            
            for u in self.users:
                u.update_x_y_dir_speed()
            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    w.update_x_y_dir_speed()

            # Select and perform an action
            action = DDPG_RL.select_action(state,self)[0]
            reward_float = DDPG_RL.env_step(action,self.users,self.workers,self)[2]
            reward = torch.tensor([reward_float], device=self.device)

            # Observe new state
            last_screen = current_screen
            current_screen = DDPG_RL.get_state_image(self.users,self.workers)
            next_state = current_screen - last_screen

            # Store the transition in memory
            self.memory.push(state, action, next_state, reward)

            # Move to the next state
            state = next_state
            self.simulation_sec = sec

            if self.DQN_Train:
                # Perform one step of the optimization (on the policy network)
                DDPG_RL.optimize_model(self)

            self.log.simulation_state_DQN(action,reward_float)

        # Update the target network, copying all weights and biases in DQN
        self.target_net.load_state_dict(self.policy_net.state_dict())
        if self.DQN_Train:
            DDPG_RL.save(self)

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





    def _DLO(self):
        self.log = logger(self)
        users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                        self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                        self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                        self.minutes,
                                        self.rands)

        self.users:list[user] = users
        self.workers:list[worker] = workers

        N = 20                        # number of channel
        LEARNING_MAX_EPISODE = 60      # number of learning episodes
        net_num = 20                   # number of DNNs
        WD_num = 7                    # number of WDs in the MERCHANTABILITY
        task_num = len(workers)        # number of tasks per WD
        #1+(WD_num*(task_num+1))+
        mem = DLO.MemoryDNN(net = [(WD_num*WD_num), 120, 80, WD_num*(task_num+1)],
                        users = WD_num,
                        tasks = task_num,
                        net_num=net_num,
                        learning_rate = 0.01,
                        training_interval=10,
                        batch_size=50,
                        memory_size=100
                        )
        
        m_li=[]
        eps_counter = 0
        while eps_counter < LEARNING_MAX_EPISODE:
            ##if eps_counter >10:
            ##    mem.learning_rate = 0.005
            # initialize
            self.log = logger(self)
            users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                            self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                            self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                            self.minutes,
                                            self.rands)

            self.users:list[user] = users
            self.workers:list[worker] = workers
            for i in range(N):
                if i == 0:
                    #skip the first 10 seconds
                    for _ in range(15):
                        for u in self.users:
                            u.update_x_y_dir_speed()
                        delays.cars_within_sensor_2(self.users,self)
                    continue
                else:
                    for u in self.users:
                        u.update_x_y_dir_speed()
                    delays.cars_within_sensor_2(self.users,self)
                #work with a random sample of 5 users for now 
                users_sampled = copy.deepcopy(random.sample([u for u in self.users if u.current_mask!=0], 7))
                platoon_score_reshaped,state_flatten,users_need_to_offload = DLO.get_state(users_sampled,workers)

                #produce offloading decision
                m_list = mem.decode(platoon_score_reshaped)
                m_li.append(m_list)
                r_list = []
                selected_workers_list = []
                for m in m_list:
                    try:
                        #if eps_counter==0:
                        #    selected_workers_inner = Delay_Perception_Quality_utility.solve(self.users,self.workers,True,self)
                        #else:
                        selected_workers_inner = DLO.get_action(len(workers),users_need_to_offload,m)
                        r_list.append(DLO.get_reward(users_need_to_offload,workers,selected_workers_inner,self))
                        selected_workers_list.append(selected_workers_inner)
                    except Exception as e:
                        #pass
                        print(e)                      
                # memorize the largest reward and train DNN
                # the train process is included in mem.encode()
                selected_workers = {}
                #(WD_num*(task_num+1))+
                #state_flatten = state_flatten.reshape(1,(WD_num*WD_num))
                cost = mem.encode(platoon_score_reshaped, m_list[np.argmax(r_list)])
                selected_workers = selected_workers_list[np.argmax(r_list)]
                # record the index of largest reward
                #gain_his.append(np.min(r_list))
                #knm_idx_his.append(np.argmin(r_list))
                print("i:"+str(i) +" reward:"+str(r_list[np.argmax(r_list)]) + " cost:" +str(cost)+ " selected_workers:"+str(selected_workers.values()))
                
                selected_peers = None

                #run migration if needed
                run_offloading_if_needed(users_sampled,workers,selected_workers,self.log)
                first_offlading = True #to just run first offloading (for case of no migration)

                #vehicle sends new batch of data (emiiter and reciever)
                users_send_data(users_sampled,self.workers,selected_peers,self.log,self)
            
            
                log_redundancy_with_perception_intensity(users_sampled,self.workers,selected_peers=selected_peers,sim=self)

                self.log.add_reward(r_list[np.argmax(r_list)])
                self.log.add_training_cost(cost)
                #log_used_workers(users,workers,sim)
                #path_loss.log_path_loss(users,workers,sim)
            eps_counter += 1
            #mem.plot_cost()
            print("-----------------")
            self.print_stats()


    
    def _DDPG(self):
        self.log = logger(self)
        users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                        self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                        self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                        self.minutes,
                                        self.rands)

        self.users:list[user] = users
        self.workers:list[worker] = workers

        N = 20                         # number of channel (seconds or episodes)
        LEARNING_MAX_EPISODE = 60      # number of learning episodes
        WD_num = 15                    # number of WDs in the MERCHANTABILITY
        task_num = len(workers)        # number of tasks per WD
        #1+(WD_num*(task_num+1))+
        #mem = DLO.MemoryDNN(net = [task_num+(WD_num*WD_num), 120, 80, WD_num*(task_num+1)],
        #                users = WD_num,
        #                tasks = task_num,
        #                net_num=net_num,
        #                learning_rate = 0.001,
        #                training_interval=10,
        #                batch_size=50,
        #                memory_size=100
        #                )
        #task_num+
        state_dim = (WD_num*WD_num)   +   WD_num
        """
            ##task_num         -> for capacities
            (WD_num*WD_num)  -> for quality
            WD_num           -> for reward per user
        """
        action_dim_per_user = WD_num*(task_num+1)
        ddpg = DDPG_RL.DDPG(s_dim = state_dim, 
                            users_len = WD_num , 
                            o_dim = action_dim_per_user)
        m_li=[]
        eps_counter = 0
        while eps_counter < LEARNING_MAX_EPISODE:
            ##if eps_counter >10:
            ##    mem.learning_rate = 0.005
            # initialize
            self.log = logger(self)
            users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                            self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                            self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                            self.minutes,
                                            self.rands)

            self.users:list[user] = users
            self.workers:list[worker] = workers
            for i in range(N):

                for u in self.users:
                    u.update_x_y_dir_speed()
                delays.cars_within_sensor_2(self.users,self)

                state_flatten,users_need_to_offload = DDPG_RL.get_state(users,workers)

                #produce offloading decision
                action = ddpg.choose_action(state_flatten)

                selected_workers       = DDPG_RL.get_action(len(workers),users_need_to_offload,action)
                reward,reward_per_user = DDPG_RL.get_reward(users_need_to_offload,workers,selected_workers,self)
                    
                #state_flatten = state_flatten.reshape(1,state_dim)
                next_state = DDPG_RL.get_next_state(users,workers,selected_workers,reward_per_user)#.reshape(1,state_dim)

                ddpg.store_transition(state_flatten, action, reward, next_state)
                # learn
                if ddpg.pointer == ddpg.memory_capacity:
                    print("start learning")
                if ddpg.pointer > ddpg.memory_capacity:
                    ddpg.learn()
                # record the index of largest reward
                #gain_his.append(np.min(r_list))
                #knm_idx_his.append(np.argmin(r_list))
                print("i:"+str(i) +" reward:"+str(reward) + " selected_workers:"+str(selected_workers.values()))
                
                selected_peers = None

                #run migration if needed
                run_offloading_if_needed(users,workers,selected_workers,self.log)
                first_offlading = True #to just run first offloading (for case of no migration)

                #vehicle sends new batch of data (emiiter and reciever)
                users_send_data(self.users,self.workers,selected_peers,self.log,self)
            
            
                log_redundancy_with_perception_intensity(self.users,self.workers,selected_peers=selected_peers,sim=self)

                self.log.add_reward(reward)
                self.log.add_training_cost(0)
                #log_used_workers(users,workers,sim)
                #path_loss.log_path_loss(users,workers,sim)
            eps_counter += 1
            #mem.plot_cost()
            print("-----------------")
            self.print_stats()
    


    def _DROO(self):
        N = 10                     # number of users
        n = 60#2000                     # number of time frames
        K = N                   # initialize K = N
        decoder_mode = 'OP'    # the quantization mode could be 'OP' (Order-preserving) or 'KNN'
        Memory = 1024          # capacity of memory structure
        Delta = 32             # Update interval for adaptive K

        print('#user = %d, #channel=%d, K=%d, decoder = %s, Memory = %d, Delta = %d'%(N,n,K,decoder_mode, Memory, Delta))

        #split_idx = int(.8* len(channel))
        #num_test = min(len(channel) - split_idx, n - int(.8* n)) # training data size

        mem = memory.MemoryDNN(net = [N, 64, N],
                        learning_rate = 0.01,
                        training_interval=10,
                        batch_size=128,
                        memory_size=Memory
                        )

        for episode in range(int(n/60)):
            self.log = logger(self)
            users,workers = self._initalize_users_workers(self.trajectories,self.moving_workers,self.num_users,self.num_moving_workers,
                                            self.comm_range_static,self.comm_range_moving,self.perception_mask,self.car_perception_range,
                                            self.cpuFreq_static_limit,self.cpuFreq_moving_limit,self.upBW_DSRC_limit,self.upBW_LTE_limit,self.power_static,self.power_moving,self.perception_limit,self.quality_limit,
                                            self.minutes,
                                            self.rands)

            self.users:list[user] = users
            self.workers:list[worker] = workers

            for sec in tqdm(range(60), position=0, leave=True): 
                for u in self.users:
                    u.update_x_y_dir_speed()
                first_offlading = False
                delays.cars_within_sensor(self.users,self)

                start = timer()
                try:
                    #--> run DROO
                    #h = channel[i_idx,:]
                    #selected_workers,selected_workers_inner = Perception_only.solve(self.users,self.workers,first_offlading,self)

                    quality_matrix = [ [0.0]*len(users) for i in users]
                    for ia,ua in enumerate(users):
                        for ib,ub in enumerate(users):
                            if ua.start == True and ub.start==True:
                                quality_matrix[ia][ib] = users[ia].get_utility_user_user(users[ib])/100
                            else:
                                quality_matrix[ia][ib] = 0
                    a = 1
                    quality_matrix = np.array(quality_matrix).reshape(1,10,10,1)
                    # the action selection must be either 'OP' or 'KNN'
                    m_list = mem.decode(quality_matrix, K, decoder_mode)
                    a=1
                    #r_list = []
                    #for m in m_list:
                    #    r_list.append(bisection(h/1000000, m)[0])
                    ## encode the mode with largest reward
                    #mem.encode(h, m_list[np.argmax(r_list)])
                    # the main code for DROO training ends here

                except Exception as e:
                    print("failed-" + str(e))
                    self.log.add_failed_optimizations()
                end = timer()
                self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

                #run_offloading_if_needed(self.users,self.workers,selected_workers,self.log)

                #vehicle sends new batch of data (emiiter and reciever)
                users_send_data(self.users,self.workers,self.log,self)
                self.simulation_sec = sec

                log_redundancy_with_perception_intensity(self.users,self.workers,self)
                        
                self.log._print_step()
