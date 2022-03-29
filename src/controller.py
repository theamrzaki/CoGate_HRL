import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
from tqdm.auto import tqdm
import time
import os 

from entities.user import user
from entities.worker import worker
from src.decisions.lowest_latency import lowest_latency
from src.migration import run_migration_if_needed
from src.logger import logger
from src.sender import users_send_data
from assets import delays

class simulation:
    def __init__(self,users,workers,minutes,sim_name,batch,
                 migrate):
        self.log = logger(self)
        self.simulation_sec = 0 

        self.users:list[user] = users
        self.workers:list[worker] = workers
        self.minutes = minutes
        self.sim_name = sim_name
        self.batch = batch
        self.timestr = time.strftime("%d-%h-(%H#%M#%S)")

        self.sim_folder = 'sims/'+self.sim_name + "-" + self.timestr

        self.migrate = migrate
        
        os.mkdir(self.sim_folder)
        return

    def run_simulation(self):
        for sec in tqdm(range(self.minutes*60), position=0, leave=True): #each second
            for u in self.users:
                #move vehicle according to its file
                u.update_x_y_dir_speed()

            dist = delays.dist_between_2_devices(u,self.workers[u.worker_associated])
            if(dist>1000):
                #check if migration is needed run LL
                selected_workers = lowest_latency(self.users,self.workers)

                #run migration if needed
                run_migration_if_needed(self.users,self.workers,selected_workers,self.log)

            #vehicle sends new batch of data (emiiter and reciever)
            users_send_data(self.users,self.workers,self.log)
            self.simulation_sec = sec


    def print_trajectories(self):
        colors = cm.rainbow(np.linspace(0, 1, len(self.users)))
        for i,v in enumerate(self.users):
            plt.scatter(v.x_visted,v.y_visted, color=colors[i])

        for w in self.workers:
            plt.scatter(w.x,w.y)
        plt.show()

    def print_stats(self):
        self.log.migration_per_user()
        self.log.out()