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

from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel
from src.decisions import Delay_Perception,Delay_Only,Delay_Perception_heuristic,Delay_Only_heuristic,Delay_Only_MTHG,Delay_Perception_MTHG,Delay_Perception_multi_tier,Delay_Perception_multi_tier_heuristic,Perception_only
from src.migration import run_first_step_offloading,run_migration_if_needed,log_adjacent_workers,log_redundancy_with_perception_intensity,log_redundancy_with_perception_intensity_multi_tier
from src.logger import logger
from src.sender import users_send_data,workers_send_data,users_send_data_third_step
from assets.helpers import random_folders
from assets    import services,static_evenly_distributed

class simulation:
    def __init__(self,trajectories,moving_workers,num_users,num_moving_workers,
                cpuFreq_limit,upBW_limit,perception_limit,
                minutes,
                comm_range_static,comm_range_moving,interferance_range,
                vel_thr,
                System_Model,Solve_Method,priorities,weights,constraints,
                batch,
                 migrate):

        self.home_folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/"

        self.log = logger(self)
        self.simulation_sec = 0 

        self.num_users = num_users
        self.num_moving_workers = num_moving_workers
        self.minutes = minutes
        self.comm_range_static = comm_range_static
        self.comm_range_moving = comm_range_moving
        self.interferance_range = interferance_range
        
        self.vel_thr = vel_thr

        self.System_Model = System_Model
        self.Solve_Method = Solve_Method
        self.priorities = priorities
        self.weights = weights
        self.constraints = constraints

        self.batch = batch
        self.timestr = time.strftime("%d-%h-(%H#%M#%S)")

        self.migrate = migrate

        self._paths_create()

        #TODO  case of heursitic
        #if self.Solve_Method == SolveMethod.DELAY_PERCEPTION:
        #    rands = random_folders.create_random_folder(self.sim_folder + "/" + "_Random_integers_1_10.txt")
        #else: #for (DelayOnly)
        #    rands = random_folders.read_random_file(self.rand_folder + "/" + "_Random_integers_1_10.txt")
        rands = random_folders.read_random_file("/home/zaki/Desktop/Projects/PlatoonMigrate/_Random_integers_1_10.txt")

        users,workers = self._initalize_users_workers(trajectories,moving_workers,num_users,num_moving_workers,
                                                    comm_range_static,comm_range_moving,
                                                    cpuFreq_limit,upBW_limit,perception_limit,
                                                    minutes,
                                                    rands)

        self.users:list[user] = users
        self.workers:list[worker] = workers

        return


    def _paths_create(self):       
        self.priority = ""
        if self.Solve_Method == SolveMethod.DELAY_PERCEPTION:
            if self.priorities == [2,1]:
                self.priority = "perception_first"
            elif self.priorities == [1,2]:
                self.priority = "delay_first"
        
        self.sim_folder = "("+self.Solve_Method.name+")"+"("+self.priority+")"

        #users_movingworkers  folder
        folder_with_users_movingworkers = os.path.join(self.home_folder ,"sims", "(U_"+str(self.num_users)+")"+"(W_"+str(self.num_moving_workers)+")")
        if not os.path.exists(folder_with_users_movingworkers):
            os.mkdir(folder_with_users_movingworkers)
        
        #users_movingworkers_batch  folder
        folder_with_users_movingworkers_batch = os.path.join(folder_with_users_movingworkers , self.batch)
        if not os.path.exists(folder_with_users_movingworkers_batch):
            os.mkdir(folder_with_users_movingworkers_batch)
        
        self.rand_folder = os.path.join(folder_with_users_movingworkers , self.batch,"(DELAY_PERCEPTION)(perception_first)")

        self.sim_folder =  os.path.join(folder_with_users_movingworkers , self.batch,self.sim_folder)
        self.sim_folder_results = os.path.join(folder_with_users_movingworkers)

        os.mkdir(self.sim_folder)




    def _initalize_users_workers(self,trajectories,moving_workers,num_users,num_moving_workers,
                                    comm_range_static,comm_range_moving,
                                    cpuFreq_limit,upBW_limit,perception_limit,
                                    minutes,
                                    rands):
        trajectories = [join(trajectories, f) for f in listdir(trajectories) if isfile(join(trajectories, f))]
        users = [] 
        workers = []
        i = 0

        u_id = 0
        w_id = 0
        while True:
            if u_id < num_users:
                u = user(id=u_id, upBW=upBW_limit[rands[i]%len(upBW_limit)], downBW=15, minutes=minutes,
                         perception_required=perception_limit[rands[i]%len(perception_limit)])
                u.set_service(services.Image)
                u.set_input_file(trajectories[i])
                users.append(u)
                u_id+=1
                i +=1

            if moving_workers:
                if w_id < num_moving_workers:
                    w = worker(id=w_id,cpuFreq=cpuFreq_limit[rands[i]%len(cpuFreq_limit)] ,ram=64,upBw=150,downBw=150,comm_range = comm_range_moving,Worker_Type_=Worker_Type.Moving)
                    w.set_input_file(trajectories[i])
                    workers.append(w)
                    w_id +=1
                    i +=1

            if i == num_users + num_moving_workers:
                break
            

        workers.extend(static_evenly_distributed.add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE = comm_range_static,cpuFreq_limit=cpuFreq_limit,rands=rands))

        return users,workers


    def run_simulation(self):
        if self.System_Model == SystemModel.ONE_LEVEL_OFFLOADING:
            self._one_level_offloading()
        elif self.System_Model == SystemModel.MULTI_LEVEL_OFFLOADING:
            self._multi_level_offloading()
        elif self.System_Model == SystemModel.HYBRID:
            self._hybrid_offloading()

    def _one_level_offloading(self):
        first_offlading = False
        for sec in tqdm(range(self.minutes*60), position=0, leave=True): #each second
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

            #run migration if needed
            run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
            first_offlading = True #to just run first offloading (for case of no migration)
                
            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.users,self.workers,self.log,self)
            self.simulation_sec = sec

            log_adjacent_workers(self.users,self.workers,self)
            log_redundancy_with_perception_intensity(self.users,self.workers,self)

    def _multi_level_offloading(self):
        first_offlading = False
        for sec in tqdm(range(self.minutes*60), position=0, leave=True): #each second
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

            run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
            first_offlading = True #to just run first offloading (for case of no migration)

            #------------second offloading----------------#
            workers_send_data(self.users,self.workers,selected_workers,self)

        
            #TODO needs to be called here
            #users_send_data_third_step(self.users,self.workers,self.log)
            users_send_data(self.users,self.workers,self.log,self)
            
                
            self.simulation_sec = sec

            end = timer()
            self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

            log_adjacent_workers(self.users,self.workers,self)
            log_redundancy_with_perception_intensity_multi_tier(self.users,self.workers,self)

    def _hybrid_offloading(self):
        first_offlading = False
        for sec in tqdm(range(self.minutes*60), position=0, leave=True): #each second
            if sec%2 == 1:#one-tier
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
                self.Solve_Method = SolveMethod.DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC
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

                run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
                first_offlading = True #to just run first offloading (for case of no migration)

                #------------second offloading----------------#
                workers_send_data(self.users,self.workers,selected_workers,self)

            
                #TODO needs to be called here
                #users_send_data_third_step(self.users,self.workers,self.log)
                users_send_data(self.users,self.workers,self.log,self)
                
                    
                self.simulation_sec = sec

                end = timer()
                self.log.add_execution_time(end - start)#https://stackoverflow.com/a/25823885

                log_adjacent_workers(self.users,self.workers,self)
                log_redundancy_with_perception_intensity_multi_tier(self.users,self.workers,self)


    def print_trajectories(self):
        colors = cm.rainbow(np.linspace(0, 1, len(self.users)))
        
        plts = []
        plts_names = []
        for w in self.workers:
            if w.Worker_Type == Worker_Type.Moving:
                a = plt.scatter(w.x_list[:self.minutes*60],w.y_list[:self.minutes*60],color='black',s=10)
                plts.append(a)
                plts_names.append("moving-worker"+str(w.id))
            else:
                a = plt.scatter(w.x,w.y,color='black',s=10,marker="D")
                plts.append(a)
                plts_names.append("RSU"+str(w.id))
        for i,v in enumerate(self.users):
            a = plt.scatter(v.x_list[:self.minutes*60],v.y_list[:self.minutes*60], color=colors[i],s=3,alpha=0.2)
            plts.append(a)
            plts_names.append("user"+str(v.id))
        plt.legend(plts,plts_names,ncol=5,fontsize=4)
        plt.show()

    def print_stats(self):
        self.log.migration_per_user()
        self.log.out()