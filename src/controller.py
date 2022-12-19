import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
from tqdm.auto import tqdm
import time
import os 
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

from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel
from src.decisions import Delay_Perception,Delay_Only,Delay_Perception_heuristic,Delay_Only_heuristic,Delay_Only_MTHG,Delay_Perception_MTHG,Delay_Perception_multi_tier,Delay_Perception_multi_tier_new_optimization,Delay_Perception_multi_tier_heuristic,Perception_only,Delay_Perception_Quality,Delay_Perception_Quality_in1obj,Delay_Perception_Quality_just_constraint,Delay_Perception_Quality_heuristic,Delay_Perception_Quality_Awarness,Ad_Hoc,Delay_Perception_Quality_MTHG,Delay_Perception_Quality_PathLoss
from src.migration import run_first_step_offloading,run_migration_if_needed,log_redundancy_with_perception_intensity,log_redundancy_with_perception_intensity_ad_hoc,log_redundancy_with_perception_intensity_multi_tier,log_used_workers
from src.logger import logger
from src.sender import users_send_data,workers_send_data,users_send_data_third_step,workers_send_data_optimized
from assets.helpers import random_folders
from assets    import services,static_evenly_distributed,delays,path_loss

class simulation:
    def __init__(self,trajectories,moving_workers,num_users,num_moving_workers,
                cpuFreq_static_limit,cpuFreq_moving_limit,upBW_DSRC_limit,upBW_LTE_limit,power_static,power_moving,perception_limit,quality_limit,
                minutes,quality_memory,
                comm_range_static,comm_range_moving,interferance_range,perception_mask,car_perception_range,
                vel_thr,
                System_Model,Solve_Method,DQN_Train,priorities,weights,constraints,
                batch,
                 migrate):

        self.home_folder = "/home/zaki/Desktop/Projects/PlatoonMigrate"

        self.log = logger(self)
        self.simulation_sec = 0 

        self.num_users = num_users
        self.num_moving_workers = num_moving_workers
        self.minutes = minutes
        self.quality_memory = quality_memory
        self.train_minutes = 15 #when training --> train on 15 minutes instead of just 5
        self.comm_range_static = comm_range_static
        self.comm_range_moving = comm_range_moving
        self.interferance_range = interferance_range
        self.car_perception_range = car_perception_range

        self.vel_thr = vel_thr

        self.System_Model = System_Model
        self.Solve_Method = Solve_Method
        self.DQN_Train = DQN_Train
        self.priorities = priorities
        self.weights = weights
        self.constraints = constraints
        self.perception_limit = perception_limit
        self.quality_limit = quality_limit


        self.batch = batch
        self.timestr = time.strftime("%d-%h-(%H#%M#%S)")

        self.migrate = migrate

        self._paths_create()

        #TODO  case of heursitic
        #if self.System_Model == SystemModel.NO_OFFLOADING:
        #    rands = random_folders.create_random_folder(self.sim_folder + "/" + "_Random_integers_1_10.txt")
        #else: #for (DelayOnly)
        #    rands = random_folders.read_random_file(self.rand_folder + "/" + "_Random_integers_1_10.txt")
        rands = random_folders.read_random_file("/home/zaki/Desktop/Projects/PlatoonMigrate/_Random_integers_1_10.txt")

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
        self.association_quality = np.full(shape=(len(self.users),len(self.workers)),fill_value=1)
        self.association_quality_number_of_updates = np.full(shape=(len(self.users),len(self.workers)),fill_value=1)
        return

    def init_recieved_rssi(self):
        self.recieved_rssi = np.full(shape=(len(self.users),len(self.workers)),fill_value=1)
        self.recieved_rssi_number_of_updates = np.full(shape=(len(self.users),len(self.workers)),fill_value=1)
        return

    def test_association_quality(self):
        total = 0 
        for j,w in enumerate(self.workers):
            for i,u in enumerate(self.users):
                total += int(self.association_quality[u.id][w.id])
        #self.association_quality = [[[1.0] for x in range(len(self.workers))] for y in range(len(self.users))] 
        return total



    def _paths_create(self):       
        self.priority = ""
        if self.System_Model == SystemModel.NO_OFFLOADING or self.System_Model == SystemModel.AD_HOC:
            self.sim_folder = "("+self.System_Model.name+")"
        else:
            self.sim_folder = "("+self.Solve_Method.name+")"

            if self.Solve_Method == SolveMethod.DELAY_PERCEPTION or self.Solve_Method == SolveMethod.DELAY_PERCEPTION_HEURISTIC:        
                self.sim_folder += "("+str(self.perception_limit)+")"
            
            if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY or  self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_HEURISTIC:   
                self.sim_folder += "("+str(self.perception_limit)+")"+"("+str(self.quality_memory)+")"

            if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_JUST_CONSTRAINT:
                self.sim_folder += "("+str(self.quality_limit)+")"+"("+str(self.quality_memory)+")"

        if self.System_Model == SystemModel.HYBRID_DQN:
            self.sim_folder = "(HYBRID_DQN)"
            if self.DQN_Train:
                self.sim_folder += "(train)"
        elif self.System_Model == SystemModel.HYBRID:
            self.sim_folder = "(HYBRID_RANDOM)"

        #users_movingworkers  folder
        folder_with_users_movingworkers = os.path.join(self.home_folder ,"sims", "(U_"+str(self.num_users)+")"+"(W_"+str(self.num_moving_workers)+")"+"("+str(self.comm_range_moving)+"m)")
        if not os.path.exists(folder_with_users_movingworkers):
            os.mkdir(folder_with_users_movingworkers)
        
        #users_movingworkers_batch  folder
        folder_with_users_movingworkers_batch = os.path.join(folder_with_users_movingworkers , self.batch)
        if not os.path.exists(folder_with_users_movingworkers_batch):
            os.mkdir(folder_with_users_movingworkers_batch)
        
        self.rand_folder = os.path.join(folder_with_users_movingworkers , self.batch,"(NO_OFFLOADING)")

        self.sim_folder =  os.path.join(folder_with_users_movingworkers , self.batch,self.sim_folder)
        self.sim_folder_results = os.path.join(folder_with_users_movingworkers)

        os.mkdir(self.sim_folder)




    def _initalize_users_workers(self,trajectories_path,moving_workers,num_users,num_moving_workers,
                                    comm_range_static,comm_range_moving,perception_mask,car_perception_range,
                                    cpuFreq_static_limit,cpuFreq_moving_limit,upBW_DSRC_limit,upBW_LTE_limit,power_static,power_moving,perception_limit,quality_limit,
                                    minutes,
                                    rands):
        trajectories = [join(trajectories_path,"user", f) for f in listdir(trajectories_path+"/user") if isfile(join(trajectories_path,"user", f))]
        random.seed(10)
        trajectories = random.sample(trajectories, num_users)   
        users = [] 
        workers = []

        u_id = 0
        w_id = 0
        while True:
            if u_id < num_users:
                u = user(id=u_id, upBW_DSRC_limit=upBW_DSRC_limit[rands[u_id]%len(upBW_DSRC_limit)], 
                                  upBW_LTE_limit=upBW_LTE_limit[rands[u_id]%len(upBW_LTE_limit)], downBW=15, minutes=minutes,
                         perception_required=perception_limit[rands[u_id]%len(perception_limit)],
                         quality_limit = quality_limit[rands[u_id]%len(quality_limit)],
                         perception_mask = perception_mask[u_id%len(perception_mask)],
                         car_perception_range = car_perception_range)
                u.set_service(services.Image)
                u.set_input_file(trajectories[u_id],self.DQN_Train,self.minutes)
                users.append(u)
                u_id+=1
            else:
                break
        
        trajectories = [join(trajectories_path,"worker", f) for f in listdir(trajectories_path+"/worker") if isfile(join(trajectories_path,"worker", f))]
        random.seed(10)
        trajectories = random.sample(trajectories, num_moving_workers)       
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
        elif self.System_Model == SystemModel.NO_OFFLOADING:
            self._no_offloading()
        elif self.System_Model == SystemModel.AD_HOC:
            self._ad_hoc()
        elif self.System_Model == SystemModel.MULTI_LEVEL_OFFLOADING:
            self._multi_level_offloading()
        elif self.System_Model == SystemModel.HYBRID:
            self._hybrid_offloading()
        elif self.System_Model == SystemModel.HYBRID_DQN:
            self._hybrid_DQN_offloading()

    def _one_level_offloading(self):
        first_offlading = False
        for sec in tqdm(range(30), position=0, leave=True): #each second
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    #move moving worker according to its file
                    w.update_x_y_dir_speed()
            
            delays.cars_within_sensor(self.users)
            
            start = timer()
            try:
                if self.Solve_Method == SolveMethod.DELAY_PERCEPTION:
                    selected_workers = Delay_Perception.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_ONLY:
                    selected_workers = Delay_Only.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_HEURISTIC:
                    selected_workers = Delay_Perception_heuristic.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_ONLY_HEURISTIC:
                    selected_workers = Delay_Only_heuristic.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY:
                    selected_workers = Delay_Perception_Quality.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_MTHG:
                    selected_workers = Delay_Perception_MTHG.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_AWARNESS:
                    selected_workers = Delay_Perception_Quality_Awarness.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_MTHG:
                    selected_workers = Delay_Perception_Quality_MTHG.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_PATHLOSS:
                    selected_workers = Delay_Perception_Quality_PathLoss.solve(self.users,self.workers,first_offlading,self)
            except Exception as e:
                print("failed-" + str(e))
                self.log.add_failed_optimizations()
                #if self.log.get_percentage_of_failed_optimizations()*100 >= 10:
                #    os._exit(1)
            end = timer()
            self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

            #run migration if needed
            run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
            first_offlading = True #to just run first offloading (for case of no migration)

            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.users,self.workers,self.log,self)
            self.simulation_sec = sec

            log_redundancy_with_perception_intensity(self.users,self.workers,self)
            log_used_workers(self.users,self.workers,self)
            path_loss.log_path_loss(self.users,self.workers,self)
                       
            for u in self.users:
                self.log.sending_data_per_user_per_second_offloading(#per message
                        user=u,
                        workers=self.workers,
                        sim=self
                    )
                    
    def _no_offloading(self):
        for sec in tqdm(range(5), position=0, leave=True): #each second
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    #move moving worker according to its file
                    w.update_x_y_dir_speed()
            delays.cars_within_sensor(self.users)
            log_redundancy_with_perception_intensity(self.users,self.workers,self,no_offloading=True)
            for u in self.users:
                self.log.sending_data_per_user_per_second_simple(#per message
                        user=u
                    )

        return

    def _ad_hoc(self):
        for sec in tqdm(range(60), position=0, leave=True): #each second
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    #move moving worker according to its file
                    w.update_x_y_dir_speed()
            delays.cars_within_sensor(self.users)
            log_redundancy_with_perception_intensity(self.users,self.workers,self,no_offloading=False,ad_hoc=True)
            path_loss.log_path_loss(self.users,self.workers,self)

            #selected_users = Ad_Hoc.solve(self.users,self)
            #log_redundancy_with_perception_intensity_ad_hoc(self.users,selected_users,self)

            for u in self.users:
                self.log.sending_data_per_user_per_second_simple(#per message
                        user=u
                    )

    def _multi_level_offloading(self):
        first_offlading = False
        for sec in tqdm(range(60), position=0, leave=True): #each second
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    #move moving worker according to its file
                    w.update_x_y_dir_speed()
            
            #------------first offloading----------------#
            start = timer()
            try:
                if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_MULTI_TIER:
                    selected_workers = Delay_Perception_multi_tier.solve_first_offloading(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC:
                    selected_workers = Delay_Perception_multi_tier_heuristic.solve_first_offloading(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_MULTI_TIER_NEW_OPTIMIZATION:
                    selected_workers,workers_near_workers = Delay_Perception_multi_tier_new_optimization.solve_first_offloading(self.users,self.workers,first_offlading,self)
            except Exception as e:
                print("failed")
                self.log.add_failed_optimizations()

            self.log.add_multi_tier()

            run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
            first_offlading = True #to just run first offloading (for case of no migration)

            #------------second offloading----------------#
            if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_MULTI_TIER_NEW_OPTIMIZATION:
                workers_send_data_optimized(self.users,self.workers,selected_workers,workers_near_workers,self)
            else:
                workers_send_data(self.users,self.workers,selected_workers,self)

        
            #TODO needs to be called here
            #users_send_data_third_step(self.users,self.workers,self.log)
            users_send_data(self.users,self.workers,self.log,self)
            
                
            self.simulation_sec = sec

            end = timer()
            self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

            log_adjacent_workers(self.users,self.workers,self)
            log_redundancy_with_perception_intensity_multi_tier(self.users,self.workers,self)
            self.log.simulation_state(DQN.get_state(self.users,self.workers),DQN.get_reward(self.users))

    def _hybrid_offloading(self):
        first_offlading = False
        for sec in tqdm(range(60), position=0, leave=True): #each second
            if sec%3 == 1:#one-tier
                print("one")
                self.Solve_Method = SolveMethod.DELAY_PERCEPTION_HEURISTIC
                for u in self.users:
                    #move vehicle according to its file
                    u.update_x_y_dir_speed()

                for w in self.workers:
                    if w.Worker_Type == Worker_Type.Moving:
                        #move moving worker according to its file
                        w.update_x_y_dir_speed()
                
                start = timer()
                try:
                    if self.Solve_Method == SolveMethod.DELAY_PERCEPTION:
                        selected_workers = Delay_Perception.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_ONLY:
                        selected_workers = Delay_Only.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_HEURISTIC:
                        selected_workers = Delay_Perception_heuristic.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_ONLY_HEURISTIC:
                        selected_workers = Delay_Only_heuristic.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_ONLY_MTHG:
                        selected_workers = Delay_Only_MTHG.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_MTHG:
                        selected_workers = Delay_Perception_MTHG.solve(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.PERCEPTION_ONLY:
                        selected_workers = Perception_only.solve(self.users,self.workers,first_offlading,self)

                except Exception as e:
                    print("failed")
                    self.log.add_failed_optimizations()
                    #if self.log.get_percentage_of_failed_optimizations()*100 >= 10:
                    #    os._exit(1)
                end = timer()
                self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

                self.log.add_one_tier()

                #run migration if needed
                run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
                first_offlading = True #to just run first offloading (for case of no migration)
                    
                #vehicle sends new batch of data (emiiter and reciever)
                users_send_data(self.users,self.workers,self.log,self)
                self.simulation_sec = sec

                log_adjacent_workers(self.users,self.workers,self)
                log_redundancy_with_perception_intensity(self.users,self.workers,self)
            else:#multi-tier
                print("twoooo")
                #self.Solve_Method = SolveMethod.DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC
                for u in self.users:
                    #move vehicle according to its file
                    u.update_x_y_dir_speed()

                for w in self.workers:
                    if w.Worker_Type == Worker_Type.Moving:
                        #move moving worker according to its file
                        w.update_x_y_dir_speed()
                
                #------------first offloading----------------#
                start = timer()
                try:
                    if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_MULTI_TIER:
                        selected_workers = Delay_Perception_multi_tier.solve_first_offloading(self.users,self.workers,first_offlading,self)
                    elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC:
                        selected_workers = Delay_Perception_multi_tier_heuristic.solve_first_offloading(self.users,self.workers,first_offlading,self)

                except Exception as e:
                    print("failed")
                    self.log.add_failed_optimizations()

                self.log.add_multi_tier()

                run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
                first_offlading = True #to just run first offloading (for case of no migration)

                #------------second offloading----------------#
                workers_send_data(self.users,self.workers,selected_workers,self)

            
                #TODO needs to be called here
                #users_send_data_third_step(self.users,self.workers,self.log)
                users_send_data(self.users,self.workers,self.log,self,hybrid_action_multi=True)
                
                    
                self.simulation_sec = sec

                end = timer()
                self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

                log_adjacent_workers(self.users,self.workers,self)
                log_redundancy_with_perception_intensity_multi_tier(self.users,self.workers,self)


    def _hybrid_DQN_offloading(self):
        self._init_DQN()
        self.first_offlading = False
        last_screen = DQN.get_state_image(self.users,self.workers)
        current_screen = DQN.get_state_image(self.users,self.workers)
        state = current_screen - last_screen
        
        minutes = self.minutes 
        if self.DQN_Train:
            minutes = self.train_minutes

        for sec in tqdm(range(minutes*60), position=0, leave=True): #each second
            
            for u in self.users:
                u.update_x_y_dir_speed()
            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    w.update_x_y_dir_speed()

            # Select and perform an action
            action = DQN.select_action(state,self)
            reward_float = DQN.env_step(action,self)[2]
            reward = torch.tensor([reward_float], device=self.device)

            # Observe new state
            last_screen = current_screen
            current_screen = DQN.get_state_image(self.users,self.workers)
            next_state = current_screen - last_screen

            # Store the transition in memory
            self.memory.push(state, action, next_state, reward)

            # Move to the next state
            state = next_state
            self.simulation_sec = sec

            if self.DQN_Train:
                # Perform one step of the optimization (on the policy network)
                DQN.optimize_model(self)

            self.log.simulation_state_DQN(action,reward_float)

        # Update the target network, copying all weights and biases in DQN
        self.target_net.load_state_dict(self.policy_net.state_dict())
        if self.DQN_Train:
            DQN.save(self)

    def _init_DQN(self):
        self.BATCH_SIZE = 10
        self.GAMMA = 0.999
        self.EPS_START = 0.9
        self.EPS_END = 0.05
        self.EPS_DECAY = 200
        self.TARGET_UPDATE = 10

        # Get screen size so that we can initialize layers correctly based on shape
        # returned from AI gym. Typical dimensions at this point are close to 3x40x90
        # which is the result of a clamped and down-scaled render buffer in get_screen()
        screen_height, screen_width = self.num_users,6

        # Get number of actions from gym action space
        self.n_actions = 3
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.policy_net = DQN.DQN_network(screen_height, screen_width, self.n_actions).to(self.device)
        self.target_net = DQN.DQN_network(screen_height, screen_width, self.n_actions).to(self.device)
        
        continue_training = False
        if self.DQN_Train and DQN.load_exists(self):
            continue_training = True

        if self.DQN_Train and not continue_training:
            self.target_net.load_state_dict(self.policy_net.state_dict())
            self.target_net.eval()
        else:
            if continue_training:
                print("continue_training")

            self.target_net = DQN.load(self)['model']
            self.target_net.eval()
            self.policy_net.load_state_dict(self.target_net.state_dict())

        self.optimizer = optim.RMSprop(self.policy_net.parameters())
        self.memory = DQN.ReplayMemory(10000)

        self.steps_done = 0





    def print_trajectories(self):
        colors = cm.rainbow(np.linspace(0, 1, len(self.users)))
        
        plts = []
        plts_names = []
        for w in self.workers:
            if w.Worker_Type == Worker_Type.Moving:
                a = plt.scatter(w.x_list[:20],w.y_list[:20],color='black',s=10)
                plts.append(a)
                plts_names.append("moving-worker"+str(w.id))
            else:
                a = plt.scatter(w.x,w.y,color='black',s=10,marker="D")
                plts.append(a)
                plts_names.append("RSU"+str(w.id))
        for i,v in enumerate(self.users):
            a = plt.scatter(v.x_list[:20],v.y_list[:20], color=colors[i],s=3,alpha=0.2)
            plts.append(a)
            plts_names.append("user"+str(v.id))
        plt.legend(plts,plts_names,ncol=5,fontsize=4)
        plt.show()

    def print_stats(self):
        self.log.migration_per_user()
        self.log.out()