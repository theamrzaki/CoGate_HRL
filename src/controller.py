import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
from tqdm.auto import tqdm
import time
import os 

from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod
from src.decisions import lowest_latency,optimize
from src.migration import run_migration_if_needed
from src.logger import logger
from src.sender import users_send_data
from assets import delays

class simulation:
    def __init__(self,users,workers,minutes,
                comm_range_static,comm_range_moving,
                vel_thr,
                Solve_Method,priorities,weights,constraints,
                 sim_name,batch,
                 migrate):
        self.log = logger(self)
        self.simulation_sec = 0 

        self.users:list[user] = users
        self.workers:list[worker] = workers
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

        self.sim_primary_folder = 'sims/'
        self.sim_folder = 'sims/'+\
                          "/"+\
                          '(prior_'+ str(self.priorities) +')'+\
                          '('+ str(self.weights) +')'+\
                           self.sim_name + "-" + self.timestr

        self.migrate = migrate
        
        os.mkdir(self.sim_folder)
        return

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
            except:
                print("failed")
                self.log.add_failed_optimizations()
                
            #run migration if needed
            run_migration_if_needed(self.users,self.workers,selected_workers,self.log)
            first_offlading = True #to just run first offloading (for case of no migration)
                
            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.users,self.workers,self.log)
            self.simulation_sec = sec


    def print_trajectories(self):
        colors = cm.rainbow(np.linspace(0, 1, len(self.users)))
        
        for w in self.workers:
            if w.Worker_Type == Worker_Type.Moving:
                plt.scatter(w.x_visted,w.y_visted,color='black',s=10)
            else:
                plt.scatter(w.x,w.y,color='black',s=10,marker="D")

        for i,v in enumerate(self.users):
            plt.scatter(v.x_visted,v.y_visted, color=colors[i],s=5)

        plt.show()

    def print_stats(self):
        self.log.migration_per_user()
        self.log.out()