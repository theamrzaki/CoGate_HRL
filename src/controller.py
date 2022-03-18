import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
from entities.user import user
from entities.worker import worker
from src.decisions.lowest_latency import lowest_latency

def run_simulation(users:list[user],workers:list[worker],minutes = 10):

    for sec in range(minutes*60): #each second
        for u in users:
            #move vehicle according to its file
            u.update_x_y_dir_speed()
            #check if migration is needed run LL
            lowest_latency(users,workers)
            print()
            #vehicle sends new batch of data (emiiter and reciever)
    colors = cm.rainbow(np.linspace(0, 1, len(users)))
    for i,v in enumerate(users):
        plt.scatter(v.x_visted,v.y_visted, color=colors[i])

    for w in workers:
        plt.scatter(w.x,w.y)
    plt.show()
