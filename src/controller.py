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
                          '(users_'+ str(len(self.users)) +')'+\
                          '(prior_'+ str(self.priorities).replace("'","") +')'+\
                           self.sim_name + "_" + self.batch#self.timestr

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
                if self.log.get_percentage_of_failed_optimizations()*100 >= 5:
                    os._exit(1)
                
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