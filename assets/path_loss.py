from ast import Try
from numpy import random
import math
import matplotlib.pyplot as plt

from entities.user import user
from entities.worker import worker
from src.logger import logger
from assets import delays

def _path_loss_dual_slope(d):
    p_ref = -63.9
    n1 = -1.81
    d0 = 10
    x_sigma = random.normal(loc=0, scale=4.15) #mean(loc) and standard deviation (scale) #https://www.w3schools.com/python/numpy/numpy_random_normal.asp
    n2 = -2.85
    
    d_break = 104
    if d < d_break:
        result = p_ref + 10*n1*math.log10(d/d0) + x_sigma
    else:
        result = p_ref + 10*n1*math.log10(d_break/d0) + 10*n2*math.log10(d/d_break)  + x_sigma
    return result

def _NLoS_path_loss_dual_slope(dr , dt  ,wr  ,xt ):
    """
    - 𝑑𝑟/𝑑𝑡 are distance of TX/RX to intersection center
    - 𝑤𝑟 is width of RX street
    - 𝑥𝑡 is distance of TX to the wall
    """
    wavelength = 0.0536 #𝜆 =0.0536m 
    d_break = 104
    if d < d_break:
        result = 3.75 + 10*math.log10(((dt^(0.957))/((xt*wr)^(0.81)))(4*math.pi*dr/wavelength)) 
    else:
        result = 3.75 + 10*math.log10(((dt^(0.957))/((xt*wr)^(0.81)))(4*math.pi*(dr^2)/(wavelength*d_break))) 
    return result






def log_path_loss(users:list[user],workers:list[worker],sim):
    for u in users:
        w = workers[u.worker_associated]
        distance = delays.dist_between_2_devices(u,w)
        path_loss = _path_loss_dual_slope(distance)
        u.add_path_loss(path_loss)












if __name__ == "__main__":
    distances = [10,30,50,70,90,110,130,150,180,200,250,300]
    result = []
    result_dual = []
    for d in distances:
        result.append(path_loss_single_slope(d))
        result_dual.append(path_loss_dual_slope(d))

    fig,ax = plt.subplots(1,1,squeeze=False)
    fig.set_tight_layout(True)
    ax[0,0].set_ylabel('Service Capacity (%)')
    ax[0,0].set_xlabel('Number of Workers')
    ax[0,0].set_xticks(distances)
    #--0loc---#
    ax[0,0].plot(distances,result,marker='o',color="tab:blue",label="CPTO")
    ax[0,0].plot(distances,result_dual,marker='o',color="tab:pink",label="CPTO")
    #--1obj---#
    ax[0,0].grid(True)
    ax[0,0].legend(loc="lower right", prop={'size': 9})
    plt.show()
