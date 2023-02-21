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

from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel
from src.decisions import Delay_Perception,Random,Delay_Perception_heuristic,Delay_Only,Delay_Perception_MTHG,Delay_Perception_Quality,Delay_Perception_Quality_PathLoss,Delay_Perception_Quality_PathLoss_MTHG,Delay_Perception_Quality_PathLoss_simple,Delay_Perception_Quality_utilitycluster,Delay_Perception_Quality_utility
from src.migration import run_migration_if_needed,log_redundancy_with_perception_intensity,log_used_workers
from src.logger import logger
from src.sender import users_send_data
from assets.helpers import random_folders
from assets    import services,static_evenly_distributed,delays,path_loss

class simulation:
    def __init__(self,experiment_name,trajectories,trajectories_title,moving_workers,num_users,num_moving_workers,
                cpuFreq_static_limit,cpuFreq_moving_limit,cpu_base,upBW_DSRC_limit,upBW_LTE_limit,power_static,power_moving,perception_limit,quality_limit,
                minutes,quality_memory,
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
        self.upBW_DSRC_limit = upBW_DSRC_limit
        self.upBW_LTE_limit = upBW_LTE_limit
        self.power_static = power_static
        self.power_moving = power_moving
        self.perception_limit = perception_limit
        self.perception_mask = perception_mask

        self.minutes = minutes
        self.quality_memory = quality_memory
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

            if self.Solve_Method == SolveMethod.DELAY_PERCEPTION or self.Solve_Method == SolveMethod.DELAY_PERCEPTION_HEURISTIC:        
                self.sim_folder += "("+str(self.perception_limit)+")"
            
            if self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY or SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER or self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_HEURISTIC:   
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
        if not os.path.exists(os.path.join(self.home_folder ,"sims", self.experiment_name)):
            os.mkdir(os.path.join(self.home_folder ,"sims", self.experiment_name))
        folder_with_users_movingworkers = os.path.join(self.home_folder ,"sims", self.experiment_name, "(U_"+str(self.num_users)+")"+"("+str(self.cpu_base)+"m)"+"("+self.trajectories_title+")")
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
                u = user(id=u_id, upBW_DSRC_limit=upBW_DSRC_limit[rands[u_id]%len(upBW_DSRC_limit)], 
                                  upBW_LTE_limit=upBW_LTE_limit[rands[u_id]%len(upBW_LTE_limit)], downBW=15, minutes=minutes,
                         perception_required=perception_limit[rands[u_id]%len(perception_limit)],
                         rssi_required = rssi_limit[rands[u_id]%len(rssi_limit)],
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
        elif self.System_Model == SystemModel.NO_OFFLOADING:
            self._no_offloading()
        elif self.System_Model == SystemModel.AD_HOC:
            self._ad_hoc()
        elif self.System_Model == SystemModel.DQN:
            self._DLO()
        
    def _one_level_offloading(self):
        first_offlading = False
        for sec in tqdm(range(25), position=0, leave=True): #each second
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
                elif self.Solve_Method == SolveMethod.Random:
                    selected_workers = Random.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_HEURISTIC:
                    selected_workers = Delay_Perception_heuristic.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_ONLY:
                    selected_workers = Delay_Only.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY:
                    selected_workers = Delay_Perception_Quality.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_MTHG:
                    selected_workers = Delay_Perception_MTHG.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_PathLoss_MTHG:
                    selected_workers = Delay_Perception_Quality_PathLoss_MTHG.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_PATHLOSS:
                    selected_workers = Delay_Perception_Quality_PathLoss.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_PathLoss_simple:
                    selected_workers = Delay_Perception_Quality_PathLoss_simple.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER:
                    selected_workers = Delay_Perception_Quality_utilitycluster.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY:
                    selected_workers = Delay_Perception_Quality_utility.solve(self.users,self.workers,first_offlading,self)
           
            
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
            #path_loss.log_path_loss(self.users,self.workers,self)
                       
            #for u in self.users:
            #    self.log.sending_data_per_user_per_second_offloading(#per message
            #            user=u,
            #            workers=self.workers,
            #            sim=self
            #        )
            #if sec%5==0:
            self.log._print_step()
                    
    def _no_offloading(self):
        for sec in tqdm(range(25), position=0, leave=True): #each second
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
        for sec in tqdm(range(30), position=0, leave=True): #each second
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    #move moving worker according to its file
                    w.update_x_y_dir_speed()
            delays.cars_within_sensor(self.users)
            log_redundancy_with_perception_intensity(self.users,self.workers,self,no_offloading=False,ad_hoc=True)
            #path_loss.log_path_loss(self.users,[],self, is_ad_hoc=True)

            #selected_users = Ad_Hoc.solve(self.users,self)
            #log_redundancy_with_perception_intensity_ad_hoc(self.users,selected_users,self)

            for u in self.users:
                self.log.sending_data_per_user_per_second_simple(#per message
                        user=u
                    )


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

        N = 15                        # number of channel
        LEARNING_MAX_EPISODE = 5      # number of learning episodes
        net_num = 4                   # number of DNNs
        WD_num = self.num_users        # number of WDs in the MERCHANTABILITY
        task_num = len(workers)        # number of tasks per WD

        mem = DLO.MemoryDNN(net = [WD_num*task_num, 120, 80, WD_num*task_num],
                        users = WD_num,
                        tasks = task_num,
                        net_num=net_num,
                        learning_rate = 0.01,
                        training_interval=5,
                        batch_size=5,
                        memory_size=1024
                        )

        m_li=[]
        eps_counter = 0
        while eps_counter < LEARNING_MAX_EPISODE:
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
                delays.cars_within_sensor(self.users)

                total_delay, total_delay_flatten = DLO.get_state(users,workers)

                #produce offloading decision
                m_list = mem.decode(total_delay_flatten)
                m_li.append(m_list)
                r_list = []
                for m in m_list:
                    try:
                        selected_workers = DLO.get_action(total_delay,users,m)
                        r_list.append(DLO.get_reward(total_delay,users,selected_workers))
                    except Exception as e:
                        selected_workers = DLO.get_action(total_delay,users,m)
                        r_list.append(DLO.get_reward(total_delay,users,selected_workers))
                        print()
                # memorize the largest reward and train DNN
                # the train process is included in mem.encode()
                total_delay_flatten = total_delay_flatten.reshape(1,len(users)*len(workers))
                mem.encode(total_delay_flatten, m_list[np.argmax(r_list)])

                # record the index of largest reward
                #gain_his.append(np.min(r_list))
                #knm_idx_his.append(np.argmin(r_list))
                print(r_list[np.argmax(r_list)])

                #run migration if needed
                run_migration_if_needed(users,workers,selected_workers,self.log)
                first_offlading = True #to just run first offloading (for case of no migration)

                #vehicle sends new batch of data (emiiter and reciever)
                users_send_data(users,workers,self.log,self)

                log_redundancy_with_perception_intensity(users,workers,self)
                #log_used_workers(users,workers,sim)
                #path_loss.log_path_loss(users,workers,sim)
            print("-----------------")
            self.print_stats()

