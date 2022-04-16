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

from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod
from src.decisions import lowest_latency,optimize,delay_only
from src.migration import run_migration_if_needed
from src.logger import logger
from src.sender import users_send_data
from assets.helpers import random_folders
from assets    import services,static_evenly_distributed

class simulation:
    def __init__(self,trajectories,moving_workers,num_users,
                cpuFreq_limit,upBW_limit,
                minutes,
                comm_range_static,comm_range_moving,
                vel_thr,
                Solve_Method,priorities,weights,constraints,
                 sim_name,batch,
                 migrate):

        self.log = logger(self)
        self.simulation_sec = 0 

        self.minutes = minutes
        self.comm_range_static = comm_range_static
        self.comm_range_moving = comm_range_moving

        self.vel_thr = vel_thr

        self.Solve_Method = Solve_Method
        self.priorities = priorities
        self.weights = weights
        self.constraints = constraints

        self.sim_name = sim_name
        self.batch = batch
        self.timestr = time.strftime("%d-%h-(%H#%M#%S)")

        self.migrate = migrate

        #region paths
        self.sim_primary_folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/" +'sims'
        self.sim_folder = '(users_'+ str(num_users) +')'+\
                          '(prior_'+ str(self.priorities).replace("'","") +')'+\
                           self.sim_name + "_" + self.batch#self.timestr
        self.sim_folder = self.sim_folder.replace("[","(").replace("]",")")

        self.simulation_type = ""
        if self.priorities == [2,1]:
            self.simulation_type = "coop"
        elif self.priorities == [1,2]:
            self.simulation_type = "delay"
        
        if not os.path.exists(os.path.join("/home/zaki/Desktop/Projects/PlatoonMigrate/" ,self.sim_primary_folder, str(num_users) + '_users')):
            os.mkdir(os.path.join("/home/zaki/Desktop/Projects/PlatoonMigrate/" ,self.sim_primary_folder, str(num_users) + '_users'))
        
        if not os.path.exists(os.path.join("/home/zaki/Desktop/Projects/PlatoonMigrate/" ,self.sim_primary_folder, str(num_users) + '_users',self.simulation_type)):
            os.mkdir(os.path.join("/home/zaki/Desktop/Projects/PlatoonMigrate/" ,self.sim_primary_folder, str(num_users) + '_users',self.simulation_type))
        
        self.rand_folder = self.sim_primary_folder + "/"+\
                          str(num_users) + '_users' + "/coop/"+\
                          '(users_'+ str(num_users) +')'+\
                           '(prior_(2, 1))'+\
                           self.sim_name + "_" + self.batch
        self.rand_folder = self.rand_folder.replace("[","(").replace("]",")")

        self.sim_folder = self.sim_primary_folder + "/"+\
                          str(num_users) + '_users' + "/" + self.simulation_type+ "/"+\
                          self.sim_folder
        self.sim_folder_results = self.sim_primary_folder + "/"+\
                          str(num_users) + '_users' + "/" + self.simulation_type

        os.mkdir(self.sim_folder)
        #endregion

        if self.simulation_type == "coop":
            rands = random_folders.create_random_folder(self.sim_folder + "/" + "_Random_integers_1_10.txt")
        elif self.simulation_type == "delay":
            rands = random_folders.read_random_file(self.rand_folder + "/" + "_Random_integers_1_10.txt")

        users,workers = self._initalize_users_workers(trajectories,moving_workers,num_users,
                                                    comm_range_static,comm_range_moving,
                                                    cpuFreq_limit,upBW_limit,
                                                    rands)

        self.users:list[user] = users
        self.workers:list[worker] = workers

        return


    def _initalize_users_workers(self,trajectories,moving_workers,num_users,
                                    comm_range_static,comm_range_moving,
                                    cpuFreq_limit,upBW_limit,
                                    rands):
        trajectories = [join(trajectories, f) for f in listdir(trajectories) if isfile(join(trajectories, f))]
        id = 0
        users = [] 
        workers = []
        i = 0
        
        while True:
            
            u_1 = user(id=id, upBW=upBW_limit[rands[i]%len(upBW_limit)],  downBW=15)
            u_1.set_service(services.Image)
            u_1.set_input_file(trajectories[i])
            users.append(u_1)
            id+=1
            
            if moving_workers:
                for inner_i in range(1,4):
                    w = worker(id=len(workers)+1,cpuFreq=cpuFreq_limit[rands[i+inner_i]%len(cpuFreq_limit)] ,ram=64,upBw=150,downBw=150,comm_range = comm_range_moving,Worker_Type_=Worker_Type.Moving)
                    w.set_input_file(trajectories[i+inner_i])
                    workers.append(w)
            i+=4

            if id == num_users:
                break

        workers.extend(static_evenly_distributed.add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE = comm_range_static,cpuFreq_limit=cpuFreq_limit,rands=rands))

        return users,workers


    def run_simulation(self):
        first_offlading = False
        for sec in tqdm(range(self.minutes*60), position=0, leave=True): #each second
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            for w in self.workers:
                if w.Worker_Type == Worker_Type.Moving:
                    #move moving worker according to its file
                    w.update_x_y_dir_speed()

            try:
                if self.Solve_Method == SolveMethod.LL:
                    #check if migration is needed run LL
                    selected_workers = lowest_latency.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.OPTIMIZE:
                    selected_workers = optimize.solve(self.users,self.workers,first_offlading,self)
                elif self.Solve_Method == SolveMethod.DELAY_ONLY:
                    selected_workers = delay_only.solve(self.users,self.workers,first_offlading,self)
            except Exception as e:
                print("failed")
                self.log.add_failed_optimizations()
                #if self.log.get_percentage_of_failed_optimizations()*100 >= 10:
                #    os._exit(1)
                
            #run migration if needed
            run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
            first_offlading = True #to just run first offloading (for case of no migration)
                
            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.users,self.workers,self.log)
            self.simulation_sec = sec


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