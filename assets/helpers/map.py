import numpy as np

from entities.user import user
from entities.worker import worker

def get_max_x_max_y(users:list[user],workers:list[worker]):
    max_x = np.array(   np.array([u.x_list for u in users],dtype=object).max()   ).max()
    max_y = np.array(   np.array([u.y_list for u in users],dtype=object).max()   ).max()
    return max_x,max_y