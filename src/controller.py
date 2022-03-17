import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np

def run_simulation(vehicles,workers,minutes = 10):

    for sec in range(minutes*60): #each second
        for v in vehicles:
            #move vehicle according to its file
            v.update_x_y_dir_speed()
            #check if migration is needed run LL

            #vehicle sends new batch of data (emiiter and reciever)
    colors = cm.rainbow(np.linspace(0, 1, len(vehicles)))
    for i,v in enumerate(vehicles):
        plt.scatter(v.x_visted,v.y_visted, color=colors[i])

    for w in workers:
        plt.scatter(w.x,w.y)
    plt.show()
